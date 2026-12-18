"""Homologação da jornada J2 (agendar banho e tosa) no SHA atual, com cenários negativos e virada do dia (D4).

Uso: python3 prototipo/e2e_j2.py <pasta-de-evidencias>
Serve o index.html ao lado deste arquivo em 127.0.0.1 (ambiente local identificado por SHA, premissa A1 do plano)
e grava resultado-j2.json com o SHA do commit. Sai com código 1 se algo falhar ou se a árvore tiver mudança não
commitada no index.html (o SHA não identificaria o que foi testado).
Relógio simulado; instantes em UTC, fuso do navegador America/Sao_Paulo (UTC-3). Datas do formulário: dia local.
"""
import datetime as dt, functools, hashlib, http.server, json, pathlib, re, subprocess, sys, threading
from playwright.sync_api import sync_playwright

AQUI = pathlib.Path(__file__).resolve().parent
PAGINA = AQUI / "index.html"
SAIDA = pathlib.Path(sys.argv[1]); SAIDA.mkdir(parents=True, exist_ok=True)
QUARTA_UTC = "2026-12-16T15:00:00Z"          # 12h de quarta, 16/12, em São Paulo
VESPERA_UTC = "2026-12-17T02:30:00Z"         # 23h30 de 16/12 em São Paulo (já 17/12 em UTC)
SEXTA, SABADO, DOMINGO = "2026-12-18", "2026-12-19", "2026-12-20"
ORIGINAL = PAGINA.read_text("utf-8")
_ACHADOS = re.findall(r"^const SERVICOS=\[.*?\];$", ORIGINAL, re.S | re.M)
assert len(_ACHADOS) == 1, "SERVICOS: esperada 1 definição"
LINHA_SERVICOS = _ACHADOS[0]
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

with sync_playwright() as p:
    nav = p.chromium.launch()

    def abrir(agora=QUARTA_UTC, largura=1280, catalogo=None):
        ctx = nav.new_context(viewport={"width": largura, "height": 900},
                              timezone_id="America/Sao_Paulo", locale="pt-BR", reduced_motion="reduce")
        pg = ctx.new_page()
        pg.on("request", lambda r: reqs.append((r.method, r.url)))
        pg.on("pageerror", lambda e: erros.append(str(e)))
        if catalogo is not None:
            corpo = ORIGINAL.replace(LINHA_SERVICOS, catalogo, 1)
            pg.route("**/index.html", lambda r: r.fulfill(status=200, content_type="text/html; charset=utf-8", body=corpo))
        pg.clock.install(time=agora)
        pg.goto(base + "index.html")
        return pg

    def escolher(pg, seletor):  # clique real no rótulo visível
        pg.locator("label.opt").filter(has=pg.locator(seletor)).first.click()

    def data(pg, d):
        pg.fill("#data", d); pg.dispatch_event("#data", "change")

    def preencher(pg, servico="banho-tosa", porte="M", pet="Paçoca", d=SEXTA, hora=True):
        if servico: escolher(pg, f"input[name=servico][value={servico}]")
        if porte: escolher(pg, f"input[name=porte][value={porte}]")
        if pet is not None: pg.fill("#pet", pet)
        if d: data(pg, d)
        if d and hora: escolher(pg, "input[name=hora]:not(:disabled)")

    def confirmar(pg): pg.click("button[type=submit]")
    def confirmado(pg): return pg.locator("#ok").is_visible()
    def foto(pg, n): pg.screenshot(path=str(SAIDA / n))
    def txt(pg, s): return pg.locator(s).inner_text().replace("\xa0", " ")

    # J2 no desktop, do primeiro ao último passo
    pg = abrir()
    pg.click("header .btn-primary")
    check("J2.1 Agendar leva à tela de agendamento", pg.url.endswith("#agendar") and pg.locator("#form").is_visible())
    foto(pg, "j2-1-agendar.png")
    preencher(pg)
    hora = pg.locator("input[name=hora]:checked").get_attribute("value")
    check("J2.2 datas de amanhã (17/12) a 60 dias (14/02) no dia local",
          pg.get_attribute("#data", "min") == "2026-12-17" and pg.get_attribute("#data", "max") == "2027-02-14")
    check("J2.2 resumo com serviço, porte, pet e total",
          [txt(pg, s) for s in ("#r-servico", "#r-porte", "#r-pet", "#r-total")] == ["Banho e tosa", "Médio", "Paçoca", "R$ 115,00"])
    pg.locator("#fs-quando").scroll_into_view_if_needed(); foto(pg, "j2-2-preenchido.png")
    confirmar(pg); t = txt(pg, "#ok")
    check("J2.3 confirmação simulada com resumo correto e aviso de que nada foi enviado",
          confirmado(pg) and all(x in t for x in ["simulado", "Banho e tosa para Paçoca", "porte médio", hora, "R$ 115,00", "nenhum dado foi enviado"]))
    foto(pg, "j2-3-confirmacao.png")
    confirmar(pg)
    check("J2.3 confirmar de novo não duplica (idempotente)", pg.locator("#ok").count() == 1 and txt(pg, "#ok") == t)
    escolher(pg, "input[name=porte][value=G]")
    check("J2.C7 trocar porte remove a confirmação e recalcula", not confirmado(pg) and "150,00" in txt(pg, "#r-total"))
    pg.reload()
    check("J2.C8 recarregar limpa tudo, sem cookie nem armazenamento",
          pg.input_value("#pet") == "" and not confirmado(pg) and not pg.context.cookies()
          and pg.evaluate("localStorage.length + sessionStorage.length") == 0)

    # J2 no celular 360 px
    pg = abrir(largura=360); preencher(pg, servico="banho", porte="P", d=SABADO); confirmar(pg)
    check("J2 celular 360 px: confirma sem rolagem horizontal",
          confirmado(pg) and "R$ 45,00" in txt(pg, "#ok") and pg.evaluate("document.documentElement.scrollWidth <= innerWidth"))
    foto(pg, "j2-celular-360-confirmacao.png")

    # Negativos J2.A2 e J2.C1 a C4: um campo ausente ou inválido por vez
    for nome, kw, alvo, msg in [
        ("sem serviço", {"servico": None}, "#e-servico", "Escolha um serviço."),
        ("sem porte", {"porte": None}, "#e-porte", "Escolha o porte do pet."),
        ("sem nome", {"pet": None}, "#e-pet", "Informe o nome do pet"),
        ("nome só com espaços", {"pet": "    "}, "#e-pet", "Informe o nome do pet"),
        ("nome com 1 letra", {"pet": " P "}, "#e-pet", "Informe o nome do pet"),
        ("sem data", {"d": None}, "#e-data", "Escolha uma data."),
        ("sem horário", {"hora": False}, "#e-hora", "Escolha um horário"),
        ("domingo", {"d": DOMINGO, "hora": False}, "#e-data", "Fechado aos domingos."),
        ("hoje", {"d": "2026-12-16"}, "#e-data", "Escolha uma data entre amanhã"),
        ("além de 60 dias", {"d": "2027-02-15"}, "#e-data", "Escolha uma data entre amanhã"),
    ]:
        pg = abrir(); preencher(pg, **kw); confirmar(pg)
        check(f"J2.N recusa {nome}: erro no campo e sem confirmação", msg in txt(pg, alvo) and not confirmado(pg))
        if nome == "sem nome": foto(pg, "j2-a2-erro.png")

    # Horário ocupado forçado pelo DOM (falha fechada: não basta o input estar desabilitado)
    pg = abrir(); preencher(pg, hora=False)
    ocupado = pg.locator("input[name=hora]:disabled").first.get_attribute("value")
    pg.evaluate("h=>{const e=document.querySelector(`input[name=hora][value='${h}']`);e.disabled=false;e.checked=true}", ocupado)
    confirmar(pg)
    check("J2.N recusa horário ocupado forçado", not confirmado(pg) and "Escolha um horário" in txt(pg, "#e-hora"))
    # Sábado após 13h forçado
    pg = abrir(); preencher(pg, d=SABADO, hora=False)
    pg.evaluate("""()=>{const b=document.getElementById('slots');b.insertAdjacentHTML('beforeend',
        '<label class="opt"><input type="radio" name="hora" value="15:00"><span>15:00</span></label>');
        b.querySelector("input[value='15:00']").checked=true}""")
    confirmar(pg)
    check("J2.N recusa sábado às 15h forçado", not confirmado(pg) and "Escolha um horário" in txt(pg, "#e-hora"))
    # Data malformada forçada
    pg = abrir(); preencher(pg, hora=False)
    pg.evaluate("()=>{const d=document.getElementById('data');Object.defineProperty(d,'value',{get:()=>'2026-12-18x'})}")
    confirmar(pg)
    check("J2.N recusa data malformada", not confirmado(pg) and txt(pg, "#e-data") != "")

    # D4: página aberta às 23h30 de 16/12 (SP); relógio anda 1h e passa para 17/12
    pg = abrir(VESPERA_UTC)
    check("D4 antes da virada: amanhã é 17/12 (dia local, não UTC)", pg.get_attribute("#data", "min") == "2026-12-17")
    pg.clock.fast_forward("01:00:00")
    preencher(pg, d="2026-12-17"); confirmar(pg)
    check("D4 depois da virada: 17/12 virou hoje e é recusado",
          not confirmado(pg) and "Escolha uma data entre amanhã" in txt(pg, "#e-data")
          and pg.get_attribute("#data", "min") == "2026-12-18" and pg.get_attribute("#data", "max") == "2027-02-15")
    foto(pg, "j2-d4-virada-recusa.png")
    data(pg, SEXTA); escolher(pg, "input[name=hora]:not(:disabled)"); confirmar(pg)
    check("D4 depois da virada: 18/12 é aceito e o limite final avança para 15/02", confirmado(pg))
    pg = abrir(VESPERA_UTC); pg.clock.fast_forward("01:00:00"); preencher(pg, d="2027-02-15"); confirmar(pg)
    check("D4 depois da virada: 15/02 (novo 60º dia) é aceito", confirmado(pg))

    # Fonte indisponível: catálogo quebrado => agendamento desabilitado, sem preço nem confirmação fictícia
    pg = abrir(catalogo="const SERVICOS=null;")
    pg.click("header .btn-primary")
    alerta = pg.locator("#opt-servico .falha[role=alert]")
    check("J2.N fonte indisponível: erro explícito, campos e confirmar desabilitados",
          alerta.is_visible() and "indisponível" in alerta.inner_text() and pg.locator("button[type=submit]").is_disabled()
          and pg.locator("#pet").is_disabled() and pg.locator("#data").is_disabled() and pg.locator("#opt-servico input").count() == 0)
    pg.evaluate("document.getElementById('form').requestSubmit()")
    check("J2.N fonte indisponível: envio forçado não gera confirmação nem total", not confirmado(pg) and "R$" not in txt(pg, "#r-total"))
    pg.locator("#agendar").scroll_into_view_if_needed(); foto(pg, "j2-n-fonte-indisponivel.png")
    pg = abrir(catalogo=LINHA_SERVICOS); preencher(pg); confirmar(pg)
    check("J2.N controle: catálogo original pela mesma rota confirma", confirmado(pg))

    nav.close()

check("Nenhuma requisição além de GET à própria página (nada enviado)", reqs and all(u.startswith(base) and m == "GET" for m, u in reqs))
check("Nenhum erro de JavaScript", not erros)
check("index.html sem mudança não commitada (SHA identifica o testado)", not sujo)
srv.shutdown()
ok = all(res.values())
(SAIDA / "resultado-j2.json").write_text(json.dumps({
    "jornada": "J2", "sha": sha, "ambiente": "local 127.0.0.1, Chromium Playwright (premissa A1)",
    "executado_em_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "relogio_simulado_utc": [QUARTA_UTC, VESPERA_UTC], "fuso_navegador": "America/Sao_Paulo",
    "index_html_sha256": hashlib.sha256(PAGINA.read_bytes()).hexdigest(),
    "aprovadas": sum(res.values()), "total": len(res), "verificacoes": res}, ensure_ascii=False, indent=2) + "\n", "utf-8")
print(f"{sum(res.values())} de {len(res)} verificações aprovadas no SHA {sha}")
sys.exit(0 if ok else 1)
