"""Casos negativos do inventário. Uso: python3 -m unittest discover -s dados -v"""
import copy
import json
import unittest

from validar_inventario import PAGINA, RAIZ, validar

INV = json.loads((RAIZ / "inventario.json").read_text("utf-8"))
HTML = PAGINA.read_text("utf-8")


def fonte(inv, ident):
    return next(f for f in inv["fontes"] if f["id"] == ident)


class Inventario(unittest.TestCase):
    def recusa(self, codigo, mudar):
        inv = copy.deepcopy(INV)
        mudar(inv)
        self.assertEqual(validar(inv, HTML), {codigo})

    def pagina_recusa(self, codigo, antes, depois):
        self.assertIn(antes, HTML)
        self.assertEqual(validar(INV, HTML.replace(antes, depois)), {codigo})

    def test_inventario_real_aceito_e_repetivel(self):
        self.assertEqual([validar(INV, HTML), validar(INV, HTML)], [set(), set()])

    def test_campo_obrigatorio_ausente_ou_vazio(self):
        for campo, codigo in (("origem", "E-ORIGEM"), ("fonte", "E-FONTE"), ("dono", "E-DONO"),
                              ("autorizacao", "E-AUTORIZACAO"), ("nome", "E-ESTRUTURA"), ("rotulos", "E-ROTULO")):
            with self.subTest(campo=campo, caso="ausente"):
                self.recusa(codigo, lambda i: fonte(i, "F1").pop(campo))
            with self.subTest(campo=campo, caso="nulo"):
                self.recusa(codigo, lambda i: fonte(i, "F1").update({campo: None}))
        for campo, codigo in (("fonte", "E-FONTE"), ("dono", "E-DONO")):
            with self.subTest(campo=campo, caso="a definir"):
                self.recusa(codigo, lambda i: fonte(i, "F1").update({campo: " A definir "}))

    def test_origem_desconhecida(self):
        for valor in ("Real", "exemplo", 0, ["real"]):
            with self.subTest(valor=valor):
                self.recusa("E-ORIGEM", lambda i: fonte(i, "F1").update(origem=valor))

    def test_projeto_alheio_ou_ausente(self):
        self.recusa("E-PROJETO", lambda i: i.update(project_id="outro-projeto"))
        self.recusa("E-PROJETO", lambda i: i.pop("project_id"))

    def test_autorizacao_pendente_incompleta_ou_nv_em_dado_sintetico(self):
        for mudanca in ({"situacao": "pendente"}, {"por": ""}, {"base": None}, {"em": "2026-02-30"},
                        {"situacao": "nv", "motivo": "sem registro"}):
            with self.subTest(mudanca=mudanca):
                self.recusa("E-AUTORIZACAO", lambda i: fonte(i, "F1")["autorizacao"].update(mudanca))

    def test_nv_sem_motivo_ou_sem_rotulo(self):
        self.recusa("E-AUTORIZACAO", lambda i: fonte(i, "F5")["autorizacao"].pop("motivo"))
        self.recusa("E-ROTULO", lambda i: fonte(i, "F5").update(rotulos=[]))

    def test_rotulo_em_local_inexistente(self):
        self.recusa("E-ROTULO", lambda i: fonte(i, "F4")["rotulos"][0].update(local="nao-existe"))

    def test_cada_rotulo_removido_da_pagina_e_recusado(self):
        for texto in ("serviços e valores fictícios", "serviços, preços e horários fictícios", "Valores fictícios.",
                      "serviço, valor e horário fictícios", "são exemplos", ">fictício<",
                      "Horários e ocupação simulados", "tempo estimado, ainda não medido"):
            with self.subTest(texto=texto):
                self.pagina_recusa("E-ROTULO", texto, "><" if texto.startswith(">") else "")

    def test_rotulo_so_em_script_nao_conta(self):
        t = "Horários e ocupação simulados"
        self.assertEqual(validar(INV, HTML.replace(t, "").replace("<script>", f"<script>// {t}\n")), {"E-ROTULO"})

    def test_constante_nova_ou_removida(self):
        self.pagina_recusa("E-COBERTURA", "const HORAS=", 'const AVALIACOES=[5];\nconst HORAS=')
        self.recusa("E-COBERTURA", lambda i: fonte(i, "F4").update(simbolos=[]))

    def test_fonte_duplicada(self):
        self.recusa("E-DUPLICADO", lambda i: fonte(i, "F2").update(id="F1"))

    def test_estrutura_invalida(self):
        for inv in (None, [], {}, {**INV, "fontes": []}, {**INV, "fontes": None}, {**INV, "fontes": ["F1"]}):
            with self.subTest(inv=str(inv)[:30]):
                self.assertEqual(validar(inv, HTML), {"E-ESTRUTURA"})


if __name__ == "__main__":
    unittest.main()
