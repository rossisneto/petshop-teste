"""Suíte de regressão dos defeitos já corrigidos (tarefa petshop-teste-9-2).

Uso: python3 regressao/regressao.py <pasta-de-evidencias-da-suite-e2e>
Lê <pasta>/j1/resultado-j1.json e <pasta>/j2/resultado-j2.json gerados por e2e/suite.py no mesmo job e confere que
cada verificação ligada a um defeito corrigido existe e passou. Falha fechada: resultado ausente, malformado, de outro
SHA, verificação ausente (renomeada) ou com valor diferente de True reprova.
"""
import json, pathlib, re, subprocess, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent

# Defeito corrigido -> (jornada, verificações exatas que provam a correção). Nome exato: renomear sem atualizar reprova.
DEFEITOS = {
    "D3 atalho de contato no celular (7.1)": ("J1", [
        "J1.D3 celular 360 px: menu oculto e atalho de contato visível",
        "J1.D3 atalho leva ao contato",
        "J1.D3 sem rolagem horizontal em 360 px",
        "J1.D3 atalho some no desktop (menu cobre)"]),
    "Vitrine fail-closed com catálogo indisponível (7.1)": ("J1", [
        "J1.N recusa catálogo ausente (null): erro explícito, sem cards nem preços"]),
    "D4 limites de data na virada do dia (7.2)": ("J2", [
        "D4 antes da virada: amanhã é 17/12 (dia local, não UTC)",
        "D4 depois da virada: 17/12 virou hoje e é recusado",
        "D4 depois da virada: 18/12 é aceito e o limite final avança para 15/02",
        "D4 depois da virada: 15/02 (novo 60º dia) é aceito"]),
    "Horário ocupado ou fora do expediente forçado pelo DOM (7.2)": ("J2", [
        "J2.N recusa horário ocupado forçado",
        "J2.N recusa sábado às 15h forçado"]),
    "Data malformada (7.2)": ("J2", ["J2.N recusa data malformada"]),
    "Reenvio não duplica a confirmação (7.2)": ("J2", ["J2.3 confirmar de novo não duplica (idempotente)"]),
    "Agendamento fail-closed com fonte indisponível (7.2)": ("J2", [
        "J2.N fonte indisponível: erro explícito, campos e confirmar desabilitados",
        "J2.N fonte indisponível: envio forçado não gera confirmação nem total"]),
}
SHA_RE = re.compile(r"^[0-9a-f]{40}$")


def carregar(pasta, jornada, sha_head):
    """Devolve {verificação: valor}; levanta ValueError se ausente, malformado, de outra jornada ou de outro SHA."""
    arq = pathlib.Path(pasta) / jornada.lower() / f"resultado-{jornada.lower()}.json"
    try:
        d = json.loads(arq.read_text("utf-8"))
        v = d["verificacoes"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise ValueError(f"{jornada}: resultado ausente ou malformado ({type(e).__name__})") from None
    if not isinstance(v, dict) or not v:
        raise ValueError(f"{jornada}: verificações vazias ou malformadas")
    if d.get("jornada") != jornada:
        raise ValueError(f"{jornada}: resultado é de {d.get('jornada')!r}")
    if not (isinstance(d.get("sha"), str) and SHA_RE.match(d["sha"]) and d["sha"] == sha_head):
        raise ValueError(f"{jornada}: SHA do resultado difere do HEAD")
    return v


def avaliar(pasta, sha_head):
    """Devolve lista de (defeito, ok, motivo). Qualquer erro de leitura reprova todos os defeitos da jornada."""
    cache, linhas = {}, []
    for defeito, (jornada, nomes) in DEFEITOS.items():
        if jornada not in cache:
            try:
                cache[jornada] = carregar(pasta, jornada, sha_head)
            except ValueError as e:
                cache[jornada] = e
        r = cache[jornada]
        if isinstance(r, ValueError):
            linhas.append((defeito, False, str(r)))
            continue
        faltas = [n for n in nomes if n not in r]
        falhas = [n for n in nomes if n in r and r[n] is not True]
        motivo = "; ".join([f"ausente: {n}" for n in faltas] + [f"reprovado: {n}" for n in falhas])
        linhas.append((defeito, not motivo, motivo))
    return linhas


def main():
    if len(sys.argv) != 2:
        print(__doc__); return 2
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RAIZ, capture_output=True, text=True).stdout.strip()
    linhas = avaliar(sys.argv[1], sha)
    for d, ok, m in linhas:
        print(("PASS " if ok else "FAIL ") + d + ("" if ok else f" -> {m}"))
    aprov = sum(ok for _, ok, _ in linhas)
    print(f"Regressão: {aprov} de {len(linhas)} defeitos corrigidos seguem corrigidos")
    return 0 if aprov == len(linhas) and linhas else 1


if __name__ == "__main__":
    sys.exit(main())
