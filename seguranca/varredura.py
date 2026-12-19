"""Varredura de segredos e de fixação de dependências (tarefa petshop-teste-9-2).

Uso: python3 seguranca/varredura.py
Segredos: procura padrões de credencial em todo arquivo versionado (git ls-files). O achado é impresso REDIGIDO
(arquivo, linha e tipo; nunca o valor). Dependências: toda instalação pip nos workflows precisa estar fixada (==) e
listada em seguranca/requisitos-ci.txt, que o pip-audit varre no CI; toda action precisa estar fixada por SHA de 40.
Falha fechada: git indisponível, nenhum arquivo listado ou requisitos ausentes reprovam.
"""
import pathlib, re, subprocess, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PADROES = {
    "chave privada": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "token GitHub": re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})\b"),
    "chave AWS": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "chave Anthropic/OpenAI": re.compile(r"\bsk-(ant-)?[A-Za-z0-9_-]{32,}\b"),
    "token Slack": re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}\b"),
    "JWT": re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    "atribuição de segredo": re.compile(
        r"(?i)\b(password|passwd|senha|secret|token|api[_-]?key|client[_-]?secret)\b\s*[:=]\s*[\"'][^\"'\s$<{]{12,}[\"']"),
    "URL com credencial": re.compile(r"\b[a-z][a-z0-9+.-]*://[^/\s:@\"']+:[^/\s@\"']{6,}@"),
}
BINARIO = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf"}


def arquivos():
    p = subprocess.run(["git", "ls-files", "-z"], cwd=RAIZ, capture_output=True)
    if p.returncode != 0:
        raise SystemExit("FAIL git ls-files indisponível")
    lista = [RAIZ / x for x in p.stdout.decode().split("\0") if x]
    if not lista:
        raise SystemExit("FAIL nenhum arquivo versionado")
    return lista


def segredos(lista):
    achados = []
    for f in lista:
        if f.suffix.lower() in BINARIO or not f.is_file():
            continue
        try:
            texto = f.read_text("utf-8")
        except UnicodeDecodeError:
            continue
        for i, linha in enumerate(texto.splitlines(), 1):
            for tipo, rx in PADROES.items():
                if rx.search(linha):
                    achados.append(f"{f.relative_to(RAIZ)}:{i}: {tipo} (valor redigido)")
    return achados


def requisitos():
    arq = RAIZ / "seguranca/requisitos-ci.txt"
    if not arq.is_file():
        return None
    return {l.split("==")[0].lower(): l.strip() for l in arq.read_text("utf-8").splitlines()
            if l.strip() and not l.startswith("#")}


def dependencias(lista):
    req, achados = requisitos(), []
    if not req:
        return ["seguranca/requisitos-ci.txt ausente ou vazio"]
    for f in lista:
        rel = str(f.relative_to(RAIZ))
        if not rel.startswith(".github/workflows/"):
            continue
        for i, linha in enumerate(f.read_text("utf-8").splitlines(), 1):
            m = re.search(r"pip install (.*)", linha)
            if m:
                for pac in [x for x in m.group(1).split() if not x.startswith("-")]:
                    nome = re.split(r"[=<>!~\[]", pac)[0].lower()
                    if "==" not in pac:
                        achados.append(f"{rel}:{i}: {nome} sem versão fixada")
                    elif req.get(nome) != pac:
                        achados.append(f"{rel}:{i}: {pac} difere de requisitos-ci.txt ({req.get(nome)})")
            u = re.search(r"uses:\s*([^\s#]+)", linha)
            if u and not u.group(1).startswith("./") and not re.search(r"@[0-9a-f]{40}$", u.group(1)):
                achados.append(f"{rel}:{i}: action {u.group(1)} sem SHA fixo")
    return achados


def main():
    lista = arquivos()
    s, d = segredos(lista), dependencias(lista)
    for a in s:
        print("FAIL [segredo] " + a)
    for a in d:
        print("FAIL [dependencia] " + a)
    print(f"Varredura: {len(lista)} arquivos, {len(s)} achados de segredo, {len(d)} de dependência")
    return 1 if s or d else 0


if __name__ == "__main__":
    sys.exit(main())
