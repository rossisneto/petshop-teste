"""Testes de aceite da fatia 1 da Agenda (issue #23) contra PostgreSQL descartável.

Pede AGENDA_TEST_DSN apontando para um banco DESCARTÁVEL (o teste apaga e recria o schema public).
Sem a variável, os testes falham (não pulam): a prova exige banco real.
Dados fictícios: Loja Centro (fictícia), funcionários Ana, Beto e Caio, pet Rex, cliente Fulano.
"""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Thread
import json
import os
import sys
import unittest
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(__file__))
import api  # noqa: E402

DIA = "2026-12-26"  # sábado; America/Sao_Paulo = UTC-3 (sem horário de verão)


def h(hh, mm=0):  # horário local da loja -> ISO UTC
    return f"{DIA}T{hh + 3:02d}:{mm:02d}:00Z"


class Agenda(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dsn = os.environ["AGENDA_TEST_DSN"]
        with api.conectar(cls.dsn) as c:
            c.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public")
            c.commit()
            api.criar_schema(c)
        cls.srv = api.servidor(cls.dsn)
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def setUp(self):
        with api.conectar(self.dsn) as c:
            c.execute("TRUNCATE evento, idempotencia, reserva, bloqueio, unidade, servico, loja")
            for loja in ("centro", "bairro"):
                c.execute("INSERT INTO loja VALUES (%s, %s, 'America/Sao_Paulo', '09:00', '18:00')", (loja, "Loja " + loja))
                c.execute("INSERT INTO servico VALUES (%s, 'banho', 30)", (loja,))
                for n, nome in ((1, "Ana"), (2, "Beto"), (3, "Caio")):
                    c.execute("INSERT INTO unidade VALUES (%s, 'banho', %s, %s)", (loja, n, nome))
            # Almoço: Beto e Caio 12h-13h (capacidade 1). Pausa individual da Ana 15h-15h30.
            for n in (2, 3):
                c.execute("INSERT INTO bloqueio VALUES ('centro','banho',%s,tstzrange(%s,%s,'[)'),'almoço')", (n, h(12), h(13)))
            c.execute("INSERT INTO bloqueio VALUES ('centro','banho',1,tstzrange(%s,%s,'[)'),'pausa')", (h(15), h(15, 30)))
            c.commit()
        self.n = 0

    # ---------------------------------------------------------------- utilitários
    def req(self, metodo, caminho, corpo=None, chave=None):
        dados = corpo if isinstance(corpo, bytes) else (json.dumps(corpo).encode() if corpo is not None else None)
        r = urllib.request.Request(self.base + caminho, data=dados, method=metodo)
        r.add_header("Content-Type", "application/json")
        if chave:
            r.add_header("Idempotency-Key", chave)
        try:
            with urllib.request.urlopen(r, timeout=20) as resp:
                return resp.status, json.loads(resp.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def corpo(self, inicio, loja="centro", pet="Rex"):
        return {"loja": loja, "servico": "banho", "inicio": inicio, "pet": pet, "cliente": "Fulano"}

    def reservar(self, inicio, **kw):
        self.n += 1
        return self.req("POST", "/reservas", self.corpo(inicio, **kw), chave=f"{self.id()[-20:]}-{self.n:04d}")

    def sql(self, q, args=()):
        with api.conectar(self.dsn) as c:
            return c.execute(q, args).fetchall()

    def eventos(self, rid, tipo=None):
        return self.sql("SELECT tipo FROM evento WHERE reserva_id = %s" + (" AND tipo = %s" if tipo else ""),
                        (rid, tipo) if tipo else (rid,))

    def vagas(self, inicio, loja="centro"):
        _, d = self.req("GET", f"/disponibilidade?loja={loja}&servico=banho&data={DIA}")
        return next((x["vagas"] for x in d["horarios"] if x["inicio"] == inicio), 0)

    def painel_ids(self, loja="centro"):
        s, d = self.req("GET", f"/painel/reservas?loja={loja}&data={DIA}")
        self.assertEqual(200, s)
        return [r["id"] for r in d["reservas"]]

    # ---------------------------------------------------------------- idempotência
    def test_mesma_chave_mesmo_corpo_devolve_mesma_reserva_um_evento(self):
        s1, r1 = self.req("POST", "/reservas", self.corpo(h(10)), chave="chave-reenvio-0001")
        s2, r2 = self.req("POST", "/reservas", self.corpo(h(10)), chave="chave-reenvio-0001")
        self.assertEqual((201, 200), (s1, s2))
        self.assertEqual(r1, r2)
        self.assertEqual([("booking.confirmed.v1",)], self.eventos(r1["id"]))
        self.assertEqual(1, self.sql("SELECT count(*) FROM reserva")[0][0])

    def test_mesma_chave_outro_corpo_409_sem_gravar(self):
        self.req("POST", "/reservas", self.corpo(h(10)), chave="chave-conflito-01")
        s, r = self.req("POST", "/reservas", self.corpo(h(11)), chave="chave-conflito-01")
        self.assertEqual(409, s)
        self.assertEqual("idempotency_key_reusada_com_outro_corpo", r["erro"])
        self.assertEqual(1, self.sql("SELECT count(*) FROM reserva")[0][0])
        self.assertEqual(1, self.sql("SELECT count(*) FROM evento")[0][0])

    def test_reenvios_simultaneos_geram_uma_reserva(self):
        for rodada in range(5):
            portao = Barrier(6, timeout=10)

            def tentar():
                portao.wait()
                return self.req("POST", "/reservas", self.corpo(h(9 + rodada)), chave=f"chave-simultanea-{rodada}")

            with ThreadPoolExecutor(6) as pool:
                res = [f.result(timeout=30) for f in [pool.submit(tentar) for _ in range(6)]]
            self.assertEqual(1, sum(1 for s, _ in res if s == 201), res)
            self.assertEqual({200, 201}, {s for s, _ in res})
            self.assertEqual(1, len({r["id"] for _, r in res}))
            self.assertEqual(1, len(self.eventos(res[0][1]["id"])))
        self.assertEqual(5, self.sql("SELECT count(*) FROM reserva")[0][0])

    def test_sem_idempotency_key_recusa(self):
        s, r = self.req("POST", "/reservas", self.corpo(h(10)))
        self.assertEqual((400, "idempotency_key_obrigatoria"), (s, r["erro"]))
        self.assertEqual(0, self.sql("SELECT count(*) FROM reserva")[0][0])

    def test_corpo_invalido_recusa(self):
        casos = [b"nao-json", {"loja": "centro"}, {**self.corpo(h(10)), "extra": 1}, {**self.corpo(h(10)), "pet": ""},
                 self.corpo("2026-12-26T10:00:00")]  # último: sem fuso
        for i, c in enumerate(casos):
            s, _ = self.req("POST", "/reservas", c, chave=f"chave-invalida-{i:02d}")
            self.assertEqual(400, s, c)
        self.assertEqual(0, self.sql("SELECT count(*) FROM reserva")[0][0])

    def test_loja_desconhecida_e_fora_do_expediente_recusam(self):
        self.assertEqual(404, self.reservar(h(10), loja="inexistente")[0])
        self.assertEqual(422, self.reservar(h(8, 30))[0])
        self.assertEqual(422, self.reservar(h(17, 45))[0])  # acabaria 18h15
        self.assertEqual(422, self.reservar(h(10, 10))[0])  # fora da grade de 15 min
        self.assertEqual(404, self.req("GET", f"/painel/reservas?loja=inexistente&data={DIA}")[0])
        self.assertEqual(400, self.req("GET", "/painel/reservas?loja=centro&data=ontem")[0])
        self.assertEqual(0, self.sql("SELECT count(*) FROM reserva")[0][0])

    # ---------------------------------------------------------------- capacidade, almoço, pausa
    def test_capacidade_n_e_almoco(self):
        self.assertEqual(3, self.vagas(h(10)))
        self.assertEqual([201, 201, 201, 409], [self.reservar(h(10))[0] for _ in range(4)])
        self.assertEqual(1, self.vagas(h(11, 45)))  # cruza o almoço de Beto e Caio: só Ana
        self.assertEqual(1, self.vagas(h(12)))
        self.assertEqual([201, 409], [self.reservar(h(12))[0] for _ in range(2)])
        self.assertEqual(3, self.vagas(h(13)))  # limite exato: 13h volta a 3
        self.assertEqual(0, self.vagas(h(11, 45)))  # Ana ocupada às 12h

    def test_pausa_individual_afeta_so_a_unidade(self):
        self.assertEqual(2, self.vagas(h(15)))
        self.assertEqual(2, self.vagas(h(14, 45)))  # cruza a pausa: Ana não pode
        self.assertEqual(3, self.vagas(h(15, 30)))
        self.assertEqual(3, self.vagas(h(15), loja="bairro"))  # outra loja não é afetada
        ids = [self.reservar(h(14, 45))[1]["id"] for _ in range(2)]
        self.assertEqual(409, self.reservar(h(14, 45))[0])
        unidades = self.sql("SELECT unit_no FROM reserva WHERE id = ANY(%s::uuid[]) ORDER BY 1", (ids,))
        self.assertEqual([(2,), (3,)], unidades)

    # ---------------------------------------------------------------- cancelamento
    def test_cancelamento_libera_vaga_grava_evento_e_e_idempotente(self):
        ids = [self.reservar(h(10))[1]["id"] for _ in range(3)]
        self.assertEqual(409, self.reservar(h(10))[0])
        s, r = self.req("DELETE", f"/reservas/{ids[0]}")
        self.assertEqual((200, "cancelada"), (s, r["status"]))
        self.assertNotIn(ids[0], self.painel_ids())
        self.assertEqual(1, self.vagas(h(10)))
        s2, r2 = self.req("DELETE", f"/reservas/{ids[0]}")
        self.assertEqual((200, r), (s2, r2))
        self.assertEqual(1, len(self.eventos(ids[0], "booking.cancelled.v1")))
        self.assertEqual(201, self.reservar(h(10))[0])

    def test_cancelar_reserva_desconhecida_recusa(self):
        self.assertEqual(404, self.req("DELETE", "/reservas/00000000-0000-0000-0000-000000000000")[0])
        self.assertEqual(404, self.req("DELETE", "/reservas/nao-e-uuid")[0])

    # ---------------------------------------------------------------- remarcação
    def test_remarcar_sem_vaga_mantem_original(self):
        for _ in range(3):
            self.reservar(h(11))
        rid = self.reservar(h(10))[1]["id"]
        antes = self.sql("SELECT unit_no, periodo, status FROM reserva WHERE id = %s", (rid,))
        s, r = self.req("POST", f"/reservas/{rid}/remarcar", {"inicio": h(11)})
        self.assertEqual((409, "sem_vaga"), (s, r["erro"]))
        self.assertEqual(antes, self.sql("SELECT unit_no, periodo, status FROM reserva WHERE id = %s", (rid,)))
        self.assertEqual([], self.eventos(rid, "booking.rescheduled.v1"))

    def test_remarcar_com_vaga_libera_antiga_ocupa_nova_com_evento(self):
        ids = [self.reservar(h(10))[1]["id"] for _ in range(3)]
        s, r = self.req("POST", f"/reservas/{ids[0]}/remarcar", {"inicio": h(16)})
        self.assertEqual((200, h(16)), (s, r["inicio"]))
        self.assertEqual(ids[0], r["id"])
        self.assertEqual(1, self.vagas(h(10)))
        self.assertEqual(2, self.vagas(h(16)))
        self.assertEqual(1, len(self.eventos(ids[0], "booking.rescheduled.v1")))

    def test_remarcar_para_mesmo_horario_nao_muda(self):
        rid = self.reservar(h(10))[1]["id"]
        s, r = self.req("POST", f"/reservas/{rid}/remarcar", {"inicio": h(10)})
        self.assertEqual((200, h(10)), (s, r["inicio"]))
        self.assertEqual([("booking.confirmed.v1",)], self.eventos(rid))

    def test_remarcar_invalido_ou_cancelada_recusa(self):
        rid = self.reservar(h(10))[1]["id"]
        self.assertEqual(400, self.req("POST", f"/reservas/{rid}/remarcar", {"inicio": "amanha"})[0])
        self.assertEqual(400, self.req("POST", f"/reservas/{rid}/remarcar", {})[0])
        self.assertEqual(422, self.req("POST", f"/reservas/{rid}/remarcar", {"inicio": h(20)})[0])
        self.req("DELETE", f"/reservas/{rid}")
        self.assertEqual(409, self.req("POST", f"/reservas/{rid}/remarcar", {"inicio": h(11)})[0])

    # ---------------------------------------------------------------- celular <-> painel
    def test_reserva_do_celular_aparece_no_painel_com_mesmo_id(self):
        s, r = self.req("POST", "/reservas", self.corpo(h(14), pet="Rex"), chave="celular-0001-abcd")
        self.assertEqual(201, s)
        _, d = self.req("GET", f"/painel/reservas?loja=centro&data={DIA}")
        self.assertEqual([r], d["reservas"])
        self.assertEqual([], self.painel_ids("bairro"))  # outra loja não vê


if __name__ == "__main__":
    unittest.main()
