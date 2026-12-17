"""Experimento da PoC (petshop-teste-6-2): mede M1 a M5 de docs/hipotese-poc.md num comando único.

Uso (na raiz do repositório):  python3 experimento/rodar.py [pasta-saida]   (padrão: experimento/saida)
Requer: playwright (python) com chromium. Sai com 0 só se M1 a M5 atingirem o limiar.
Dados: 100% sintéticos (página fictícia, relógio simulado). O resultado diz isso em "dados".
Relógio: instantes em UTC; fuso do navegador America/Sao_Paulo (UTC-3). Durações em ms.
"""
import functools, hashlib, http.server, json, pathlib, subprocess, sys, threading, time
from datetime import datetime, timezone
from playwright.sync_api import sync_playwright

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PAGINA = RAIZ / "prototipo"
SAIDA = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else RAIZ / "experimento" / "saida")
SAIDA.mkdir(parents=True, exist_ok=True)
AGORA_UTC = "2026-12-16T15:00:00Z"  # quarta, 12h em São Paulo (fixo: torna o resultado reproduzível)
SEXTA, SABADO, DOMINGO, HOJE, ALEM_60 = "2026-12-18", "2026-12-19", "2026-12-20", "2026-12-16", "2027-02-15"
LARGURAS, REPETICOES = (360, 768, 1440), 3
LIMIAR = {"M1": 99, "M2": 0, "M3": 2, "M4": 0, "M5": 0}


def git(*a):
    try:
        return subprocess.run(["git", *a], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


class Mudo(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Mudo, directory=str(PAGINA)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{srv.server_port}/"
externas, erros_js = [], []

# Contraste WCAG: cor do texto contra o primeiro fundo opaco dos ancestrais.
JS_CONTRASTE = r"""() => {
  const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', {willReadFrequently: true});
  const rgb = s => { if (!s || s === 'transparent') return [0,0,0,0];  // normaliza oklch/hex/rgb para sRGB via canvas
    cx.clearRect(0,0,1,1); cx.fillStyle = '#000'; cx.fillStyle = s; cx.fillRect(0,0,1,1);
    const d = cx.getImageData(0,0,1,1).data; return [d[0], d[1], d[2], d[3]/255]; };
  const lum = ([r,g,b]) => { const f = c => { c/=255; return c<=0.03928 ? c/12.92 : Math.pow((c+0.055)/1.055, 2.4); };
                            return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b); };
  const mix = (fg, bg) => { const a = fg[3]; return [...[0,1,2].map(i => fg[i]*a + bg[i]*(1-a)), 1]; };
  const fundo = el => { const pilha = []; for (let e = el; e; e = e.parentElement) {
      const c = rgb(getComputedStyle(e).backgroundColor); if (c[3] > 0) pilha.push(c);
      if (c[3] >= 1) break; }
    let bg = [255,255,255,1]; for (const c of pilha.reverse()) bg = mix(c, bg); return bg; };
  const falhas = []; let medidos = 0;
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const vistos = new Set();
  for (let n; (n = w.nextNode());) {
    const el = n.parentElement; if (!n.textContent.trim() || !el || vistos.has(el)) continue; vistos.add(el);
    const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    if (!r.width || !r.height || cs.visibility === 'hidden' || el.closest('[hidden],[aria-hidden=true]') || el.checkVisibility && !el.checkVisibility({opacityProperty:true})) continue;
    const bg = fundo(el), fg = mix(rgb(cs.color), bg);
    const L1 = lum(fg), L2 = lum(bg), razao = (Math.max(L1,L2)+0.05)/(Math.min(L1,L2)+0.05);
    const px = parseFloat(cs.fontSize), peso = parseInt(cs.fontWeight) || 400;
    const grande = px >= 24 || (px >= 18.66 && peso >= 700), minimo = grande ? 3 : 4.5; medidos++;
    if (razao < minimo) falhas.push({texto: n.textContent.trim().slice(0,40), razao: +razao.toFixed(2), minimo});
  }
  return {medidos, falhas};
}"""

with sync_playwright() as p:
    nav = p.chromium.launch()

    def abrir(largura, agora=AGORA_UTC):
        ctx = nav.new_context(viewport={"width": largura, "height": 900}, timezone_id="America/Sao_Paulo",
                              locale="pt-BR", reduced_motion="reduce")
        pg = ctx.new_page()
        pg.on("request", lambda r: None if r.url.startswith(BASE) and r.method == "GET" else externas.append(f"{r.method} {r.url}"))
        pg.on("pageerror", lambda e: erros_js.append(str(e)))
        pg.clock.install(time=agora)
        pg.goto(BASE + "index.html")
        return pg

    def escolher(pg, sel): pg.locator("label.opt").filter(has=pg.locator(sel)).first.click()
    def data(pg, d): pg.fill("#data", d); pg.dispatch_event("#data", "change")
    def confirmar(pg): pg.click("button[type=submit]")
    def ok(pg): return pg.locator("#ok").is_visible()
    def erro(pg, alvo, msg): return msg in pg.locator(alvo).inner_text() and not ok(pg)

    def preencher(pg, servico="banho-tosa", porte="M", pet="Paçoca", d=SEXTA, hora=True):
        if servico: escolher(pg, f"input[name=servico][value={servico}]")
        if porte: escolher(pg, f"input[name=porte][value={porte}]")
        if pet is not None: pg.fill("#pet", pet)
        if d: data(pg, d)
        if d and hora: escolher(pg, "input[name=hora]:not(:disabled)")

    def no_viewport(pg, sel):
        return pg.evaluate(f"(()=>{{const r=document.querySelector('{sel}').getBoundingClientRect();return r.top<innerHeight&&r.bottom>0}})()")

    # ---- 11 cenários (docs/jornadas.md) ----
    def j1_a1(pg, larg):
        if larg > 720: pg.click("nav.links a[href='#contato']")
        else: pg.locator("#contato").scroll_into_view_if_needed()  # menu oculto em até 720 px (hipotese-poc.md §4)
        t = pg.locator("#contato").inner_text()
        return (pg.locator("#lista-servicos .card").count() == 4 and pg.locator("#lista-servicos .prices li").count() == 12
                and all(x in t for x in ["Rua das Patinhas, 123", "(11) 0000-0000", "(11) 90000-0000", "Seg a sex, 8h às 18h"])
                and no_viewport(pg, "#contato"))

    def j2_a1(pg, larg):
        pg.click("header .btn-primary"); preencher(pg); h = pg.locator("input[name=hora]:checked").get_attribute("value")
        confirmar(pg); t = pg.locator("#ok").inner_text().replace("\xa0", " ")
        return ok(pg) and all(x in t for x in ["simulado", "Banho e tosa para Paçoca", "porte médio", h, "R$ 115,00", "nenhum dado foi enviado"])

    def j2_a2(pg, larg):
        confirmar(pg)
        return all(pg.locator(s).inner_text() for s in ("#e-servico", "#e-porte", "#e-pet", "#e-data")) and not ok(pg)

    def c1(pg, larg):
        preencher(pg, d=DOMINGO, hora=False); confirmar(pg)
        return erro(pg, "#e-data", "Fechado aos domingos.") and pg.locator("input[name=hora]").count() == 0

    def c2(pg, larg):
        r = []
        for d in (HOJE, ALEM_60):
            pg.reload(); preencher(pg, d=d, hora=False); confirmar(pg)
            r.append(erro(pg, "#e-data", "Escolha uma data entre amanhã e os próximos 60 dias."))
        return all(r)

    def c3(pg, larg):
        r = []
        for nome in (" P ", "    ", ""):
            pg.reload(); preencher(pg, pet=nome); confirmar(pg)
            r.append(erro(pg, "#e-pet", "Informe o nome do pet (mínimo 2 letras)."))
        return all(r)

    def c4(pg, larg):
        preencher(pg, hora=False); confirmar(pg); return erro(pg, "#e-hora", "Escolha um horário disponível.")

    def c5(pg, larg):
        data(pg, SEXTA); return pg.locator("input[name=hora]:disabled").count() > 0 and "ocupado" in pg.locator("#slots").inner_text()

    def c6(pg, larg):
        data(pg, SABADO); h = [e.get_attribute("value") for e in pg.locator("input[name=hora]").all()]
        return bool(h) and max(h) < "13:00"

    def c7(pg, larg):
        preencher(pg); confirmar(pg); antes = ok(pg); escolher(pg, "input[name=porte][value=G]")
        return antes and not ok(pg) and "150,00" in pg.locator("#r-total").inner_text()

    def c8(pg, larg):
        preencher(pg); confirmar(pg); antes = ok(pg); pg.reload()
        return (antes and pg.input_value("#pet") == "" and not ok(pg) and not pg.context.cookies()
                and pg.evaluate("localStorage.length + sessionStorage.length") == 0)

    CENARIOS = {"J1.A1": j1_a1, "J2.A1": j2_a1, "J2.A2": j2_a2, "J2.C1": c1, "J2.C2": c2, "J2.C3": c3,
                "J2.C4": c4, "J2.C5": c5, "J2.C6": c6, "J2.C7": c7, "J2.C8": c8}

    execucoes = []
    for rep in range(1, REPETICOES + 1):
        for larg in LARGURAS:
            for nome, fn in CENARIOS.items():
                t0 = time.monotonic(); pg = abrir(larg)
                try:
                    passou, detalhe = bool(fn(pg, larg)), None
                except Exception as e:  # erro conta como falha (falha fechada)
                    passou, detalhe = False, type(e).__name__
                passou = passou and pg.evaluate("document.documentElement.scrollWidth <= innerWidth")
                pg.context.close()
                execucoes.append({"cenario": nome, "largura_px": larg, "repeticao": rep, "aprovado": passou,
                                  "duracao_ms": round((time.monotonic() - t0) * 1000), "erro": detalhe})
                print(("PASS " if passou else "FAIL ") + f"M1 {nome} {larg}px rep{rep}")

    # ---- M3: J1 e J2 só com teclado em 1440 px ----
    def tab_ate(pg, cond, limite=80):
        for _ in range(limite):
            pg.keyboard.press("Tab")
            if pg.evaluate(cond): return True
        return False

    teclado = {}
    pg = abrir(1440)
    teclado["J1"] = (tab_ate(pg, "document.activeElement.matches(\"nav.links a[href='#contato']\")")
                     and (pg.keyboard.press("Enter") or True) and no_viewport(pg, "#contato")
                     and "(11) 0000-0000" in pg.locator("#contato").inner_text())
    pg.context.close()
    pg = abrir(1440)
    passos = (tab_ate(pg, "document.activeElement.matches('input[name=servico]')")
              and (pg.keyboard.press("Space") or True) and tab_ate(pg, "document.activeElement.matches('input[name=porte]')")
              and (pg.keyboard.press("Space") or True) and tab_ate(pg, "document.activeElement.id==='pet'")
              and (pg.keyboard.type("Paçoca") or True) and tab_ate(pg, "document.activeElement.id==='data'"))
    if passos:
        data(pg, SEXTA)  # campo de data nativo: valor digitado via API, foco mantido no teclado
        passos = (tab_ate(pg, "document.activeElement.matches('input[name=hora]:not(:disabled)')")
                  and (pg.keyboard.press("Space") or True)
                  and tab_ate(pg, "document.activeElement.matches('button[type=submit]')")
                  and (pg.keyboard.press("Enter") or True) and ok(pg))
    teclado["J2"] = bool(passos)
    pg.context.close()
    for k, v in teclado.items(): print(("PASS " if v else "FAIL ") + f"M3 {k} só teclado 1440px")

    # ---- M4 contraste e M5 rótulo, nas 3 larguras e nas telas da jornada ----
    # Controle negativo do medidor de contraste: texto #aaa sobre branco (2,32:1) tem de ser reprovado.
    pg = abrir(1440)
    pg.evaluate("()=>{const d=document.createElement('p');d.id='ctl';d.textContent='controle';d.style.cssText='color:#aaa;background:#fff;font-size:16px';document.body.prepend(d)}")
    controle_m4 = any(f["texto"] == "controle" for f in pg.evaluate(JS_CONTRASTE)["falhas"])
    pg.context.close()
    print(("PASS " if controle_m4 else "FAIL ") + "controle negativo do medidor de contraste")
    contraste, rotulo = [], []
    TELAS = {"inicio": None, "servicos": "#servicos", "agendar": "#agendar", "confirmacao": "#agendar", "contato": "#contato"}
    for larg in LARGURAS:
        for tela, sec in TELAS.items():
            pg = abrir(larg)
            if tela == "confirmacao": preencher(pg); confirmar(pg); pg.locator("#ok").scroll_into_view_if_needed()
            elif sec: pg.locator(sec).scroll_into_view_if_needed()
            c = pg.evaluate(JS_CONTRASTE)
            contraste.append({"tela": tela, "largura_px": larg, "textos_medidos": c["medidos"], "falhas": c["falhas"]})
            # rótulo de demonstração: faixa global visível no topo + rótulo próprio na seção com dado fictício
            faixa = pg.locator(".demo").is_visible() and "fictício" in pg.locator(".demo").inner_text()
            local = True
            if tela == "confirmacao": local = "Demonstração" in pg.locator("#ok").inner_text()
            elif sec in ("#servicos", "#contato"): local = pg.locator(f"{sec} .tag").is_visible()
            elif sec == "#agendar": local = "fictícios" in pg.locator("#agendar").inner_text().lower() or "fictício" in pg.locator("#agendar").inner_text()
            rotulo.append({"tela": tela, "largura_px": larg, "faixa_global": faixa, "rotulo_na_secao": local})
            pg.context.close()
    nav.close()

m1 = sum(e["aprovado"] for e in execucoes)
m4 = sum(len(c["falhas"]) for c in contraste)
m5 = sum(not (r["faixa_global"] and r["rotulo_na_secao"]) for r in rotulo)
metricas = {
    "M1": {"valor": m1, "de": len(execucoes), "limiar": "== 99 de 99", "atingida": m1 == LIMIAR["M1"] == len(execucoes)},
    "M2": {"valor": len(externas), "limiar": "== 0", "atingida": len(externas) == 0, "requisicoes": externas},
    "M3": {"valor": sum(teclado.values()), "de": 2, "limiar": "== 2 de 2", "atingida": sum(teclado.values()) == 2, "jornadas": teclado},
    "M4": {"valor": m4, "limiar": "== 0", "controle_negativo_reprovado": controle_m4, "atingida": controle_m4 and m4 == 0 and all(c["textos_medidos"] > 0 for c in contraste)},
    "M5": {"valor": m5, "limiar": "== 0", "atingida": m5 == 0},
}
sujo = git("status", "--porcelain", "--", "prototipo", "experimento/rodar.py")
resultado = {
    "schema": "petshop.experimento.v1",
    "dados": "SINTETICOS: petshop fictício, preços, endereço, telefones, nome de pet e ocupação de horários são exemplos; "
             "relógio simulado em " + AGORA_UTC + ". Nenhum dado real.",
    "dados_sinteticos": True,
    "tarefa": "petshop-teste-6-2",
    "git_sha": git("rev-parse", "HEAD"),
    "arvore_limpa": sujo == "",
    "index_html_sha256": hashlib.sha256((PAGINA / "index.html").read_bytes()).hexdigest(),
    "executado_em_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "relogio_simulado_utc": AGORA_UTC, "fuso_navegador": "America/Sao_Paulo",
    "metricas": metricas,
    # Falha fechada: sem SHA ou com protótipo/script alterado fora do commit, o resultado não vale para SHA nenhum.
    "todas_atingidas": all(m["atingida"] for m in metricas.values()) and bool(git("rev-parse", "HEAD")) and sujo == "",
    "erros_js": erros_js,
    "execucoes_m1": execucoes, "contraste_m4": contraste, "rotulo_m5": rotulo,
}
(SAIDA / "resultado.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=1))
for k, m in metricas.items(): print(f"{k}: {m['valor']} ({m['limiar']}) -> {'ATINGIDA' if m['atingida'] else 'NAO ATINGIDA'}")
print("DADOS SINTETICOS | sha", resultado["git_sha"], "| arvore limpa", resultado["arvore_limpa"])
sys.exit(0 if resultado["todas_atingidas"] and not erros_js else 1)
