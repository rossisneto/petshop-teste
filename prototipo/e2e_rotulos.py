"""Confere na tela os rótulos declarados em dados/inventario.json, em 360, 768 e 1440 px.

Uso: python3 prototipo/e2e_rotulos.py <pasta-de-evidencias>   (requer Playwright e Chromium)
Relógio simulado: 2026-12-16T15:00:00Z, fuso America/Sao_Paulo. Sai com 1 se algo falhar.
"""
import hashlib, json, pathlib, sys
from playwright.sync_api import sync_playwright

AQUI = pathlib.Path(__file__).resolve().parent
SAIDA = pathlib.Path(sys.argv[1]); SAIDA.mkdir(parents=True, exist_ok=True)
FONTES = json.loads((AQUI.parent / "dados" / "inventario.json").read_text("utf-8"))["fontes"]
res = {}
# Texto realmente visível: ignora nós ocultos por display, visibility, opacidade ou tamanho zero.
VISIVEL = """id => { const r = document.getElementById(id); if (!r) return '';
  const w = document.createTreeWalker(r, NodeFilter.SHOW_TEXT); let t = '';
  while (w.nextNode()) { const e = w.currentNode.parentElement;
    if (e.checkVisibility({opacityProperty: true, visibilityProperty: true}) && e.getClientRects().length) t += w.currentNode.data; }
  return t.replace(/\\s+/g, ' '); }"""


def check(nome, cond):
    res[nome] = bool(cond)
    print(("PASS " if cond else "FAIL ") + nome)


with sync_playwright() as p:
    nav = p.chromium.launch()
    for larg in (360, 768, 1440):
        ctx = nav.new_context(viewport={"width": larg, "height": 900}, timezone_id="America/Sao_Paulo", locale="pt-BR", reduced_motion="reduce")
        pg = ctx.new_page(); pg.clock.install(time="2026-12-16T15:00:00Z"); pg.goto((AQUI / "index.html").as_uri())
        check(f"{larg}px controle: confirmação oculta não conta como visível", pg.evaluate(VISIVEL, "ok").strip() == "")
        for n, v in (("servico", "banho"), ("porte", "M")):
            pg.locator("label.opt").filter(has=pg.locator(f"input[name={n}][value={v}]")).click()
        pg.fill("#pet", "Paçoca"); pg.fill("#data", "2026-12-18"); pg.dispatch_event("#data", "change")
        check(f"{larg}px há horário ocupado na tela", "ocupado" in pg.evaluate(VISIVEL, "slots"))
        pg.locator("label.opt").filter(has=pg.locator("input[name=hora]:not(:disabled)")).first.click()
        pg.click("button[type=submit]")
        for f in FONTES:
            for r in f["rotulos"]:
                check(f"{larg}px {f['id']} rótulo visível em #{r['local']}", r["texto"] in pg.evaluate(VISIVEL, r["local"]))
        check(f"{larg}px sem rolagem horizontal", pg.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        if larg != 768:
            pg.screenshot(path=str(SAIDA / f"rotulos-{larg}.png"), full_page=True)
    nav.close()

sha = hashlib.sha256((AQUI / "index.html").read_bytes()).hexdigest()
json.dump({"index_html_sha256": sha, "aprovados": sum(res.values()), "total": len(res), "resultados": res},
          open(SAIDA / "resultado-rotulos.json", "w"), ensure_ascii=False, indent=1)
print("TOTAL", sum(res.values()), "/", len(res))
sys.exit(0 if all(res.values()) else 1)
