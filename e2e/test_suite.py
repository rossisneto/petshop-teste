"""Testes da consolidação da suíte (sem navegador): a suíte reprova em vez de passar quando o resultado é inválido.

Uso: python3 -m unittest e2e/test_suite.py
"""
import json, pathlib, sys, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from suite import JORNADAS, avaliar  # noqa: E402

SHA = "a" * 40


def resultado(jornada="J1", sha=SHA, **troca):
    req = JORNADAS[jornada]
    v = {f"{jornada}.1 passo": True, f"{jornada}.N recusa algo": True, **{n: True for n in req["dependencia"]}}
    v.update(troca.pop("v", {}))
    d = {"jornada": jornada, "sha": sha, "aprovadas": sum(1 for x in v.values() if x is True), "total": len(v),
         "verificacoes": v}
    d.update(troca)
    return json.dumps(d)


class Avaliar(unittest.TestCase):
    def ok(self, j, codigo, bruto):
        return avaliar(j, JORNADAS[j], codigo, bruto, SHA)

    def test_positivo_j1_j2(self):
        for j in JORNADAS:
            ok, motivos, r = self.ok(j, 0, resultado(j))
            self.assertTrue(ok, motivos); self.assertGreaterEqual(min(r["positivas"], r["negativas"]), 1)

    def test_resultado_ausente_reprova(self):
        self.assertFalse(self.ok("J1", 0, None)[0])

    def test_json_malformado_reprova(self):
        self.assertFalse(self.ok("J1", 0, "{nao json")[0])
        self.assertFalse(self.ok("J1", 0, "[]")[0])
        self.assertFalse(self.ok("J1", 0, json.dumps({"jornada": "J1", "sha": SHA, "verificacoes": {}}))[0])

    def test_codigo_saida_nao_zero_reprova_mesmo_com_json_verde(self):
        self.assertFalse(self.ok("J1", 1, resultado())[0])
        self.assertFalse(self.ok("J1", "timeout (600 s)", resultado())[0])

    def test_outro_sha_reprova(self):
        self.assertFalse(self.ok("J1", 0, resultado(sha="b" * 40))[0])
        self.assertFalse(self.ok("J1", 0, resultado(sha=None))[0])

    def test_outra_jornada_reprova(self):
        self.assertFalse(avaliar("J1", JORNADAS["J1"], 0, resultado("J2"), SHA)[0])

    def test_verificacao_falha_ou_nao_booleana_reprova(self):
        self.assertFalse(self.ok("J2", 0, resultado("J2", v={"J2.1 passo": False}))[0])
        self.assertFalse(self.ok("J2", 0, resultado("J2", v={"J2.1 passo": "true"}))[0])

    def test_sem_negativo_reprova(self):
        d = json.loads(resultado("J1")); del d["verificacoes"]["J1.N recusa algo"]
        for n in JORNADAS["J1"]["dependencia"]:  # sem as de dependência também, para não contar como negativo
            del d["verificacoes"][n]
        d["total"] = d["aprovadas"] = len(d["verificacoes"])
        ok, motivos, _ = self.ok("J1", 0, json.dumps(d))
        self.assertFalse(ok); self.assertIn("nenhuma verificação negativo", motivos)

    def test_sem_positivo_reprova(self):
        d = json.loads(resultado("J2")); del d["verificacoes"]["J2.1 passo"]
        d["total"] = d["aprovadas"] = len(d["verificacoes"])
        self.assertIn("nenhuma verificação positivo", self.ok("J2", 0, json.dumps(d))[1])

    def test_sem_falha_de_dependencia_reprova(self):
        for j in JORNADAS:
            d = json.loads(resultado(j)); del d["verificacoes"][JORNADAS[j]["dependencia"][0]]
            d["total"] = d["aprovadas"] = len(d["verificacoes"])
            ok, motivos, _ = self.ok(j, 0, json.dumps(d))
            self.assertFalse(ok); self.assertTrue(any("dependência externa" in m for m in motivos))

    def test_contagem_adulterada_reprova(self):
        self.assertFalse(self.ok("J1", 0, resultado(total=999))[0])


if __name__ == "__main__":
    unittest.main()
