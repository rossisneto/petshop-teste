"""Verificação da origem dos dados exibidos por tela (petshop-teste-10-4).

Confere, tela a tela, que só aparece dado real do próprio navegador (autorização A2) ou dado rotulado como simulação
(autorização A1), e que valor desconhecido aparece como N/V, nunca como zero ou exemplo. Inclui casos negativos:
catálogo ausente e catálogo com preço zero não podem virar "R$ 0,00" nem vitrine.

Uso: python3 prototipo/e2e_origem.py <pasta-de-evidencias>   (requer Playwright e Chromium)
Serve o index.html em 127.0.0.1. Relógio simulado 2026-12-16T15:00:00Z (UTC), fuso America/Sao_Paulo.
Grava resultado-origem.json com o SHA do commit e o sha256 do index.html. Sai com 1 se algo falhar.
"""
import functools, hashlib, http.server, json, pathlib, re, subprocess, sys, threading
from playwright.sync_api import sync_playwright

AQUI = pathlib.Path(__file__).resolve().parent
PAGINA = AQUI / "index.html"
SAIDA = pathlib.Path(sys.argv[1]); SAIDA.mkdir(parents=True, exist_ok=True)
AGORA_UTC = "2026-12-16T15:00:00Z"
ORIGINAL = PAGINA.read_text("utf-8")
LINHA = re.findall(r"^const SERVICOS=\[.*?\];$", ORIGINAL, re.S | re.M)
assert len(LINHA) == 1, "SERVICOS: esperada 1 definição"
# Texto proibido em qualquer tela: valor inventado no lugar de desconhecido, ou falha de dado vazando para a tela.
PROIBIDO = re.compile(r"R\$\s*0,00|\bNaN\b|undefined|Invalid Date|\bnull\b|menos de um minuto")
VISIVEL = """id => { const r = id ? document.getElementById(id) : document.body; if (!r) return null;
  const w = document.createTreeWalker(r, NodeFilter.SHOW_TEXT); let t = '';
  while (w.nextNode()) { const e = w.currentNode.parentElement;
    if (e.checkVisibility({opacityProperty: true, visibilityProperty: true}) && e.getClientRects().length) t += w.currentNode.data; }
  return t.replace(/\\s+/g, ' '); }"""
# Tela -> (id do elemento, rótulos de origem que têm de estar visíveis nela)
TELAS = {
    "Aviso global": ("aviso-demo", ["Demonstração.", "serviços, preços, horários, endereço e telefones são exemplos", "Nenhum dado é enviado ou gravado"]),
    "Início": ("inicio", ["Tempo para agendar: N/V", "não medido"]),
    "Serviços (J1.2)": ("servicos", ["serviços e valores fictícios"]),
    "Agendamento (J2.1/J2.2)": ("agendar", ["serviços, preços e horários fictícios", "Horários e ocupação simulados"]),
    "Resumo (J2.2)": ("painel-resumo", ["Valores fictícios"]),
    "Confirmação (J2.3)": ("ok", ["Agendamento simulado", "serviço, valor e horário fictícios", "nenhum dado foi enviado ou gravado"]),
    "Contato (J1.3)": ("contato", ["Dados de exemplo.", "fictício"]),
}
res = {}


def check(nome, cond):
    res[nome] = bool(cond)
    print(("PASS " if cond else "FAIL ") + nome)


def git(*a):
    return subprocess.run(["git", *a], cwd=AQUI, capture_output=True, text=True).stdout.strip()


class Mudo(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Mudo, directory=str(AQUI)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}/index.html"


def abrir(nav, larg=1440, servicos=None):
    ctx = nav.new_context(viewport={"width": larg, "height": 900}, timezone_id="America/Sao_Paulo", locale="pt-BR")
    pg = ctx.new_page(); pg.clock.install(time=AGORA_UTC)
    pedidos, erros = [], []
    pg.on("request", lambda r: pedidos.append((r.method, r.url)))
    pg.on("pageerror", lambda e: erros.append(str(e)))
    if servicos is not None:
        corpo = ORIGINAL.replace(LINHA[0], f"const SERVICOS={servicos};")
        pg.route(URL, lambda rota: rota.fulfill(status=200, content_type="text/html; charset=utf-8", body=corpo))
    pg.goto(URL)
    return ctx, pg, pedidos, erros


def agendar(pg):
    for n, v in (("servico", "banho"), ("porte", "M")):
        pg.locator("label.opt").filter(has=pg.locator(f"input[name={n}][value={v}]")).click()
    pg.fill("#pet", "Paçoca"); pg.fill("#data", "2026-12-18"); pg.dispatch_event("#data", "change")
    pg.locator("label.opt").filter(has=pg.locator("input[name=hora]:not(:disabled)")).first.click()
    pg.click("button[type=submit]")


with sync_playwright() as p:
    nav = p.chromium.launch()
    for larg in (360, 1440):
        ctx, pg, pedidos, erros = abrir(nav, larg)
        # Antes de escolher: o resumo não inventa valor (nada de R$ 0,00), mostra "—" por ainda não haver escolha.
        check(f"{larg}px resumo vazio mostra — e não zero", pg.text_content("#r-total").strip() == "—")
        check(f"{larg}px controle: confirmação oculta não conta como visível", pg.evaluate(VISIVEL, "ok").strip() == "")
        agendar(pg)
        for tela, (alvo, rotulos) in TELAS.items():
            txt = pg.evaluate(VISIVEL, alvo) or ""
            for r in rotulos:
                check(f"{larg}px {tela}: rótulo '{r}' visível", r in txt)
        tudo = pg.evaluate(VISIVEL, None)
        check(f"{larg}px nenhum texto proibido (R$ 0,00, NaN, null, undefined, 'menos de um minuto')", not PROIBIDO.search(tudo))
        # Dado real (A2): o nome digitado e a data escolhida voltam idênticos, sem troca por exemplo.
        check(f"{larg}px dado real: pet digitado no resumo e na confirmação", pg.text_content("#r-pet") == "Paçoca" and "Paçoca" in pg.text_content("#ok-txt"))
        check(f"{larg}px dado real: data mínima = amanhã no dia local (17/12)", pg.get_attribute("#data", "min") == "2026-12-17")
        check(f"{larg}px só GET à própria página, sem envio", all(m == "GET" and u.startswith(URL.rsplit("/", 1)[0]) for m, u in pedidos))
        check(f"{larg}px sem erro de JavaScript", not erros)
        pg.screenshot(path=str(SAIDA / f"origem-{larg}.png"), full_page=True)
        ctx.close()
    # Placeholder não pode virar valor: ao abrir, o campo está vazio e o resumo não mostra o exemplo.
    ctx, pg, _, _ = abrir(nav)
    check("negativo: exemplo do placeholder não aparece como nome do pet", pg.input_value("#pet") == "" and pg.text_content("#r-pet") == "—")
    ctx.close()
    # Negativos de fonte: catálogo ausente, preço zero, preço ausente -> erro explícito, sem preço nem vitrine.
    for nome, valor in (("catálogo null", "null"),
                        ("preço zero", '[{id:"banho",nome:"Banho",desc:"x",ico:"i-drop",p:{P:0,M:60,G:80}}]'),
                        ("preço ausente", '[{id:"banho",nome:"Banho",desc:"x",ico:"i-drop",p:{P:45,G:80}}]')):
        ctx, pg, _, erros = abrir(nav, servicos=valor)
        tudo = pg.evaluate(VISIVEL, None)
        check(f"negativo {nome}: alerta de serviços indisponíveis", pg.locator("#lista-servicos [role=alert]").count() == 1)
        check(f"negativo {nome}: nenhum preço na tela (nem R$ 0,00)", "R$" not in pg.evaluate(VISIVEL, "servicos") and not PROIBIDO.search(tudo))
        check(f"negativo {nome}: confirmar desabilitado", pg.is_disabled("button[type=submit]"))
        pg.evaluate("document.getElementById('form').requestSubmit()")
        check(f"negativo {nome}: envio forçado não gera confirmação nem total", pg.evaluate(VISIVEL, "ok").strip() == "" and pg.text_content("#r-total") == "—")
        if nome == "catálogo null":
            pg.screenshot(path=str(SAIDA / "origem-negativo-catalogo-null.png"), full_page=True)
        ctx.close()
    nav.close()
srv.shutdown()

sujo = bool(git("status", "--porcelain", "--", str(PAGINA)))
check("index.html sem mudança não commitada (o SHA identifica o que foi testado)", not sujo)
out = {"tarefa": "petshop-teste-10-4", "sha": git("rev-parse", "HEAD"), "index_html_sha256": hashlib.sha256(PAGINA.read_bytes()).hexdigest(),
       "relogio_utc": AGORA_UTC, "fuso_navegador": "America/Sao_Paulo", "aprovados": sum(res.values()), "total": len(res), "resultados": res}
json.dump(out, open(SAIDA / "resultado-origem.json", "w"), ensure_ascii=False, indent=1)
print("TOTAL", sum(res.values()), "/", len(res))
sys.exit(0 if all(res.values()) else 1)
