"""Testes da suíte de regressão sem navegador (python3 -m unittest discover -s regressao)."""
import importlib.util, json, pathlib, tempfile, unittest

# Carrega pelo caminho: "import regressao" pegaria o diretório regressao/ como pacote ao rodar da raiz.
_spec = importlib.util.spec_from_file_location("regressao_suite", pathlib.Path(__file__).resolve().parent / "regressao.py")
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)

SHA = "a" * 40
FONTES = {"J1": (R.RAIZ / "prototipo/e2e_j1.py").read_text("utf-8"), "J2": (R.RAIZ / "prototipo/e2e_j2.py").read_text("utf-8")}


def no_roteiro(nome, fonte):
    """Nome literal no roteiro, ou montado pelo laço f"J1.N recusa {nome}: ..." com a chave da quebra presente."""
    if f'"{nome}"' in fonte:
        return True
    quebra = "catálogo ausente (null)"
    return quebra in nome and f'"{quebra}"' in fonte and f'"{nome.replace(quebra, "{nome}")}"' in fonte


def gravar(pasta, jornada, verif, sha=SHA, jornada_no_arquivo=None):
    p = pathlib.Path(pasta) / jornada.lower(); p.mkdir(parents=True, exist_ok=True)
    (p / f"resultado-{jornada.lower()}.json").write_text(json.dumps(
        {"jornada": jornada_no_arquivo or jornada, "sha": sha, "verificacoes": verif}), "utf-8")


def tudo_verde(pasta, **kw):
    for j in ("J1", "J2"):
        gravar(pasta, j, {n: True for jj, ns in R.DEFEITOS.values() if jj == j for n in ns}, **kw)


class Regressao(unittest.TestCase):
    def test_cada_verificacao_existe_no_roteiro_que_roda_no_ci(self):
        for d, (j, nomes) in R.DEFEITOS.items():
            for n in nomes:
                self.assertTrue(no_roteiro(n, FONTES[j]), f"{d}: verificação não está em e2e_{j.lower()}.py: {n}")

    def test_positivo_tudo_verde(self):
        with tempfile.TemporaryDirectory() as t:
            tudo_verde(t)
            self.assertTrue(all(ok for _, ok, _ in R.avaliar(t, SHA)))

    def test_verificacao_reprovada_reprova_o_defeito(self):
        with tempfile.TemporaryDirectory() as t:
            tudo_verde(t)
            gravar(t, "J2", {n: (n != "D4 depois da virada: 17/12 virou hoje e é recusado")
                             for jj, ns in R.DEFEITOS.values() if jj == "J2" for n in ns})
            r = {d: ok for d, ok, _ in R.avaliar(t, SHA)}
            self.assertFalse(r["D4 limites de data na virada do dia (7.2)"])
            self.assertTrue(r["Data malformada (7.2)"])

    def test_verificacao_ausente_reprova(self):
        with tempfile.TemporaryDirectory() as t:
            tudo_verde(t)
            gravar(t, "J1", {"J1.1 qualquer": True})
            self.assertFalse(any(ok for d, ok, _ in R.avaliar(t, SHA) if R.DEFEITOS[d][0] == "J1"))

    def test_valor_nao_booleano_reprova(self):
        with tempfile.TemporaryDirectory() as t:
            tudo_verde(t)
            gravar(t, "J2", {n: "true" for jj, ns in R.DEFEITOS.values() if jj == "J2" for n in ns})
            self.assertFalse(any(ok for d, ok, _ in R.avaliar(t, SHA) if R.DEFEITOS[d][0] == "J2"))

    def test_resultado_ausente_reprova(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertFalse(any(ok for _, ok, _ in R.avaliar(t, SHA)))

    def test_resultado_malformado_reprova(self):
        with tempfile.TemporaryDirectory() as t:
            tudo_verde(t)
            (pathlib.Path(t) / "j1" / "resultado-j1.json").write_text("{nao json", "utf-8")
            self.assertFalse(any(ok for d, ok, _ in R.avaliar(t, SHA) if R.DEFEITOS[d][0] == "J1"))

    def test_outro_sha_reprova(self):
        with tempfile.TemporaryDirectory() as t:
            tudo_verde(t, sha="b" * 40)
            self.assertFalse(any(ok for _, ok, _ in R.avaliar(t, SHA)))

    def test_outra_jornada_reprova(self):
        with tempfile.TemporaryDirectory() as t:
            tudo_verde(t)
            gravar(t, "J1", {n: True for jj, ns in R.DEFEITOS.values() if jj == "J1" for n in ns}, jornada_no_arquivo="J2")
            self.assertFalse(any(ok for d, ok, _ in R.avaliar(t, SHA) if R.DEFEITOS[d][0] == "J1"))


if __name__ == "__main__":
    unittest.main()
