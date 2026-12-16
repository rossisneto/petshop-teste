#!/usr/bin/env python3
"""Confere dados/inventario.json contra prototipo/index.html. Só biblioteca padrão.

Uso: python3 dados/validar_inventario.py
Recusa fonte incompleta, de outro projeto, constante não inventariada e dado sintético ou N/V sem rótulo no
local declarado. Confere texto no HTML estático; a visibilidade na tela é do prototipo/e2e_rotulos.py.
"""
import datetime as dt
import json
import pathlib
import re
import sys
from html.parser import HTMLParser

RAIZ = pathlib.Path(__file__).resolve().parent
PAGINA = RAIZ.parent / "prototipo" / "index.html"
PROJETO = "petshop-teste"
ORIGENS = {"real", "sintetica", "nv"}
VAZIOS = {"", "-", "—", "?", "n/a", "n/v", "nv", "tbd", "a definir", "pendente"}
SEM_FECHAMENTO = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Textos(HTMLParser):
    """Texto de cada elemento com id, incluindo os filhos e excluindo script e style."""

    def __init__(self):
        super().__init__()
        self.pilha, self.por_id = [], {}

    def handle_starttag(self, tag, attrs):
        if tag in SEM_FECHAMENTO:
            return
        ident = dict(attrs).get("id")
        self.pilha.append((tag, ident))
        if ident:
            self.por_id.setdefault(ident, "")

    def handle_endtag(self, tag):
        for i in range(len(self.pilha) - 1, -1, -1):
            if self.pilha[i][0] == tag:
                del self.pilha[i:]
                return

    def handle_data(self, texto):
        if any(t in ("script", "style") for t, _ in self.pilha):
            return
        for _, ident in self.pilha:
            if ident:
                self.por_id[ident] += texto


def normal(s):
    return " ".join(s.split())


def preenchido(v):
    return isinstance(v, str) and v.strip().lower() not in VAZIOS


def data_iso(v):
    try:
        return isinstance(v, str) and dt.date.fromisoformat(v).isoformat() == v
    except ValueError:
        return False


def simbolos_da_pagina(html):
    """Constantes em maiúsculas e a função ocupados(): o que a página usa como dado."""
    return set(re.findall(r"^\s*(?:const|let|var)\s+([A-Z][A-Z0-9_]*)\s*=", html, re.M)) | set(
        re.findall(r"^\s*function\s+(ocupados)\b", html, re.M))


def validar(inv, html):
    """Devolve o conjunto de códigos de erro; vazio quer dizer aceito."""
    if not isinstance(inv, dict) or inv.get("schema") != "petshop.inventario.v1":
        return {"E-ESTRUTURA"}
    if inv.get("project_id") != PROJETO:
        return {"E-PROJETO"}
    fontes = inv.get("fontes")
    if not isinstance(fontes, list) or not fontes or not all(isinstance(f, dict) for f in fontes):
        return {"E-ESTRUTURA"}
    erros = set() if data_iso(inv.get("conferido_em_utc")) else {"E-ESTRUTURA"}
    leitor = Textos()
    leitor.feed(html)
    ids, declarados = [], []
    for f in fontes:
        ids.append(str(f.get("id")))
        if not preenchido(f.get("id")) or not preenchido(f.get("nome")):
            erros.add("E-ESTRUTURA")
        origem = f.get("origem")
        if not isinstance(origem, str) or origem not in ORIGENS:
            erros.add("E-ORIGEM")
        if not preenchido(f.get("fonte")):
            erros.add("E-FONTE")
        if not preenchido(f.get("dono")):
            erros.add("E-DONO")
        aut = f.get("autorizacao")
        aut = aut if isinstance(aut, dict) else {}
        autorizada = (aut.get("situacao") == "autorizada" and preenchido(aut.get("por"))
                      and preenchido(aut.get("base")) and data_iso(aut.get("em")))
        sem_registro = origem == "nv" and aut.get("situacao") == "nv" and preenchido(aut.get("motivo"))
        if not (autorizada or sem_registro):
            erros.add("E-AUTORIZACAO")
        simbolos = f.get("simbolos")
        if isinstance(simbolos, list) and all(isinstance(s, str) for s in simbolos):
            declarados += simbolos
        else:
            erros.add("E-ESTRUTURA")
        rotulos = f.get("rotulos")
        if not isinstance(rotulos, list) or (origem != "real" and not rotulos):
            erros.add("E-ROTULO")
            continue
        for r in rotulos:
            if (not isinstance(r, dict) or not preenchido(r.get("local")) or not preenchido(r.get("texto"))
                    or normal(r["texto"]) not in normal(leitor.por_id.get(r["local"], ""))):
                erros.add("E-ROTULO")
    if len(ids) != len(set(ids)) or len(declarados) != len(set(declarados)):
        erros.add("E-DUPLICADO")
    if set(declarados) != simbolos_da_pagina(html):
        erros.add("E-COBERTURA")
    return erros


def main():
    inv = json.loads((RAIZ / "inventario.json").read_text("utf-8"))
    erros = validar(inv, PAGINA.read_text("utf-8"))
    for e in sorted(erros):
        print("ERRO " + e, file=sys.stderr)
    if not erros:
        print(f"PASS inventário: {len(inv['fontes'])} fontes declaradas e rotuladas")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
