"""API mínima da Agenda, fatia 1 (issue #23). Protótipo com dados fictícios; não é produto.

Rotas (JSON; horários em ISO 8601 com fuso, gravados em UTC):
  GET    /disponibilidade?loja&servico&data      data = AAAA-MM-DD no fuso da loja
  POST   /reservas                               cabeçalho Idempotency-Key obrigatório
  DELETE /reservas/{id}                          cancela (idempotente)
  POST   /reservas/{id}/remarcar                 {"inicio": "..."} (atômico)
  GET    /painel/reservas?loja&data              reservas ativas do dia, mesmo id do celular
  GET    /?loja=ID                               protótipo do celular (prototipo/index.html) em modo conectado
  GET    /painel?loja=ID&data=AAAA-MM-DD         painel da loja (agenda/painel.html), lê /painel/reservas

Falha fechada: parâmetro ausente/malformado, loja/serviço desconhecido ou horário fora do expediente = recusa.
Uso: AGENDA_DSN="host=... dbname=..." python3 agenda/api.py [porta]
"""
from datetime import date, datetime, time, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo
import hashlib
import json
import os
import re
import sys

import psycopg
from psycopg.types.json import Jsonb

SCHEMA_SQL = (Path(__file__).parent / "schema.sql").read_text()
PASSO = timedelta(minutes=15)
CHAVE_RE = re.compile(r"^[A-Za-z0-9._:-]{8,128}$")
CAMPOS_RESERVA = {"loja", "servico", "inicio", "pet", "cliente"}
RAIZ = Path(__file__).resolve().parent.parent
# Páginas servidas pela própria API (mesma origem: sem CORS). Lista fechada; nada de caminho vindo da URL.
PAGINAS = {"/": RAIZ / "prototipo" / "index.html", "/index.html": RAIZ / "prototipo" / "index.html",
           "/painel": RAIZ / "agenda" / "painel.html"}


class Recusa(Exception):
    def __init__(self, status, codigo, detalhe=""):
        super().__init__(codigo)
        self.status, self.codigo, self.detalhe = status, codigo, detalhe


def conectar(dsn=None):
    return psycopg.connect(dsn or os.environ["AGENDA_DSN"], connect_timeout=5,
                           options="-c statement_timeout=10000 -c TimeZone=UTC")


def criar_schema(conn):
    conn.execute(SCHEMA_SQL)
    conn.commit()


def utc_iso(dt):
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def ler_instante(valor):
    if not isinstance(valor, str):
        raise Recusa(400, "inicio_invalido")
    try:
        dt = datetime.fromisoformat(valor.replace("Z", "+00:00"))
    except ValueError:
        raise Recusa(400, "inicio_invalido")
    if dt.tzinfo is None:  # sem fuso é ambíguo: recusa
        raise Recusa(400, "inicio_sem_fuso")
    return dt.astimezone(timezone.utc)


def carregar_servico(conn, loja, servico):
    row = conn.execute(
        """SELECT l.fuso, l.abre, l.fecha, s.duracao_min FROM loja l
           JOIN servico s ON s.loja_id = l.id WHERE l.id = %s AND s.id = %s""", (loja, servico)).fetchone()
    if not row:
        raise Recusa(404, "loja_ou_servico_desconhecido")
    return ZoneInfo(row[0]), row[1], row[2], timedelta(minutes=row[3])


def dentro_expediente(tz, abre, fecha, inicio, fim):
    li, lf = inicio.astimezone(tz), fim.astimezone(tz)
    return (li.date() == lf.date() and li.time() >= abre and lf.time() <= fecha
            and li.minute % 15 == 0 and li.second == 0 and li.microsecond == 0)


def unidade_livre(conn, loja, servico, inicio, fim, ignorar=None):
    """Menor unidade sem reserva ativa e sem bloqueio (almoço/pausa) que cruze [inicio, fim)."""
    row = conn.execute(
        """SELECT u.unit_no FROM unidade u
           WHERE u.loja_id = %(l)s AND u.servico_id = %(s)s
             AND NOT EXISTS (SELECT 1 FROM bloqueio b WHERE b.loja_id = u.loja_id AND b.servico_id = u.servico_id
                             AND b.unit_no = u.unit_no AND b.periodo && tstzrange(%(i)s, %(f)s, '[)'))
             AND NOT EXISTS (SELECT 1 FROM reserva r WHERE r.loja_id = u.loja_id AND r.servico_id = u.servico_id
                             AND r.unit_no = u.unit_no AND r.status = 'ativa' AND r.id IS DISTINCT FROM %(x)s
                             AND r.periodo && tstzrange(%(i)s, %(f)s, '[)'))
           ORDER BY u.unit_no LIMIT 1""",
        {"l": loja, "s": servico, "i": inicio, "f": fim, "x": ignorar}).fetchone()
    return row[0] if row else None


def travar_agenda(conn, loja, servico):
    # Serializa mudanças da mesma loja+serviço (evita deadlock na EXCLUDE, como em nexx-studio#8).
    conn.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (f"agenda/{loja}/{servico}",))


def reserva_json(row):
    rid, loja, servico, unit_no, periodo, pet, cliente, status = row
    return {"id": str(rid), "loja": loja, "servico": servico, "inicio": utc_iso(periodo.lower),
            "fim": utc_iso(periodo.upper), "pet": pet, "cliente": cliente, "status": status}


SELECT_RESERVA = "SELECT id, loja_id, servico_id, unit_no, periodo, pet, cliente, status FROM reserva"


def buscar_reserva(conn, rid, travar=False):
    try:
        rid = UUID(rid)
    except (ValueError, TypeError):
        raise Recusa(404, "reserva_desconhecida")
    row = conn.execute(SELECT_RESERVA + " WHERE id = %s" + (" FOR UPDATE" if travar else ""), (rid,)).fetchone()
    if not row:
        raise Recusa(404, "reserva_desconhecida")
    return row


def gravar_evento(conn, rid, tipo, dados):
    eid = uuid4()
    payload = {"type": tipo, "event_id": str(eid), "reservation_id": str(rid),
               "occurred_at": utc_iso(datetime.now(timezone.utc)), "data": dados}
    conn.execute("INSERT INTO evento (id, reserva_id, tipo, payload) VALUES (%s,%s,%s,%s)",
                 (eid, rid, tipo, Jsonb(payload)))


# ---------------------------------------------------------------- operações

def disponibilidade(conn, loja, servico, dia):
    tz, abre, fecha, dur = carregar_servico(conn, loja, servico)
    try:
        d = date.fromisoformat(dia or "")
    except ValueError:
        raise Recusa(400, "data_invalida")
    cur, fim_dia, vagas = datetime.combine(d, abre, tz), datetime.combine(d, fecha, tz), []
    while cur + dur <= fim_dia:
        i, f = cur.astimezone(timezone.utc), (cur + dur).astimezone(timezone.utc)
        livres = conn.execute(
            """SELECT count(*) FROM unidade u WHERE u.loja_id = %(l)s AND u.servico_id = %(s)s
                 AND NOT EXISTS (SELECT 1 FROM bloqueio b WHERE (b.loja_id, b.servico_id, b.unit_no) = (u.loja_id, u.servico_id, u.unit_no)
                                 AND b.periodo && tstzrange(%(i)s, %(f)s, '[)'))
                 AND NOT EXISTS (SELECT 1 FROM reserva r WHERE (r.loja_id, r.servico_id, r.unit_no) = (u.loja_id, u.servico_id, u.unit_no)
                                 AND r.status = 'ativa' AND r.periodo && tstzrange(%(i)s, %(f)s, '[)'))""",
            {"l": loja, "s": servico, "i": i, "f": f}).fetchone()[0]
        if livres:
            vagas.append({"inicio": utc_iso(i), "fim": utc_iso(f), "vagas": livres})
        cur += PASSO
    conn.rollback()
    return {"loja": loja, "servico": servico, "data": d.isoformat(), "horarios": vagas}


def reservar(conn, chave, corpo_bruto):
    if not chave or not CHAVE_RE.match(chave):
        raise Recusa(400, "idempotency_key_obrigatoria")
    try:
        corpo = json.loads(corpo_bruto or b"")
    except ValueError:
        raise Recusa(400, "json_invalido")
    if not isinstance(corpo, dict) or set(corpo) != CAMPOS_RESERVA or \
            not all(isinstance(corpo[k], str) and corpo[k].strip() for k in CAMPOS_RESERVA):
        raise Recusa(400, "corpo_invalido", "campos exigidos: " + ", ".join(sorted(CAMPOS_RESERVA)))
    sha = hashlib.sha256(json.dumps(corpo, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    inicio = ler_instante(corpo["inicio"])
    with conn.transaction():
        # Serializa a mesma chave: reenvios simultâneos esperam o primeiro terminar.
        conn.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", ("idem/" + chave,))
        prev = conn.execute("SELECT corpo_sha256, reserva_id FROM idempotencia WHERE chave = %s", (chave,)).fetchone()
        if prev:
            if prev[0] != sha:
                raise Recusa(409, "idempotency_key_reusada_com_outro_corpo")
            return 200, reserva_json(buscar_reserva(conn, str(prev[1])))
        tz, abre, fecha, dur = carregar_servico(conn, corpo["loja"], corpo["servico"])
        fim = inicio + dur
        if not dentro_expediente(tz, abre, fecha, inicio, fim):
            raise Recusa(422, "fora_do_expediente")
        travar_agenda(conn, corpo["loja"], corpo["servico"])
        unit = unidade_livre(conn, corpo["loja"], corpo["servico"], inicio, fim)
        if unit is None:
            raise Recusa(409, "sem_vaga")
        rid = uuid4()
        conn.execute(
            """INSERT INTO reserva (id, loja_id, servico_id, unit_no, periodo, pet, cliente, status)
               VALUES (%s,%s,%s,%s,tstzrange(%s,%s,'[)'),%s,%s,'ativa')""",
            (rid, corpo["loja"], corpo["servico"], unit, inicio, fim, corpo["pet"], corpo["cliente"]))
        conn.execute("INSERT INTO idempotencia VALUES (%s,%s,%s)", (chave, sha, rid))
        gravar_evento(conn, rid, "booking.confirmed.v1", {"inicio": utc_iso(inicio), "fim": utc_iso(fim)})
        return 201, reserva_json(buscar_reserva(conn, str(rid)))


def cancelar(conn, rid):
    with conn.transaction():
        row = buscar_reserva(conn, rid, travar=True)
        if row[7] == "ativa":
            conn.execute("UPDATE reserva SET status = 'cancelada' WHERE id = %s", (row[0],))
            gravar_evento(conn, row[0], "booking.cancelled.v1", {})
        return 200, reserva_json(buscar_reserva(conn, rid))


def remarcar(conn, rid, corpo_bruto):
    try:
        corpo = json.loads(corpo_bruto or b"")
    except ValueError:
        raise Recusa(400, "json_invalido")
    if not isinstance(corpo, dict) or set(corpo) != {"inicio"}:
        raise Recusa(400, "corpo_invalido", "campo exigido: inicio")
    novo = ler_instante(corpo["inicio"])
    with conn.transaction():
        row = buscar_reserva(conn, rid, travar=True)
        if row[7] != "ativa":
            raise Recusa(409, "reserva_cancelada")
        if row[4].lower == novo:
            return 200, reserva_json(row)  # mesmo horário: nada muda, sem evento
        tz, abre, fecha, dur = carregar_servico(conn, row[1], row[2])
        fim = novo + dur
        if not dentro_expediente(tz, abre, fecha, novo, fim):
            raise Recusa(422, "fora_do_expediente")
        travar_agenda(conn, row[1], row[2])
        unit = unidade_livre(conn, row[1], row[2], novo, fim, ignorar=row[0])
        if unit is None:
            raise Recusa(409, "sem_vaga")  # rollback: reserva original intacta
        conn.execute("UPDATE reserva SET unit_no = %s, periodo = tstzrange(%s,%s,'[)') WHERE id = %s",
                     (unit, novo, fim, row[0]))
        gravar_evento(conn, row[0], "booking.rescheduled.v1",
                      {"de": utc_iso(row[4].lower), "para": utc_iso(novo)})
        return 200, reserva_json(buscar_reserva(conn, rid))


def painel(conn, loja, dia):
    if not loja:
        raise Recusa(400, "loja_obrigatoria")
    row = conn.execute("SELECT fuso FROM loja WHERE id = %s", (loja,)).fetchone()
    if not row:
        raise Recusa(404, "loja_desconhecida")
    try:
        d = date.fromisoformat(dia or "")
    except ValueError:
        raise Recusa(400, "data_invalida")
    tz = ZoneInfo(row[0])
    i, f = datetime.combine(d, time(0), tz), datetime.combine(d + timedelta(days=1), time(0), tz)
    rows = conn.execute(SELECT_RESERVA + """ WHERE loja_id = %s AND status = 'ativa'
                        AND periodo && tstzrange(%s, %s, '[)') ORDER BY lower(periodo), id""", (loja, i, f)).fetchall()
    conn.rollback()
    return {"loja": loja, "data": d.isoformat(), "reservas": [reserva_json(r) for r in rows]}


# ---------------------------------------------------------------- HTTP

class Handler(BaseHTTPRequestHandler):
    dsn = None

    def log_message(self, *a):  # não registra corpo nem cabeçalhos
        pass

    def _responder(self, status, obj):
        dados = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(dados)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(dados)

    def _pagina(self, arquivo):
        dados = arquivo.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(dados)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(dados)

    def _corpo(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 16384:
            raise Recusa(413, "corpo_grande_demais")
        return self.rfile.read(n) if n else b""

    def _rodar(self, fn):
        try:
            with conectar(self.dsn) as conn:
                res = fn(conn)
            status, obj = res if isinstance(res, tuple) else (200, res)
            self._responder(status, obj)
        except Recusa as e:
            self._responder(e.status, {"erro": e.codigo, "detalhe": e.detalhe})
        except Exception:  # falha fechada, sem vazar detalhes internos
            self._responder(500, {"erro": "erro_interno"})

    def do_GET(self):
        u = urlsplit(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path == "/disponibilidade":
            self._rodar(lambda c: disponibilidade(c, q.get("loja"), q.get("servico"), q.get("data")))
        elif u.path == "/painel/reservas":
            self._rodar(lambda c: painel(c, q.get("loja"), q.get("data")))
        elif u.path in PAGINAS:
            self._pagina(PAGINAS[u.path])
        else:
            self._responder(404, {"erro": "rota_desconhecida"})

    def do_POST(self):
        u = urlsplit(self.path)
        m = re.fullmatch(r"/reservas/([^/]+)/remarcar", u.path)
        try:
            corpo = self._corpo()
        except Recusa as e:
            return self._responder(e.status, {"erro": e.codigo})
        if u.path == "/reservas":
            self._rodar(lambda c: reservar(c, self.headers.get("Idempotency-Key"), corpo))
        elif m:
            self._rodar(lambda c: remarcar(c, m.group(1), corpo))
        else:
            self._responder(404, {"erro": "rota_desconhecida"})

    def do_DELETE(self):
        m = re.fullmatch(r"/reservas/([^/]+)", urlsplit(self.path).path)
        if m:
            self._rodar(lambda c: cancelar(c, m.group(1)))
        else:
            self._responder(404, {"erro": "rota_desconhecida"})


def servidor(dsn, porta=0, host="127.0.0.1"):
    handler = type("H", (Handler,), {"dsn": dsn})
    return ThreadingHTTPServer((host, porta), handler)


if __name__ == "__main__":
    with conectar() as c:
        criar_schema(c)
    srv = servidor(os.environ["AGENDA_DSN"], int(sys.argv[1]) if len(sys.argv) > 1 else 8023)
    print(f"Agenda em http://127.0.0.1:{srv.server_address[1]}")
    srv.serve_forever()
