#!/usr/bin/env python3
"""Testes positivos e negativos de cada jornada, para o CI.

Uso: python3 prototipo/ci_jornadas.py <pasta-de-evidencias>

1. Roda e2e_jornadas.py na página real: tudo precisa passar.
2. Roda o mesmo roteiro em cópias sabotadas da página: o check indicado precisa reprovar cada uma.
3. Exige ao menos um teste positivo e um negativo por jornada.

Falha fechada: sabotagem que não se aplica, roteiro que quebra ou estoura o tempo, ou resultado ausente
ou malformado reprovam o CI; nunca contam como sabotagem detectada.
"""
import concurrent.futures
import json
import os
import pathlib
import subprocess
import sys
import tempfile

AQUI = pathlib.Path(__file__).resolve().parent
JORNADAS = ("J1", "J2")  # jornadas essenciais aprovadas pelo PO (tarefa 3.1)
TEMPO_MAX_S = 180
# Runner próprio da OCI tem 2 CPUs divididas com outros runners: 4 Chromium em paralelo estouravam
# o tempo (run 50172966494). Padrão sequencial; CI_JORNADAS_PARALELO=N acelera em máquina folgada.
def paralelo(valor):
    """Ausente, malformado ou menor que 1 vira 1 (sequencial): nunca mais carga que o pedido."""
    try:
        return max(1, int(valor or "1"))
    except ValueError:
        return 1


PARALELO = paralelo(os.environ.get("CI_JORNADAS_PARALELO"))

# (jornada, defeito, trecho original, trecho sabotado, check que precisa reprovar)
SABOTAGENS = [
    ("J1", "rótulo de demonstração oculto", '<div class="demo"', '<div style="display:none" class="demo"',
     "J1.1 petshop, rótulo de demonstração e vitrine"),
    ("J1", "vitrine com um serviço a menos", '=SERVICOS.map(s=>`<article', '=SERVICOS.slice(1).map(s=>`<article',
     "J1.1 petshop, rótulo de demonstração e vitrine"),
    ("J1", "card exibe preço que não é valor", "<b>${brl(s.p[p.id])}</b></li>`).join(\"\")}</ul></article>",
     "<b>a combinar</b></li>`).join(\"\")}</ul></article>",
     "J1.2 cada serviço com descrição, 3 preços e rótulo fictício"),
    ("J1", "preços sem o rótulo de fictícios", 'Preços por porte. <span class="tag">', 'Preços por porte. <span>',
     "J1.2 cada serviço com descrição, 3 preços e rótulo fictício"),
    ("J1", "contato sem WhatsApp", "(11) 90000-0000", "",
     "J1.3 endereço, telefone, WhatsApp, horário e rótulo fictício"),
    ("J2", "serviço deixa de ser obrigatório", 'mark(val("servico"),', "mark(true,", "J2.A2 recusa: sem serviço"),
    ("J2", "nome aceita 1 letra", ".trim().length>=2", ".trim().length>=1", "J2.A2 recusa: nome com 1 letra"),
    ("J2", "domingo aceito", "&&!domingo(d);", ";", "J2.A2 recusa: domingo"),
    ("J2", "data de hoje aceita", '&&d>=l.min&&', '&&', "J2.A2 recusa: hoje"),
    ("J2", "data além de 60 dias aceita", '&&d<=l.max&&', '&&', "J2.A2 recusa: além de 60 dias"),
    ("J2", "horário ocupado selecionável", '?"disabled":""', '?"":""', "J2.C5 horário ocupado fica desabilitado"),
    ("J2", "sábado atende às 13h", 'HORAS.filter(h=>h<"13:00"):HORAS;', 'HORAS.filter(h=>h<="13:00"):HORAS;', "J2.C6 sábado só tem horários antes das 13h"),
    ("J2", "confirmação com total errado", "Total ${brl(s.p[p.id])}", "Total ${brl(s.p.P)}",
     "J2.3 confirmação simulada com resumo correto"),
    ("J2", "dados enviados ao confirmar", 'if(!validar())return;', 'if(!validar())return;fetch("/envio",{method:"POST",body:"x"});',
     "RNF-3 só GET para o próprio servidor"),
    ("J2", "dados gravados no navegador", 'if(!validar())return;', 'if(!validar())return;localStorage.setItem("pet","x");',
     "J2.C8 recarregar limpa tudo, sem cookie nem armazenamento"),
]


def sabotar(html, antes, depois):
    if html.count(antes) != 1:
        raise ValueError(f"trecho esperado 1 vez, achado {html.count(antes)}: {antes}")
    return html.replace(antes, depois)


def ler_resultado(pasta):
    """Devolve {check: bool}; ausente, vazio ou malformado levanta ValueError."""
    try:
        r = json.loads((pathlib.Path(pasta) / "resultado.json").read_text("utf-8"))["resultados"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise ValueError(f"resultado ausente ou malformado ({type(e).__name__})") from None
    if not isinstance(r, dict) or not r or not all(isinstance(v, bool) for v in r.values()):
        raise ValueError("resultado vazio ou malformado")
    return r


def executar(saida, pagina):
    """Roda o roteiro em processo próprio; o código de saída precisa concordar com o resultado gravado."""
    try:
        p = subprocess.run([sys.executable, str(AQUI / "e2e_jornadas.py"), str(saida), str(pagina)],
                           capture_output=True, text=True, timeout=TEMPO_MAX_S)
    except subprocess.TimeoutExpired:
        raise ValueError(f"roteiro passou de {TEMPO_MAX_S} s") from None
    try:
        r = ler_resultado(saida)
    except ValueError as e:
        raise ValueError(f"{e}: {p.stderr.strip()[-600:]}") from None
    if p.returncode != (0 if all(r.values()) else 1):
        raise ValueError(f"código de saída {p.returncode} não bate com o resultado")
    return r


def avaliar_sabotagem(resultado, alvo):
    """None se o check alvo reprovou a página sabotada; senão, o motivo da falha."""
    if alvo not in resultado:
        return f"check inexistente: {alvo}"
    return "o defeito passou sem ser detectado" if resultado[alvo] else None


def cobertura(positivos, negativos):
    """Lista o que falta: cada jornada precisa de ao menos um teste de cada polaridade."""
    return [f"{j} sem teste {tipo}" for j in JORNADAS
            for tipo, nomes in (("positivo", positivos), ("negativo", negativos)) if not any(n.startswith(j) for n in nomes)]


def main():
    saida = pathlib.Path(sys.argv[1])
    linhas, falhas, positivos, negativos = [], [], [], []

    def anotar(tipo, nome, motivo=None):
        linhas.append((tipo, nome, motivo))
        print(f"{'FAIL' if motivo else 'PASS'} [{tipo}] {nome}{': ' + motivo if motivo else ''}", flush=True)
        if motivo:
            falhas.append(nome)
        else:
            (negativos if tipo == "negativo" else positivos).append(nome)

    try:
        for nome, ok in executar(saida, AQUI).items():
            anotar("negativo" if " recusa: " in nome else "positivo", nome, None if ok else "reprovado")
    except ValueError as e:
        anotar("positivo", "página real", str(e))

    html = (AQUI / "index.html").read_text("utf-8")

    def rodar(s):
        _, _, antes, depois, alvo = s
        try:
            with tempfile.TemporaryDirectory() as t:
                (pathlib.Path(t) / "index.html").write_text(sabotar(html, antes, depois), "utf-8")
                return avaliar_sabotagem(executar(pathlib.Path(t) / "saida", t), alvo)
        except ValueError as e:
            return str(e)

    with concurrent.futures.ThreadPoolExecutor(PARALELO) as ex:
        for s, motivo in zip(SABOTAGENS, ex.map(rodar, SABOTAGENS)):
            anotar("negativo", f"{s[0]} sabotagem reprovada: {s[1]}", motivo)

    faltas = cobertura(positivos, negativos)
    for f in faltas:
        print("FAIL [cobertura] " + f)
    total = f"{len(linhas) - len(falhas)} de {len(linhas)} testes aprovados ({len(positivos)} positivos, {len(negativos)} negativos)"
    print(total)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(f"### Jornadas: {total}\n\n| Tipo | Teste | Resultado |\n|---|---|---|\n")
            f.writelines(f"| {t} | {n} | {'reprovado' if m else 'aprovado'} |\n" for t, n, m in linhas)
            f.writelines(f"\n**Falta cobertura:** {x}\n" for x in faltas)
    return 1 if falhas or faltas else 0


if __name__ == "__main__":
    sys.exit(main())
