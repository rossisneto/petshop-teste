"""Suíte E2E das jornadas essenciais (J1 e J2), tarefa petshop-teste-10-3.

Uso: python3 e2e/suite.py <pasta-de-evidencias>
Roda prototipo/e2e_j1.py e prototipo/e2e_j2.py (Chromium/Playwright, 127.0.0.1, relógio simulado em UTC, fuso do
navegador America/Sao_Paulo), consolida em resultado-suite.json e sai com código 1 se algo falhar.

Falha fechada: a suíte só passa se, para CADA jornada essencial, o script saiu com 0, o resultado existe, é JSON
válido, é da jornada certa, foi gerado no mesmo SHA do HEAD, todas as verificações passaram e há ao menos uma
verificação positiva, uma negativa e as verificações de dependência externa indisponível (erro explícito). Resultado
ausente, malformado, de outro SHA ou sem uma dessas categorias reprova.
"""
import datetime as dt, json, pathlib, re, subprocess, sys, time

RAIZ = pathlib.Path(__file__).resolve().parent.parent

# Verificações obrigatórias de "dependência externa indisponível => estado de erro explícito" por jornada.
# Nome exato: se o script mudar o texto, a suíte reprova em vez de passar sem cobrir o critério.
JORNADAS = {
    "J1": {"script": "prototipo/e2e_j1.py", "resultado": "resultado-j1.json",
           "dependencia": ["J1.N recusa catálogo ausente (null): erro explícito, sem cards nem preços",
                           "J1.N controle: catálogo original pela mesma rota mostra 4 serviços"]},
    "J2": {"script": "prototipo/e2e_j2.py", "resultado": "resultado-j2.json",
           "dependencia": ["J2.N fonte indisponível: erro explícito, campos e confirmar desabilitados",
                           "J2.N fonte indisponível: envio forçado não gera confirmação nem total",
                           "J2.N controle: catálogo original pela mesma rota confirma"]},
}
SHA_RE = re.compile(r"^[0-9a-f]{40}$")


def classificar(jornada, nome):
    """positivo: passo da jornada (J1.1, J2.3...); negativo: recusa (J1.N/J2.N recusa ou virada D4 recusada)."""
    if re.match(rf"^{jornada}\.\d", nome):
        return "positivo"
    if nome.startswith(f"{jornada}.N ") and "controle" not in nome:
        return "negativo"
    return "outro"


def avaliar(jornada, req, codigo_saida, bruto, sha_head):
    """Devolve (ok, motivos, resumo). Pura, sem navegador: testada em e2e/test_suite.py."""
    motivos = []
    if codigo_saida != 0:
        motivos.append(f"script saiu com código {codigo_saida}")
    if bruto is None:
        return False, motivos + ["resultado ausente"], {}
    try:
        d = json.loads(bruto)
    except (ValueError, TypeError):
        return False, motivos + ["resultado malformado (JSON inválido)"], {}
    if not isinstance(d, dict) or not isinstance(d.get("verificacoes"), dict) or not d["verificacoes"]:
        return False, motivos + ["resultado sem verificações"], {}
    v = d["verificacoes"]
    if d.get("jornada") != jornada:
        motivos.append(f"resultado é da jornada {d.get('jornada')!r}, esperada {jornada}")
    if not isinstance(d.get("sha"), str) or not SHA_RE.match(d["sha"]) or d["sha"] != sha_head:
        motivos.append(f"SHA do resultado ({d.get('sha')!r}) difere do HEAD ({sha_head})")
    if not all(x is True for x in v.values()):
        motivos += [f"falhou: {n}" for n, x in v.items() if x is not True]
    if d.get("total") != len(v) or d.get("aprovadas") != sum(1 for x in v.values() if x is True):
        motivos.append("contagem aprovadas/total inconsistente com as verificações")
    cat = {"positivo": 0, "negativo": 0}
    for n in v:
        c = classificar(jornada, n)
        if c in cat:
            cat[c] += 1
    for c, k in cat.items():
        if k == 0:
            motivos.append(f"nenhuma verificação {c}")
    for n in req["dependencia"]:
        if v.get(n) is not True:
            motivos.append(f"dependência externa indisponível sem cobertura verde: {n}")
    resumo = {"aprovadas": sum(1 for x in v.values() if x is True), "total": len(v),
              "positivas": cat["positivo"], "negativas": cat["negativo"],
              "dependencia_indisponivel": req["dependencia"], "index_html_sha256": d.get("index_html_sha256")}
    return not motivos, motivos, resumo


def main():
    if len(sys.argv) != 2:
        print(__doc__); return 2
    saida = pathlib.Path(sys.argv[1]).resolve(); saida.mkdir(parents=True, exist_ok=True)
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RAIZ, capture_output=True, text=True).stdout.strip()
    inicio_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.monotonic()
    jornadas, tudo_ok = {}, True
    for j, req in JORNADAS.items():
        pasta = saida / j.lower(); pasta.mkdir(exist_ok=True)
        arq = pasta / req["resultado"]
        arq.unlink(missing_ok=True)  # resultado velho de outra execução não pode passar por novo
        tj = time.monotonic()
        try:
            p = subprocess.run([sys.executable, str(RAIZ / req["script"]), str(pasta)], cwd=RAIZ,
                               capture_output=True, text=True, timeout=600)
            codigo, log = p.returncode, p.stdout + p.stderr
        except subprocess.TimeoutExpired:
            codigo, log = "timeout (600 s)", ""
        (pasta / "saida.log").write_text(log, "utf-8")
        bruto = arq.read_text("utf-8") if arq.exists() else None
        ok, motivos, resumo = avaliar(j, req, codigo, bruto, sha)
        tudo_ok &= ok
        jornadas[j] = {"ok": ok, "codigo_saida": codigo, "duracao_ms": round((time.monotonic() - tj) * 1000),
                       "motivos": motivos, **resumo}
        print(f"{'PASS' if ok else 'FAIL'} {j}: {resumo.get('aprovadas', 0)} de {resumo.get('total', 0)}, "
              f"{resumo.get('positivas', 0)} positivas, {resumo.get('negativas', 0)} negativas"
              + ("" if ok else " | " + "; ".join(motivos)))
    (saida / "resultado-suite.json").write_text(json.dumps({
        "suite": "e2e-jornadas-essenciais", "tarefa": "petshop-teste-10-3", "sha": sha, "ok": tudo_ok,
        "iniciado_em_utc": inicio_utc, "duracao_ms": round((time.monotonic() - t0) * 1000),
        "ambiente": "local 127.0.0.1, Chromium Playwright (premissa A1)", "jornadas": jornadas},
        ensure_ascii=False, indent=2) + "\n", "utf-8")
    print(f"Suíte E2E {'VERDE' if tudo_ok else 'VERMELHA'} no SHA {sha}")
    return 0 if tudo_ok else 1


if __name__ == "__main__":
    sys.exit(main())
