"""Testes da varredura (python3 -m unittest discover -s seguranca). Valores de teste montados em partes para o próprio
arquivo não disparar a varredura."""
import pathlib, sys, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import varredura as V


def acha(linha):
    return [t for t, rx in V.PADROES.items() if rx.search(linha)]


class Varredura(unittest.TestCase):
    def test_detecta_padroes(self):
        self.assertIn("token GitHub", acha("x = " + "ghp" + "_" + "A" * 36))
        self.assertIn("chave AWS", acha("AKIA" + "ABCDEFGHIJKLMNOP"))
        self.assertIn("chave privada", acha("-----BEGIN " + "RSA PRIVATE KEY-----"))
        self.assertIn("atribuição de segredo", acha('api_key = "' + "q8Zr2LmN0pXv5TbW" + '"'))
        self.assertIn("URL com credencial", acha("postgres://app:" + "s3nhaF0rte" + "@db/x"))

    def test_nao_acusa_referencia_a_variavel(self):
        self.assertEqual(acha('token: "${{ secrets.X }}"'), [])
        self.assertEqual(acha("Authorization: Bearer $FLOW_TOKEN"), [])

    def test_repositorio_limpo(self):
        lista = V.arquivos()
        self.assertEqual(V.segredos(lista), [])
        self.assertEqual(V.dependencias(lista), [])


if __name__ == "__main__":
    unittest.main()
