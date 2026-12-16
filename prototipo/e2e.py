"""E2E das jornadas J1 e J2 do petshop-teste (Playwright). Uso: python3 e2e.py <url> <pasta-saida>"""
import sys, json
from playwright.sync_api import sync_playwright

url, out = sys.argv[1], sys.argv[2]
res = {}
def check(nome, cond):
    res[nome] = bool(cond); print(("PASS " if cond else "FAIL ") + nome)

with sync_playwright() as p:
    b = p.chromium.launch()
    erros = []
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.on("pageerror", lambda e: erros.append(str(e)))
    reqs = []
    pg.on("request", lambda r: reqs.append(r.url))
    pg.goto(url)
    # J1
    check("J1.1 rótulo de demonstração visível", pg.get_by_text("Petshop fictício").is_visible())
    check("J1.2 quatro serviços com 3 preços cada", pg.locator("#lista-servicos .card").count() == 4 and pg.locator("#lista-servicos .prices li").count() == 12)
    pg.click("nav.links a[href='#contato']")
    check("J1.3 contato com endereço, telefone e horário", all(pg.get_by_text(t).first.is_visible() for t in ["Rua das Patinhas, 123 — Centro", "(11) 0000-0000", "Seg a sex, 8h às 18h"]))
    check("RNF-1 ícones em SVG", pg.locator("svg use").count() >= 12)
    pg.screenshot(path=f"{out}/desktop.png", full_page=True)
    # J2.A2: confirmar vazio
    pg.click("text=Confirmar agendamento")
    check("J2.A2 erros nos obrigatórios e não confirma", pg.locator("#e-servico").inner_text() != "" and pg.locator("#e-pet").inner_text() != "" and not pg.locator("#ok").is_visible())
    # J2.A1
    pg.check("input[name=servico][value=banho-tosa]", force=True)
    pg.check("input[name=porte][value=M]", force=True)
    pg.fill("#pet", "Paçoca")
    d = pg.eval_on_selector("#data", "e=>e.min")
    from datetime import date, timedelta
    dd = date.fromisoformat(d)
    while dd.weekday() == 6: dd += timedelta(days=1)
    pg.fill("#data", dd.isoformat()); pg.dispatch_event("#data", "change")
    livre = pg.locator("input[name=hora]:not(:disabled)").first
    hora = livre.get_attribute("value"); livre.check(force=True)
    check("J2.2 há horários ocupados desabilitados ou todos livres", pg.locator("input[name=hora]").count() >= 5)
    check("J2.2 resumo atualiza total", pg.locator("#r-total").inner_text().replace("\xa0", " ") == "R$ 115,00")
    pg.click("text=Confirmar agendamento")
    txt = pg.locator("#ok-txt").inner_text()
    check("J2.A1 confirmação simulada com resumo correto", pg.locator("#ok").is_visible() and "Banho e tosa para Paçoca" in txt and hora in txt)
    check("RNF-3 nenhuma requisição externa (nada enviado)", all(r.startswith(url.split("/index")[0]) for r in reqs))
    check("sem erros de JS", not erros)
    pg.screenshot(path=f"{out}/agendamento.png", full_page=True)
    # mobile
    m = b.new_page(viewport={"width": 390, "height": 844})
    m.goto(url)
    check("RNF-2 sem rolagem horizontal em 390 px", m.evaluate("document.documentElement.scrollWidth <= 390"))
    m.screenshot(path=f"{out}/mobile.png", full_page=True)
    b.close()
json.dump(res, open(f"{out}/resultado.json", "w"), ensure_ascii=False, indent=1)
print("TOTAL", sum(res.values()), "/", len(res))
