"""Homologação da jornada J1 (conhecer serviços e contatar) no SHA atual, com cenários negativos.

Uso: python3 prototipo/e2e_j1.py <pasta-de-evidencias>
Serve o index.html ao lado deste arquivo em 127.0.0.1 (ambiente local identificado por SHA, premissa A1 do plano)
e grava resultado-j1.json com o SHA do commit. Sai com código 1 se algo falhar ou se a árvore tiver mudança não
commitada no index.html (o SHA não identificaria o que foi testado).
Relógio simulado; instante em UTC, fuso do navegador America/Sao_Paulo (UTC-3).
"""
import datetime as dt, functools, hashlib, http.server, json, pathlib, re, subprocess, sys, threading
from playwright.sync_api import sync_playwright

AQUI = pathlib.Path(__file__).resolve().parent
PAGINA = AQUI / "index.html"
SAIDA = pathlib.Path(sys.argv[1]); SAIDA.mkdir(parents=True, exist_ok=True)
AGORA_UTC = "2026-12-16T15:00:00Z"
CONTATO = ["Rua das Patinhas, 123", "(11) 0000-0000", "WhatsApp", "(11) 90000-0000", "Seg a sex, 8h às 18h", "Sábado, 8h às 13h"]
ORIGINAL = PAGINA.read_text("utf-8")
_ACHADOS = re.findall(r"^const SERVICOS=\[.*?\];$", ORIGINAL, re.S | re.M)
assert len(_ACHADOS) == 1, "SERVICOS: esperada 1 definição"
LINHA_SERVICOS = _ACHADOS[0]  # bloco inteiro da constante, mesma regra de contracts/validar.py
res = {}


def check(nome, cond):
    res[nome] = bool(cond)
    print(("PASS " if cond else "FAIL ") + nome)


def git(*a):
    return subprocess.run(["git", *a], cwd=AQUI, capture_output=True, text=True).stdout.strip()


sha = git("rev-parse", "HEAD")
sujo = bool(git("status", "--porcelain", "--", str(PAGINA)))


class Mudo(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Mudo, directory=str(AQUI)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_port}/"
reqs, erros = [], []
# Catálogo trocado só na resposta servida ao navegador; o arquivo em disco não muda.
QUEBRAS = {
    "catálogo ausente (null)": "const SERVICOS=null;",
    "catálogo vazio": "const SERVICOS=[];",
    "preço ausente": LINHA_SERVICOS.replace("p:{P:45,M:60,G:80}", "p:{P:45,M:60}"),
    "preço não numérico": LINHA_SERVICOS.replace("P:45", 'P:"45"'),
    "preço zero": LINHA_SERVICOS.replace("P:45", "P:0"),
    "nome vazio": LINHA_SERVICOS.replace('nome:"Banho"', 'nome:""'),
}

with sync_playwright() as p:
    nav = p.chromium.launch()

    def abrir(largura=1280, catalogo=None):
        ctx = nav.new_context(viewport={"width": largura, "height": 900},
                              timezone_id="America/Sao_Paulo", locale="pt-BR", reduced_motion="reduce")
        pg = ctx.new_page()
        pg.on("request", lambda r: reqs.append((r.method, r.url)))
        pg.on("pageerror", lambda e: erros.append(str(e)))
        if catalogo is not None:
            corpo = ORIGINAL.replace(LINHA_SERVICOS, catalogo, 1)
            assert corpo != ORIGINAL or catalogo == LINHA_SERVICOS
            pg.route("**/index.html", lambda r: r.fulfill(status=200, content_type="text/html; charset=utf-8", body=corpo))
        pg.clock.install(time=AGORA_UTC)
        pg.goto(base + "index.html")
        return pg

    def foto(pg, n): pg.screenshot(path=str(SAIDA / n), full_page=False)

    # J1 no desktop, do primeiro ao último passo
    pg = abrir()
    check("J1.1 petshop, rótulo de demonstração e vitrine com 4 serviços",
          pg.locator("h1").is_visible() and pg.locator(".demo").is_visible()
          and "fictício" in pg.locator(".demo").inner_text() and pg.locator("#lista-servicos .card").count() == 4
          and pg.locator(".falha").count() == 0)
    foto(pg, "j1-1-inicio.png")
    pg.click("nav.links a[href='#servicos']")
    cards = pg.locator("#lista-servicos .card").all()
    precos = [c.locator(".prices li b").all_inner_texts() for c in cards]
    check("J1.2 cada serviço com descrição, 3 preços em R$ e rótulo fictício",
          all(c.locator("p").inner_text().strip() for c in cards) and all(len(x) == 3 and all("R$" in v for v in x) for x in precos)
          and pg.locator("#servicos .tag").is_visible())
    check("J1.2 preços batem com o catálogo (Banho e tosa M = R$ 115,00)",
          [n.replace("\xa0", " ") for n in precos[2]] == ["R$ 90,00", "R$ 115,00", "R$ 150,00"])
    pg.locator("#servicos").scroll_into_view_if_needed(); foto(pg, "j1-2-servicos.png")
    pg.click("nav.links a[href='#contato']")
    txt = pg.locator("#contato").inner_text()
    check("J1.3 endereço, telefone, WhatsApp, horário e rótulo fictício",
          all(t in txt for t in CONTATO) and pg.locator("#contato .tag").is_visible() and pg.url.endswith("#contato"))
    foto(pg, "j1-3-contato.png")

    # J1 no celular (D3): atalho para contato visível até 720 px
    pg = abrir(largura=360)
    check("J1.D3 celular 360 px: menu oculto e atalho de contato visível",
          not pg.locator("nav.links").is_visible() and pg.locator("#atalho-contato").is_visible())
    pg.click("#atalho-contato")
    check("J1.D3 atalho leva ao contato", pg.url.endswith("#contato") and pg.locator("#contato .card").first.is_visible())
    sem_rolagem = pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    check("J1.D3 sem rolagem horizontal em 360 px", sem_rolagem)
    foto(pg, "j1-d3-celular-contato.png")
    pg = abrir(largura=1280)
    check("J1.D3 atalho some no desktop (menu cobre)", not pg.locator("#atalho-contato").is_visible())

    # Negativos: fonte do catálogo indisponível ou malformada => erro explícito, nenhum preço ou serviço fictício
    for nome, linha in QUEBRAS.items():
        pg = abrir(catalogo=linha)
        alerta = pg.locator("#lista-servicos .falha[role=alert]")
        check(f"J1.N recusa {nome}: erro explícito, sem cards nem preços",
              alerta.is_visible() and "indisponíveis" in alerta.inner_text()
              and pg.locator("#lista-servicos .card").count() == 0 and "R$" not in pg.locator("#lista-servicos").inner_text()
              and pg.locator("#opt-servico input").count() == 0 and pg.locator("button[type=submit]").is_disabled()
              and all(t in pg.locator("#contato").inner_text() for t in CONTATO[:2]))
        if nome == "preço ausente":
            pg.locator("#servicos").scroll_into_view_if_needed(); foto(pg, "j1-n-catalogo-invalido.png")
    # Controle: a mesma rota com o catálogo original renderiza normalmente (o teste negativo não é falso positivo)
    pg = abrir(catalogo=LINHA_SERVICOS)
    check("J1.N controle: catálogo original pela mesma rota mostra 4 serviços", pg.locator("#lista-servicos .card").count() == 4)

    nav.close()

check("Nenhuma requisição além da própria página", all(u.startswith(base) and m == "GET" for m, u in reqs))
check("Nenhum erro de JavaScript", not erros)
check("index.html sem mudança não commitada (SHA identifica o testado)", not sujo)
srv.shutdown()
ok = all(res.values())
(SAIDA / "resultado-j1.json").write_text(json.dumps({
    "jornada": "J1", "sha": sha, "ambiente": "local 127.0.0.1, Chromium Playwright (premissa A1)",
    "executado_em_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "relogio_simulado_utc": AGORA_UTC, "fuso_navegador": "America/Sao_Paulo",
    "index_html_sha256": hashlib.sha256(PAGINA.read_bytes()).hexdigest(),
    "aprovadas": sum(res.values()), "total": len(res), "verificacoes": res}, ensure_ascii=False, indent=2) + "\n", "utf-8")
print(f"{sum(res.values())} de {len(res)} verificações aprovadas no SHA {sha}")
sys.exit(0 if ok else 1)
