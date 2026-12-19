"""Cobertura passo a passo de J1 e J2 no protótipo, com casos negativos e de calendário.

Uso: python3 e2e_jornadas.py <pasta-de-evidencias> [pasta-com-index.html]
Serve o index.html (por padrão, o que está ao lado deste arquivo) em 127.0.0.1 e sai com código 1 se algo falhar.
Relógio simulado; instantes em UTC, fuso do navegador America/Sao_Paulo (UTC-3).
"""
import functools, hashlib, http.server, json, pathlib, re, sys, threading
from playwright.sync_api import sync_playwright

AQUI = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else __file__).resolve()
AQUI = AQUI if AQUI.is_dir() else AQUI.parent
SAIDA = pathlib.Path(sys.argv[1]); SAIDA.mkdir(parents=True, exist_ok=True)
QUARTA = "2026-12-16T15:00:00Z"  # 12h em São Paulo
SEXTA, SABADO, DOMINGO = "2026-12-18", "2026-12-19", "2026-12-20"
res = {}


def check(nome, cond):
    res[nome] = bool(cond)
    print(("PASS " if cond else "FAIL ") + nome)


class Mudo(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Mudo, directory=str(AQUI)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_port}/"
reqs, erros = [], []

with sync_playwright() as p:
    nav = p.chromium.launch()

    def abrir(agora=QUARTA, largura=1280):
        ctx = nav.new_context(viewport={"width": largura, "height": 900},
                              timezone_id="America/Sao_Paulo", locale="pt-BR", reduced_motion="reduce")
        pg = ctx.new_page()
        pg.on("request", lambda r: reqs.append((r.method, r.url)))
        pg.on("pageerror", lambda e: erros.append(str(e)))
        pg.clock.install(time=agora)
        pg.goto(base + "index.html")
        return pg

    def escolher(pg, seletor):  # clique real no rótulo visível, como a pessoa faz
        pg.locator("label.opt").filter(has=pg.locator(seletor)).first.click()

    def data(pg, d):
        pg.fill("#data", d); pg.dispatch_event("#data", "change")

    def preencher(pg, servico="banho-tosa", porte="M", pet="Paçoca", d=SEXTA, hora=True):
        if servico: escolher(pg, f"input[name=servico][value={servico}]")
        if porte: escolher(pg, f"input[name=porte][value={porte}]")
        if pet: pg.fill("#pet", pet)
        if d: data(pg, d)
        if d and hora: escolher(pg, "input[name=hora]:not(:disabled)")

    def confirmar(pg): pg.click("button[type=submit]")
    def confirmado(pg): return pg.locator("#ok").is_visible()
    def foto(pg, n): pg.screenshot(path=str(SAIDA / n))

    # J1
    pg = abrir()
    check("J1.1 petshop, rótulo de demonstração e vitrine",
          pg.locator("h1").is_visible() and pg.locator(".demo").is_visible() and pg.locator("#lista-servicos .card").count() == 4)
    foto(pg, "j1-1-inicio.png")
    pg.click("nav.links a[href='#servicos']")
    cards = pg.locator("#lista-servicos .card").all()
    check("J1.2 cada serviço com descrição, 3 preços e rótulo fictício",
          all(c.locator("p").inner_text() and c.locator(".prices li").count() == 3
              and len(re.findall(r"R\$\s\d+,\d{2}", c.locator(".prices").inner_text())) == 3 for c in cards)
          and pg.locator("#servicos .tag").is_visible())
    foto(pg, "j1-2-servicos.png")
    pg.click("nav.links a[href='#contato']")
    txt = pg.locator("#contato").inner_text()
    check("J1.3 endereço, telefone, WhatsApp, horário e rótulo fictício",
          all(t in txt for t in ["Rua das Patinhas, 123", "(11) 0000-0000", "WhatsApp", "(11) 90000-0000", "Seg a sex, 8h às 18h"])
          and pg.locator("#contato .tag").is_visible())
    foto(pg, "j1-3-contato.png")

    # J2, caminho feliz
    pg = abrir()
    pg.click("header .btn-primary")
    check("J2.1 Agendar leva ao formulário", pg.url.endswith("#agendar") and pg.locator("#form").is_visible())
    foto(pg, "j2-1-agendar.png")
    preencher(pg)
    hora = pg.locator("input[name=hora]:checked").get_attribute("value")
    check("J2.2 limites de data: de amanhã a 60 dias",
          pg.get_attribute("#data", "min") == "2026-12-17" and pg.get_attribute("#data", "max") == "2027-02-14")
    check("J2.2 resumo com serviço, porte, pet e total",
          [pg.locator(s).inner_text().replace("\xa0", " ") for s in ("#r-servico", "#r-porte", "#r-pet", "#r-total")]
          == ["Banho e tosa", "Médio", "Paçoca", "R$ 115,00"])
    pg.locator("#fs-quando").scroll_into_view_if_needed(); foto(pg, "j2-2-preenchido.png")
    confirmar(pg); t = pg.locator("#ok").inner_text().replace("\xa0", " ")
    check("J2.3 confirmação simulada com resumo correto",
          confirmado(pg) and all(x in t for x in ["simulado", "Banho e tosa para Paçoca", "porte médio", hora, "R$ 115,00", "nenhum dado foi enviado"]))
    foto(pg, "j2-3-confirmacao.png")
    confirmar(pg)
    check("J2.3 confirmar de novo não duplica", pg.locator("#ok").count() == 1 and pg.locator("#ok").inner_text().replace("\xa0", " ") == t)
    escolher(pg, "input[name=porte][value=G]")
    check("J2.C7 trocar porte remove a confirmação e recalcula", not confirmado(pg) and "150,00" in pg.locator("#r-total").inner_text())
    pg.reload()
    check("J2.C8 recarregar limpa tudo, sem cookie nem armazenamento",
          pg.input_value("#pet") == "" and not confirmado(pg) and not pg.context.cookies()
          and pg.evaluate("localStorage.length + sessionStorage.length") == 0)

    # J2, negativos: um campo ausente ou inválido por vez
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
        check(f"J2.A2 recusa: {nome}", msg in pg.locator(alvo).inner_text() and not confirmado(pg))
        if nome == "sem nome": foto(pg, "j2-a2-erro.png")

    # Horários
    pg = abrir(); data(pg, SABADO)
    horas = [e.get_attribute("value") for e in pg.locator("input[name=hora]").all()]
    check("J2.C6 sábado só tem horários antes das 13h", horas and max(horas) < "13:00")
    data(pg, SEXTA)
    ocup = pg.locator("input[name=hora]:disabled")
    check("J2.C5 horário ocupado fica desabilitado", ocup.count() > 0 and "ocupado" in pg.locator("#slots").inner_text())

    # Fuso: 23h30 de 16/12 em São Paulo já é 17/12 em UTC
    pg = abrir("2026-12-17T02:30:00Z")
    check("Fuso: 'amanhã' segue o dia local, não o UTC", pg.get_attribute("#data", "min") == "2026-12-17")

    # Teclado
    pg = abrir(); pg.focus("input[name=servico][value=banho]")
    pg.keyboard.press("Space"); pg.keyboard.press("Tab"); pg.keyboard.press("Space")
    pg.keyboard.press("Tab"); pg.keyboard.type("Paçoca"); data(pg, SEXTA)
    pg.locator("input[name=hora]:not(:disabled)").first.focus(); pg.keyboard.press("Space")
    pg.focus("button[type=submit]"); pg.keyboard.press("Enter")
    check("RNF-2 opções e confirmação acionadas por teclado", confirmado(pg))

    for larg in (360, 390, 1440):
        pg = abrir(largura=larg)
        check(f"RNF-2 sem rolagem horizontal em {larg} px", pg.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        if larg == 360: foto(pg, "celular-360.png")

    check("RNF-3 só GET para o próprio servidor", reqs and all(m == "GET" and u.startswith(base) for m, u in reqs))
    check("Sem erros de JavaScript", not erros)

    # D4 (corrigido na 7.2): observação mantida; esperado False. A aprovação de D4 está em e2e_j2.py
    pg = abrir("2026-12-17T02:30:00Z"); pg.clock.fast_forward("01:00:00")
    preencher(pg, d="2026-12-17"); confirmar(pg)
    obs = {"pagina_aberta_na_virada_do_dia_aceita_data_de_hoje": confirmado(pg)}
    nav.close()

sha = hashlib.sha256((AQUI / "index.html").read_bytes()).hexdigest()
json.dump({"index_html_sha256": sha, "aprovados": sum(res.values()), "total": len(res), "resultados": res, "observacoes": obs},
          open(SAIDA / "resultado.json", "w"), ensure_ascii=False, indent=1)
print("OBS", obs); print("TOTAL", sum(res.values()), "/", len(res))
sys.exit(0 if all(res.values()) else 1)
