#!/usr/bin/env python3
"""Valida os contratos, os exemplos e o catálogo real do index.html.

Uso: python3 contracts/validar.py
Sai com 1 se um exemplo válido for recusado, se um inválido for aceito ou recusado por outro motivo,
ou se faltar exemplo inválido para algum código de erro. Nenhum caso é pulado em silêncio.
"""
import datetime as dt
import json
import pathlib
import re
import sys

import jsonschema

RAIZ = pathlib.Path(__file__).resolve().parent
PAGINA = RAIZ.parent / "prototipo" / "index.html"
JANELA_DIAS = 60
CAMPOS = ("servico", "porte", "pet", "data", "hora")
CODIGOS = {
    "catalogo": {"E-ESTRUTURA", "E-DUPLICADO"},
    "agendamento": {"E-ESTRUTURA", "E-CONTEXTO", *(f"E-{c.upper()}" for c in CAMPOS)},
    "confirmacao": {"E-ESTRUTURA", "E-CONTEXTO", "E-AGENDAMENTO", "E-TOTAL"},
}


def esquema(nome):
    s = json.loads((RAIZ / f"petshop.{nome}.v1.schema.json").read_text("utf-8"))
    jsonschema.Draft7Validator.check_schema(s)
    return jsonschema.Draft7Validator(s)


ESQUEMAS = {n: esquema(n) for n in CODIGOS}


def extrair_catalogo(html):
    """Lê as constantes do index.html; falha se alguma não for encontrada exatamente uma vez."""
    out = {}
    for nome in ("SERVICOS", "PORTES", "HORAS"):
        achados = re.findall(rf"^const {nome}=(\[.*?\]);$", html, re.S | re.M)
        if len(achados) != 1:
            raise ValueError(f"{nome}: esperada 1 definição no index.html, achadas {len(achados)}")
        out[nome] = json.loads(re.sub(r"([{,]\s*)(\w+):", r'\1"\2":', achados[0]))
    return out


def validar_catalogo(dados):
    if not ESQUEMAS["catalogo"].is_valid(dados):
        return {"E-ESTRUTURA"}
    for lista in ("SERVICOS", "PORTES"):
        ids = [x["id"] for x in dados[lista]]
        if len(ids) != len(set(ids)):
            return {"E-DUPLICADO"}
    return set()


def ler_contexto(ctx):
    """hoje_local (dia local do navegador) e horários ocupados na data pedida; ausente ou inválido vira None."""
    try:
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", ctx["hoje_local"]):
            return None
        ocupados = ctx["horarios_ocupados"]
        if not isinstance(ocupados, list) or not all(isinstance(h, str) for h in ocupados):
            return None
        return dt.date.fromisoformat(ctx["hoje_local"]), ocupados
    except (KeyError, TypeError, ValueError):
        return None


def validar_agendamento(dados, ctx, cat):
    contexto = ler_contexto(ctx)
    if contexto is None:
        return {"E-CONTEXTO"}
    hoje, ocupados = contexto
    if not isinstance(dados, dict) or set(dados) - set(CAMPOS):
        return {"E-ESTRUTURA"}
    erros = {f"E-{c.upper()}" for c in CAMPOS if c not in dados}
    erros |= {f"E-{e.path[0].upper()}" for e in ESQUEMAS["agendamento"].iter_errors(dados) if e.path}
    if "E-SERVICO" not in erros and dados["servico"] not in {s["id"] for s in cat["SERVICOS"]}:
        erros.add("E-SERVICO")
    if "E-PET" not in erros and dados["pet"] != dados["pet"].strip():
        erros.add("E-PET")
    if "E-DATA" not in erros:
        try:
            data = dt.date.fromisoformat(dados["data"])
        except ValueError:
            erros.add("E-DATA")
        else:
            if not 1 <= (data - hoje).days <= JANELA_DIAS or data.weekday() == 6:
                erros.add("E-DATA")
    if "E-DATA" in erros:  # sem data válida não há horário a avaliar; a tela também só mostra o erro da data
        return erros - {"E-HORA"}
    if "E-HORA" not in erros:
        hora = dados["hora"]
        if hora not in cat["HORAS"] or hora in ocupados or (data.weekday() == 5 and hora >= "13:00"):
            erros.add("E-HORA")
    return erros


def validar_confirmacao(dados, ctx, cat):
    if ler_contexto(ctx) is None:
        return {"E-CONTEXTO"}
    if not ESQUEMAS["confirmacao"].is_valid(dados):
        return {"E-ESTRUTURA"}
    ag = dados["agendamento"]
    if validar_agendamento(ag, ctx, cat):
        return {"E-AGENDAMENTO"}
    preco = next(s["p"][ag["porte"]] for s in cat["SERVICOS"] if s["id"] == ag["servico"])
    return set() if dados["total_brl"] == preco else {"E-TOTAL"}


def validar(contrato, caso, cat):
    if contrato == "catalogo":
        return validar_catalogo(caso["dados"])
    f = {"agendamento": validar_agendamento, "confirmacao": validar_confirmacao}[contrato]
    return f(caso["dados"], caso.get("contexto"), cat)


def carregar(contrato, tipo):
    casos = json.loads((RAIZ / "examples" / f"{contrato}.{tipo}.json").read_text("utf-8"))
    if not casos:
        raise ValueError(f"{contrato}.{tipo}: nenhum exemplo")
    return casos


def main():
    cat = extrair_catalogo(PAGINA.read_text("utf-8"))
    falhas, total = [], 0

    def conferir(nome, obtido, esperado):
        nonlocal total
        total += 1
        ok = obtido == esperado
        print(f"{'PASS' if ok else 'FAIL'} {nome}: {sorted(obtido) or 'aceito'}")
        if not ok:
            falhas.append(f"{nome}: esperado {sorted(esperado) or 'aceito'}, obtido {sorted(obtido) or 'aceito'}")

    conferir("catalogo/index.html", validar_catalogo(cat), set())
    for contrato, codigos in CODIGOS.items():
        for caso in carregar(contrato, "validos"):
            conferir(f"{contrato}/válido/{caso['nome']}", validar(contrato, caso, cat), set())
        cobertos = set()
        for caso in carregar(contrato, "invalidos"):
            esperado = set(caso["erros"])
            if not esperado:
                raise ValueError(f"{contrato}/{caso['nome']}: exemplo inválido sem erro esperado")
            cobertos |= esperado
            conferir(f"{contrato}/inválido/{caso['nome']}", validar(contrato, caso, cat), esperado)
        conferir(f"{contrato}/códigos sem exemplo inválido", codigos - cobertos, set())
    print(f"{total - len(falhas)} de {total} verificações aprovadas")
    for f in falhas:
        print("ERRO " + f, file=sys.stderr)
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
