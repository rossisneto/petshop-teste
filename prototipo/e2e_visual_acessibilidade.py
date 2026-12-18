"""Avaliação visual e de acessibilidade (WCAG 2.1 AA) de J1 e J2 no SHA atual.

Uso: python3 prototipo/e2e_visual_acessibilidade.py <pasta-de-evidencias>
Serve o index.html ao lado deste arquivo em 127.0.0.1 (premissa A1 do plano),
captura telas desktop (1280x900) e mobile (360x800) das jornadas essenciais,
verifica layout sem quebra/sobreposição, contraste WCAG AA, semântica/ARIA e
navegação completa por teclado. Grava resultado-visual-acessibilidade.json com o SHA.
"""
import datetime as dt
import functools
import hashlib
import http.server
import json
import pathlib
import re
import subprocess
import sys
import threading
from playwright.sync_api import sync_playwright

AQUI = pathlib.Path(__file__).resolve().parent
PAGINA = AQUI / "index.html"
SAIDA = pathlib.Path(sys.argv[1])
SAIDA.mkdir(parents=True, exist_ok=True)
AGORA_UTC = "2026-12-16T15:00:00Z"
SEXTA = "2026-12-18"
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

JS_CONTRASTE_E_ARIA = r"""() => {
  function parseColor(str) {
    const c = document.createElement('canvas');
    c.width = c.height = 1;
    const ctx = c.getContext('2d');
    ctx.fillStyle = str;
    ctx.fillRect(0, 0, 1, 1);
    const d = ctx.getImageData(0, 0, 1, 1).data;
    return [d[0], d[1], d[2], d[3] / 255];
  }
  function relLum([r, g, b]) {
    const f = v => {
      v /= 255;
      return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
    };
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
  }
  function contrast(fg, bg) {
    const l1 = relLum(fg), l2 = relLum(bg);
    return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
  }
  function effectiveBg(el) {
    let cur = el;
    const layers = [];
    while (cur && cur.nodeType === 1) {
      const bg = getComputedStyle(cur).backgroundColor;
      if (bg && bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent') {
        const rgba = parseColor(bg);
        layers.push(rgba);
        if (rgba[3] >= 0.999) break;
      }
      cur = cur.parentElement;
    }
    let res = [255, 255, 255];
    for (let i = layers.length - 1; i >= 0; i--) {
      const [r, g, b, a] = layers[i];
      res = [
        Math.round(r * a + res[0] * (1 - a)),
        Math.round(g * a + res[1] * (1 - a)),
        Math.round(b * a + res[2] * (1 - a))
      ];
    }
    return res;
  }

  const falhasContraste = [];
  let minRatio = 99;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let node;
  while ((node = walker.nextNode())) {
    if (!node.textContent.trim()) continue;
    const el = node.parentElement;
    if (!el) continue;
    const st = getComputedStyle(el);
    if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity) === 0) continue;
    const rect = el.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) continue;
    if (el.closest('input:disabled, .opt:has(input:disabled)')) continue;

    const fg = parseColor(st.color);
    const bg = effectiveBg(el);
    const ratio = Math.round(contrast(fg, bg) * 100) / 100;
    const fontSize = parseFloat(st.fontSize);
    const fontWeight = parseInt(st.fontWeight, 10) || 400;
    const isLarge = fontSize >= 24 || (fontSize >= 18.66 && fontWeight >= 700);
    const minReq = isLarge ? 3.0 : 4.5;
    if (ratio < minRatio) minRatio = ratio;
    if (ratio < minReq) {
      falhasContraste.push({
        tag: el.tagName.toLowerCase(),
        cls: el.className,
        text: node.textContent.trim().slice(0, 40),
        ratio,
        minReq
      });
    }
  }

  const ariaPendentes = [];
  document.querySelectorAll('[aria-describedby],[aria-labelledby]').forEach(el => {
    for (const attr of ['aria-describedby', 'aria-labelledby']) {
      const v = el.getAttribute(attr);
      if (!v) continue;
      v.split(/\s+/).forEach(id => {
        if (id && !document.getElementById(id)) ariaPendentes.push(`${attr}=${id}`);
      });
    }
  });

  const alvosPequenos = [];
  document.querySelectorAll('a, button, input:not([type=radio]), label.opt span').forEach(el => {
    const st = getComputedStyle(el);
    if (st.display === 'none' || st.visibility === 'hidden') return;
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) return;
    if (r.height < 44 || r.width < 44) {
      alvosPequenos.push({tag: el.tagName.toLowerCase(), cls: el.className, w: Math.round(r.width), h: Math.round(r.height)});
    }
  });

  const hs = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].map(h => parseInt(h.tagName[1], 10));
  let saltosHeading = false;
  for (let i = 1; i < hs.length; i++) {
    if (hs[i] > hs[i - 1] + 1) saltosHeading = true;
  }

  return {
    falhasContraste,
    minRatio,
    ariaPendentes,
    alvosPequenos,
    saltosHeading,
    temH1: hs.includes(1),
    landmarks: {
      header: !!document.querySelector('header'),
      nav: !!document.querySelector('nav[aria-label]'),
      main: !!document.querySelector('main'),
      footer: !!document.querySelector('footer'),
    }
  };
}"""

JS_LAYOUT = r"""() => {
  const semRolagem = document.documentElement.scrollWidth <= window.innerWidth;
  function sobrepoe(sel) {
    const els = [...document.querySelectorAll(sel)].filter(e => {
      const r = e.getBoundingClientRect();
      return r.width > 0 && r.height > 0;
    });
    for (let i = 0; i < els.length; i++) {
      const a = els[i].getBoundingClientRect();
      for (let j = i + 1; j < els.length; j++) {
        const b = els[j].getBoundingClientRect();
        const interX = Math.min(a.right, b.right) - Math.max(a.left, b.left);
        const interY = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (interX > 1 && interY > 1) return true;
      }
    }
    return false;
  }
  const cortados = [];
  document.querySelectorAll('.card, .btn, legend, h1, h2, h3, .summary').forEach(el => {
    const st = getComputedStyle(el);
    if (st.display === 'none') return;
    if (el.scrollWidth > el.clientWidth + 2) {
      cortados.push(el.tagName + '.' + el.className);
    }
  });
  return {
    semRolagem,
    sobrepoeServicos: sobrepoe('#lista-servicos .card'),
    sobrepoeContato: sobrepoe('#contato .card'),
    sobrepoeOpcoes: sobrepoe('#opt-servico label.opt span') || sobrepoe('#opt-porte label.opt span'),
    cortados
  };
}"""


class Mudo(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Mudo, directory=str(AQUI)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_port}/"
reqs, erros = [], []
min_contraste_global = 99.0

with sync_playwright() as p:
    nav = p.chromium.launch()

    def abrir(largura=1280, altura=900, html=None):
        ctx = nav.new_context(viewport={"width": largura, "height": altura},
                              timezone_id="America/Sao_Paulo", locale="pt-BR", reduced_motion="reduce")
        pg = ctx.new_page()
        pg.on("request", lambda r: reqs.append((r.method, r.url)))
        pg.on("pageerror", lambda e: erros.append(str(e)))
        if html is not None:
            pg.route("**/index.html", lambda r: r.fulfill(status=200, content_type="text/html; charset=utf-8", body=html))
        pg.clock.install(time=AGORA_UTC)
        pg.goto(base + "index.html")
        return pg

    def foto(pg, nome):
        pg.screenshot(path=str(SAIDA / nome), full_page=False)

    # 1. Desktop (1280x900) e Mobile (360x800): capturas das jornadas J1 e J2 e checagem visual
    for perfil, larg, alt in [("desktop", 1280, 900), ("mobile", 360, 800)]:
        pg = abrir(larg, alt)
        lay = pg.evaluate(JS_CONTRASTE_E_ARIA)
        vis = pg.evaluate(JS_LAYOUT)
        min_contraste_global = min(min_contraste_global, lay["minRatio"])

        check(f"{perfil}: sem rolagem horizontal nem elementos cortados/sobrepostos",
              vis["semRolagem"] and not vis["sobrepoeServicos"] and not vis["sobrepoeContato"]
              and not vis["sobrepoeOpcoes"] and not vis["cortados"])
        check(f"{perfil}: contraste WCAG AA inicial (min {lay['minRatio']}:1)", not lay["falhasContraste"])
        check(f"{perfil}: sem ARIA pendente, landmarks e hierarquia de títulos",
              not lay["ariaPendentes"] and lay["temH1"] and not lay["saltosHeading"] and all(lay["landmarks"].values()))
        check(f"{perfil}: todos os alvos interativos >= 44px", not lay["alvosPequenos"])

        foto(pg, f"{perfil}-j1-inicio.png")
        pg.locator("#servicos").scroll_into_view_if_needed()
        foto(pg, f"{perfil}-j1-servicos.png")
        pg.locator("#agendar").scroll_into_view_if_needed()
        foto(pg, f"{perfil}-j2-agendar.png")

        # Preenche J2 e confirma
        pg.locator("label.opt").filter(has=pg.locator("input[name=servico][value=banho-tosa]")).first.click()
        pg.locator("label.opt").filter(has=pg.locator("input[name=porte][value=M]")).first.click()
        pg.fill("#pet", "Paçoca")
        pg.fill("#data", SEXTA)
        pg.dispatch_event("#data", "change")
        pg.locator("label.opt").filter(has=pg.locator("input[name=hora]:not(:disabled)")).first.click()
        pg.click("button[type=submit]")
        pg.locator("#ok").scroll_into_view_if_needed()
        foto(pg, f"{perfil}-j2-confirmacao.png")

        c_ok = pg.evaluate(JS_CONTRASTE_E_ARIA)
        min_contraste_global = min(min_contraste_global, c_ok["minRatio"])
        check(f"{perfil}: contraste WCAG AA após seleção e confirmação (min {c_ok['minRatio']}:1)",
              pg.locator("#ok").is_visible() and not c_ok["falhasContraste"])

        pg.locator("#contato").scroll_into_view_if_needed()
        foto(pg, f"{perfil}-j1-contato.png")

    # 2. Breakpoints adicionais (390px e 1440px) sem rolagem nem sobreposição
    for larg, alt in [(390, 844), (1440, 900)]:
        pg = abrir(larg, alt)
        vis = pg.evaluate(JS_LAYOUT)
        check(f"viewport {larg}x{alt}: layout íntegro sem rolagem horizontal",
              vis["semRolagem"] and not vis["sobrepoeServicos"] and not vis["sobrepoeContato"] and not vis["cortados"])

    # 3. Âncoras com header fixo (64px): cabeçalhos das seções não ficam encobertos
    pg = abrir(1280, 900)
    hdr_h = pg.locator("header.top").bounding_box()["height"]
    ancoras_ok = True
    for href, sec in [("#servicos", "#servicos .eyebrow"), ("#agendar", "#agendar .eyebrow"), ("#contato", "#contato .eyebrow")]:
        pg.click(f"nav.links a[href='{href}']")
        y = pg.locator(sec).bounding_box()["y"]
        if y < hdr_h:
            ancoras_ok = False
    check("desktop: âncoras de navegação não ficam encobertas pelo cabeçalho fixo", ancoras_ok)

    # 4. Estado de erro e estado de catálogo indisponível: contraste, aria-invalid, aria-describedby, focus
    pg = abrir(1280, 900)
    pg.click("button[type=submit]")
    c_err = pg.evaluate(JS_CONTRASTE_E_ARIA)
    min_contraste_global = min(min_contraste_global, c_err["minRatio"])
    check("formulário inválido: foco vai para o primeiro campo com erro",
          pg.evaluate("document.activeElement && document.activeElement.name === 'servico'"))
    check("formulário inválido: contraste das mensagens de erro (WCAG AA)", not c_err["falhasContraste"])
    check("formulário inválido: #pet e #data recebem aria-invalid e aria-describedby",
          pg.get_attribute("#pet", "aria-invalid") == "true"
          and pg.get_attribute("#pet", "aria-describedby") == "e-pet"
          and pg.get_attribute("#data", "aria-invalid") == "true"
          and pg.get_attribute("#data", "aria-describedby") == "e-data")
    pg.fill("#pet", "Paçoca")
    pg.fill("#data", SEXTA)
    pg.dispatch_event("#data", "change")
    pg.click("button[type=submit]")
    check("formulário corrigido: aria-invalid removido de #pet e #data",
          pg.get_attribute("#pet", "aria-invalid") is None and pg.get_attribute("#data", "aria-invalid") is None)

    pg_fail = abrir(1280, 900, html=ORIGINAL.replace(LINHA_SERVICOS, "const SERVICOS=null;", 1))
    c_fail = pg_fail.evaluate(JS_CONTRASTE_E_ARIA)
    check("catálogo indisponível: alerta acessível e contraste WCAG AA",
          pg_fail.locator("#lista-servicos .falha[role=alert]").is_visible() and not c_fail["falhasContraste"])

    # 5. Controle negativo de contraste (garante que o detector reprova contraste baixo)
    pg_neg = abrir(1280, 900, html=ORIGINAL.replace("var(--text-subtle)", "#bbbbbb"))
    c_neg = pg_neg.evaluate(JS_CONTRASTE_E_ARIA)
    check("controle negativo: detector de contraste reprova texto #bbbbbb", len(c_neg["falhasContraste"]) > 0)

    # 6. Navegação completa por teclado (Tab, ArrowRight, Space, Enter) e visibilidade de foco
    pg = abrir(1280, 900)
    elementos_focados = []
    foco_visivel = True
    for _ in range(18):
        pg.keyboard.press("Tab")
        info = pg.evaluate("""() => {
          const e = document.activeElement;
          if (!e || e === document.body) return null;
          const alvo = (e.matches('.opt input[type=radio]') && e.nextElementSibling) ? e.nextElementSibling : e;
          const st = getComputedStyle(alvo);
          const vis = st.outlineStyle !== 'none' && parseFloat(st.outlineWidth) >= 2;
          return {tag: e.tagName, id: e.id || '', name: e.name || '', href: e.getAttribute('href') || '', vis};
        }""")
        if info:
            elementos_focados.append(info)
            if not info["vis"]:
                foco_visivel = False
    check("teclado: Tab percorre cabeçalho, CTA e campos com indicador de foco visível",
          foco_visivel and any(x["href"] == "#servicos" for x in elementos_focados)
          and any(x["name"] == "servico" for x in elementos_focados)
          and any(x["id"] == "pet" for x in elementos_focados))

    # Preenche e envia J2 usando apenas teclado (ArrowRight + Space + Tab + Enter)
    pg = abrir(1280, 900)
    pg.focus("input[name=servico][value=banho]")
    pg.keyboard.press("ArrowRight")  # vai para tosa
    pg.keyboard.press("Tab")
    pg.keyboard.press("Space")       # porte P
    pg.keyboard.press("Tab")
    pg.keyboard.type("Paçoca")
    pg.fill("#data", SEXTA)
    pg.dispatch_event("#data", "change")
    pg.locator("input[name=hora]:not(:disabled)").first.focus()
    pg.keyboard.press("Space")
    pg.focus("button[type=submit]")
    pg.keyboard.press("Enter")
    check("teclado: fluxo completo J2 por teclado confirma e foca #ok",
          pg.locator("#ok").is_visible()
          and "Tosa para Paçoca" in pg.locator("#ok-txt").inner_text()
          and pg.evaluate("document.activeElement && document.activeElement.id === 'ok'"))

    nav.close()

check("Nenhuma requisição além da própria página", all(u.startswith(base) and m == "GET" for m, u in reqs))
check("Nenhum erro de JavaScript", not erros)
check("index.html sem mudança não commitada (SHA identifica o testado)", not sujo)
srv.shutdown()

ok = all(res.values())
(SAIDA / "resultado-visual-acessibilidade.json").write_text(json.dumps({
    "avaliacao": "visual e acessibilidade (WCAG 2.1 AA)",
    "sha": sha,
    "ambiente": "local 127.0.0.1, Chromium Playwright (premissa A1)",
    "executado_em_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "relogio_simulado_utc": AGORA_UTC,
    "fuso_navegador": "America/Sao_Paulo",
    "index_html_sha256": hashlib.sha256(PAGINA.read_bytes()).hexdigest(),
    "contraste_minimo_observado": round(min_contraste_global, 2),
    "aprovadas": sum(res.values()),
    "total": len(res),
    "verificacoes": res,
}, ensure_ascii=False, indent=2) + "\n", "utf-8")
print(f"{sum(res.values())} de {len(res)} verificações aprovadas no SHA {sha}")
sys.exit(0 if ok else 1)
