"""Testes da falha fechada do ci_jornadas.py (sem navegador). Uso: python3 -m unittest discover -s prototipo"""
import pathlib
import subprocess
import tempfile
import unittest
from unittest import mock

import ci_jornadas as ci


class FalhaFechada(unittest.TestCase):
    def gravar(self, texto):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        if texto is not None:
            (pathlib.Path(t.name) / "resultado.json").write_text(texto, "utf-8")
        return t.name

    def test_paralelo_ausente_ou_malformado_fica_sequencial(self):
        for valor in (None, "", "x", "0", "-3", "2.5"):
            self.assertEqual(ci.paralelo(valor), 1, valor)
        self.assertEqual(ci.paralelo("3"), 3)

    def test_sabotagens_se_aplicam_na_pagina_atual(self):
        html = (ci.AQUI / "index.html").read_text("utf-8")
        for s in ci.SABOTAGENS:
            self.assertEqual(html.count(s[2]), 1, s[1])

    def test_resultado_ausente_ou_malformado_recusa(self):
        for texto in (None, "", "{", "[]", "{}", '{"resultados": {}}', '{"resultados": []}',
                      '{"resultados": {"J1": "true"}}', '{"resultados": {"J1": null}}'):
            with self.subTest(texto), self.assertRaises(ValueError):
                ci.ler_resultado(self.gravar(texto))

    def test_resultado_valido(self):
        self.assertEqual(ci.ler_resultado(self.gravar('{"resultados": {"J1": true}}')), {"J1": True})

    def test_codigo_de_saida_divergente_recusa(self):
        for texto, rc in (('{"resultados": {"J1": false}}', 0), ('{"resultados": {"J1": true}}', 1)):
            with self.subTest(rc=rc), mock.patch.object(ci.subprocess, "run", return_value=mock.Mock(returncode=rc, stderr="")):
                with self.assertRaises(ValueError):
                    ci.executar(self.gravar(texto), ".")

    def test_tempo_esgotado_recusa(self):
        with mock.patch.object(ci.subprocess, "run", side_effect=subprocess.TimeoutExpired("x", 1)), self.assertRaises(ValueError):
            ci.executar(self.gravar(None), ".")

    def test_sabotagem_precisa_do_trecho_exatamente_uma_vez(self):
        for html in ("", "aa"):
            with self.subTest(html), self.assertRaises(ValueError):
                ci.sabotar(html, "a", "b")
        self.assertEqual(ci.sabotar("xay", "a", "b"), "xby")

    def test_sabotagem_so_conta_se_o_check_alvo_reprovar(self):
        self.assertIsNone(ci.avaliar_sabotagem({"A": False}, "A"))
        self.assertIsNotNone(ci.avaliar_sabotagem({"A": True, "B": False}, "A"))
        self.assertIsNotNone(ci.avaliar_sabotagem({"B": False}, "A"))

    def test_cobertura_exige_as_duas_polaridades_por_jornada(self):
        self.assertEqual(ci.cobertura(["J1.1", "J2.1"], ["J1 x", "J2 x"]), [])
        self.assertEqual(ci.cobertura(["J1.1", "J2.1"], ["J2 x"]), ["J1 sem teste negativo"])
        self.assertEqual(len(ci.cobertura([], [])), 4)


if __name__ == "__main__":
    unittest.main()
