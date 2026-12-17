#!/usr/bin/env python3
"""Compara o contrato de agendamento com a página real, exemplo por exemplo.

Uso: python3 contracts/paridade_prototipo.py   (requer Playwright e Chromium; não roda no CI desta tarefa)
Relógio simulado ao meio-dia de São Paulo (15:00 UTC) do dia hoje_local de cada exemplo.
"""
import sys

from playwright.sync_api import sync_playwright

from validar import CAMPOS, PAGINA, carregar

falhas, fora = [], []
with sync_playwright() as p:
    nav = p.chromium.launch()
    for caso in carregar("agendamento", "validos") + carregar("agendamento", "invalidos"):
        d, ctx, esperado = caso["dados"], caso.get("contexto"), set(caso.get("erros", []))
        if esperado & {"E-CONTEXTO", "E-ESTRUTURA"}:
            fora.append(caso["nome"])  # a tela não tem como produzir esta entrada
            continue
        c = nav.new_context(timezone_id="America/Sao_Paulo", locale="pt-BR", reduced_motion="reduce")
        pg = c.new_page()
        pg.clock.install(time=f"{ctx['hoje_local']}T15:00:00Z")
        pg.goto(PAGINA.as_uri())
        # Marca a opção só se ela existir e estiver habilitada, como uma pessoa conseguiria fazer.
        marcar = """([n, v]) => { const e = [...document.querySelectorAll(`input[name=${n}]`)].find(x => x.value === v);
                    if (e && !e.disabled) e.click(); }"""
        for campo in ("servico", "porte"):
            pg.evaluate(marcar, [campo, d.get(campo)])
        if len(d.get("pet", "")) <= 40:
            pg.fill("#pet", d.get("pet", ""))
        else:
            fora.append(caso["nome"])  # maxlength da tela impede a digitação
            c.close()
            continue
        pg.evaluate("v => { const e = document.getElementById('data'); e.value = v; e.dispatchEvent(new Event('change', {bubbles: true})); }",
                    d.get("data", ""))
        pg.evaluate(marcar, ["hora", d.get("hora")])
        pg.click("button[type=submit]")
        obtido = {f"E-{x.upper()}" for x in CAMPOS if pg.locator(f"#e-{x}").inner_text()}
        confirmou = pg.locator("#ok").is_visible()
        ocupados = pg.evaluate("d => ocupados(d)", d["data"]) if "data" in d else ctx["horarios_ocupados"]
        ok = obtido == esperado and confirmou == (not esperado)
        if not esperado or "E-HORA" in esperado:  # o horário só é avaliado nestes casos
            ok = ok and ocupados == ctx["horarios_ocupados"]
        print(f"{'PASS' if ok else 'FAIL'} {caso['nome']}: {sorted(obtido) or 'confirmado'}")
        if not ok:
            falhas.append(caso["nome"])
        c.close()
    nav.close()
print(f"Fora do alcance da tela, não comparados ({len(fora)}): {', '.join(fora)}")
sys.exit(1 if falhas else 0)
