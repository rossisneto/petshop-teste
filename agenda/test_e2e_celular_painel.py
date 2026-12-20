"""E2E Playwright do aceite da issue #23: reservar pelo celular (prototipo/index.html em modo conectado) e ver a MESMA
reserva no painel da loja (agenda/painel.html), persistida no PostgreSQL, inclusive após recarregar o painel.

Banco DESCARTÁVEL (recria o schema public). Uso:
  AGENDA_TEST_DSN="host=/tmp port=5432 dbname=postgres user=postgres" python3 -m unittest -v agenda/test_e2e_celular_painel.py
Opcional: AGENDA_E2E_EVID=<pasta> grava capturas de tela. Datas no fuso da loja (America/Sao_Paulo); API em UTC.
"""
from datetime import datetime, timedelta
from pathlib import Path
from threading import Thread
from zoneinfo import ZoneInfo
import os
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parent))
import api  # noqa: E402
from playwright.sync_api import sync_playwright, expect  # noqa: E402

FUSO = "America/Sao_Paulo"
SERVICOS = {"banho": 60, "tosa": 60, "banho-tosa": 90, "hidratacao": 60}


def proximo_dia_util():
    d = datetime.now(ZoneInfo(FUSO)).date() + timedelta(days=1)  # protótipo aceita a partir de amanhã (fuso da loja)
    return d + timedelta(days=1) if d.weekday() == 6 else d  # fechado aos domingos


class CelularPainel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dsn = os.environ["AGENDA_TEST_DSN"]
        with api.conectar(cls.dsn) as c:
            c.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public")
            c.commit()
            api.criar_schema(c)
            for loja in ("centro", "bairro"):
                c.execute("INSERT INTO loja VALUES (%s, %s, %s, '08:00', '18:00')", (loja, "Loja " + loja, FUSO))
                for s, dur in SERVICOS.items():
                    c.execute("INSERT INTO servico VALUES (%s, %s, %s)", (loja, s, dur))
                    for n, nome in ((1, "Ana"), (2, "Beto")):
                        c.execute("INSERT INTO unidade VALUES (%s, %s, %s, %s)", (loja, s, n, nome))
            c.commit()
        cls.srv = api.servidor(cls.dsn)
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch()
        cls.dia = proximo_dia_util().isoformat()
        cls.evid = Path(os.environ["AGENDA_E2E_EVID"]) if os.environ.get("AGENDA_E2E_EVID") else None
        if cls.evid:
            cls.evid.mkdir(parents=True, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.srv.shutdown()

    def foto(self, pg, nome):
        if self.evid:
            pg.screenshot(path=str(self.evid / nome), full_page=True)

    def celular(self):
        ctx = self.browser.new_context(viewport={"width": 360, "height": 740}, is_mobile=True, has_touch=True,
                                       timezone_id=FUSO, locale="pt-BR")
        self.addCleanup(ctx.close)
        return ctx.new_page()

    @staticmethod
    def escolher(pg, seletor):  # toque real no rótulo visível, como a pessoa faz no celular
        pg.locator("label.opt").filter(has=pg.locator(seletor)).first.click()

    def preencher(self, pg, hora="10:00", pet="Paçoca", cliente="Maria Teste"):
        pg.goto(self.base + "/?loja=centro")
        expect(pg.locator("#aviso-txt")).to_contain_text("conectada")
        self.escolher(pg, "input[name=servico][value=banho-tosa]")
        self.escolher(pg, "input[name=porte][value=M]")
        pg.fill("#pet", pet)
        pg.fill("#cliente", cliente)
        with pg.expect_response(lambda r: "/disponibilidade" in r.url):
            pg.fill("#data", self.dia)  # fill dispara change: uma consulta de horários
        slot = pg.locator("#slots label.opt", has_text=hora)
        expect(slot).to_have_count(1)
        slot.click()
        expect(slot.locator("input")).to_be_checked()

    def contar(self, rid=None):
        with api.conectar(self.dsn) as c:
            if rid:
                return c.execute("SELECT count(*) FROM reserva WHERE id = %s", (rid,)).fetchone()[0]
            return c.execute("SELECT count(*) FROM reserva").fetchone()[0]

    def test_1_reserva_no_celular_aparece_no_painel_apos_recarregar(self):
        pg = self.celular()
        self.preencher(pg)
        self.foto(pg, "e2e-1-celular-preenchido.png")
        pg.click("#btn-confirmar")
        expect(pg.locator("#ok")).to_be_visible()
        expect(pg.locator("#ok-titulo")).to_have_text("Reserva confirmada")
        rid = pg.locator("#ok-id").inner_text().strip()
        self.assertRegex(rid, r"^[0-9a-f-]{36}$")
        self.assertIn("10:00", pg.locator("#ok-txt").inner_text())
        self.foto(pg, "e2e-2-celular-confirmado.png")
        self.assertEqual(self.contar(rid), 1, "reserva gravada no banco")
        # Duplo toque/reenvio do mesmo formulário: mesma Idempotency-Key, mesma reserva, nada duplicado.
        antes = self.contar()
        pg.click("#btn-confirmar")
        expect(pg.locator("#ok")).to_be_visible()
        self.assertEqual(pg.locator("#ok-id").inner_text().strip(), rid)
        self.assertEqual(self.contar(), antes)

        ctx = self.browser.new_context(viewport={"width": 1280, "height": 800}, timezone_id=FUSO, locale="pt-BR")
        self.addCleanup(ctx.close)
        painel = ctx.new_page()
        painel.goto(f"{self.base}/painel?loja=centro&data={self.dia}")
        linha = painel.locator(f"#linhas tr[data-id='{rid}']")
        expect(linha).to_have_count(1)
        expect(linha).to_contain_text("Paçoca")
        expect(linha).to_contain_text("Maria Teste")
        expect(linha).to_contain_text("10:00–11:30")
        painel.reload()
        expect(painel.locator(f"#linhas tr[data-id='{rid}']")).to_have_count(1)
        self.foto(painel, "e2e-3-painel-apos-recarregar.png")
        # Outra loja não vê a reserva (isolamento por loja).
        painel.goto(f"{self.base}/painel?loja=bairro&data={self.dia}")
        expect(painel.locator("#estado")).to_have_text("Nenhuma reserva ativa nesta data.")
        expect(painel.locator(f"tr[data-id='{rid}']")).to_have_count(0)

    def test_2_horario_lotado_some_do_celular(self):
        # 2 unidades: após ocupar as duas às 14:00, o celular não oferece mais 14:00.
        for pet in ("Rex", "Bidu"):
            pg = self.celular()
            self.preencher(pg, hora="14:00", pet=pet)
            pg.click("#btn-confirmar")
            expect(pg.locator("#ok")).to_be_visible()
        pg = self.celular()
        pg.goto(self.base + "/?loja=centro")
        self.escolher(pg, "input[name=servico][value=banho-tosa]")
        pg.fill("#data", self.dia)
        pg.locator("#data").dispatch_event("change")
        expect(pg.locator("#slots label.opt").first).to_be_visible()
        expect(pg.locator("#slots label.opt", has_text="14:00")).to_have_count(0)

    def test_3_falha_fechada_resposta_malformada_e_recusa(self):
        pg = self.celular()
        pg.route("**/disponibilidade*", lambda r: r.fulfill(status=200, content_type="application/json", body='{"x":1}'))
        pg.goto(self.base + "/?loja=centro")
        self.escolher(pg, "input[name=servico][value=banho]")
        pg.fill("#data", self.dia)
        pg.locator("#data").dispatch_event("change")
        expect(pg.locator("#slots")).to_contain_text("Não foi possível carregar os horários")
        expect(pg.locator("#slots input")).to_have_count(0)
        # API recusa a reserva (ex.: 500): nada de confirmação.
        pg2 = self.celular()
        pg2.route("**/reservas", lambda r: r.fulfill(status=500, content_type="application/json", body='{"erro":"x"}'))
        self.preencher(pg2, hora="16:00", pet="Toby")
        pg2.click("#btn-confirmar")
        expect(pg2.locator("#e-envio")).to_contain_text("Nada foi gravado")
        expect(pg2.locator("#ok")).not_to_be_visible()

    def test_3b_sem_nome_do_cliente_nao_envia(self):
        pg = self.celular()
        self.preencher(pg, hora="08:00", pet="Mel", cliente=" ")
        antes = self.contar()
        enviados = []
        pg.on("request", lambda r: enviados.append(r.url) if r.method == "POST" else None)
        pg.click("#btn-confirmar")
        expect(pg.locator("#e-cliente")).to_have_text("Informe seu nome (mínimo 2 letras).")
        expect(pg.locator("#ok")).not_to_be_visible()
        self.assertEqual(enviados, [])
        self.assertEqual(self.contar(), antes)

    def test_4_painel_sem_filtro_recusa(self):
        ctx = self.browser.new_context()
        self.addCleanup(ctx.close)
        pg = ctx.new_page()
        pg.goto(self.base + "/painel")
        expect(pg.locator("#estado")).to_have_text("Informe loja e data.")
        pg.goto(f"{self.base}/painel?loja=inexistente&data={self.dia}")
        expect(pg.locator("#estado")).to_contain_text("loja_desconhecida")

    def test_5_painel_descarta_resposta_fora_de_ordem(self):
        # Revisão: reter GET loja=centro, trocar para bairro (lista vazia) e só então liberar centro.
        # A resposta antiga não pode aparecer sob o filtro bairro.
        ctx = self.browser.new_context(timezone_id=FUSO, locale="pt-BR")
        self.addCleanup(ctx.close)
        pg = ctx.new_page()
        retidas = []

        def reter(route):
            if "loja=centro" in route.request.url:
                retidas.append(route)  # segura sem responder
            else:
                route.continue_()
        pg.route("**/painel/reservas*", reter)
        pg.goto(f"{self.base}/painel?loja=centro&data={self.dia}")
        expect(pg.locator("#estado")).to_have_text("Carregando…")
        self.assertEqual(len(retidas), 1)
        pg.fill("#loja", "bairro")
        pg.click("button[type=submit]")
        expect(pg.locator("#estado")).to_have_text("Nenhuma reserva ativa nesta data.")
        corpo = ('{"loja":"centro","data":"%s","reservas":[{"id":"reserva-centro","inicio":"%sT13:00:00Z",'
                 '"fim":"%sT14:00:00Z","servico":"banho","pet":"Rex","cliente":"Cliente Centro"}]}') % ((self.dia,) * 3)
        try:
            retidas[0].fulfill(status=200, content_type="application/json", body=corpo)
        except Exception:
            pass  # consulta já abortada pelo painel: também é o comportamento esperado
        pg.wait_for_timeout(300)
        self.assertIn("loja=bairro", pg.url)
        expect(pg.locator("#loja")).to_have_value("bairro")
        expect(pg.locator("#estado")).to_have_text("Nenhuma reserva ativa nesta data.")
        expect(pg.locator("#linhas tr")).to_have_count(0)
        expect(pg.locator("#tabela")).to_be_hidden()
        self.assertNotIn("Cliente Centro", pg.content())

    def test_6_painel_recusa_resposta_de_outra_loja_ou_data(self):
        ctx = self.browser.new_context(timezone_id=FUSO, locale="pt-BR")
        self.addCleanup(ctx.close)
        pg = ctx.new_page()
        linha = '{"id":"x","inicio":"%sT13:00:00Z","fim":"%sT14:00:00Z","servico":"banho","pet":"Rex","cliente":"Intruso"}' % (
            self.dia, self.dia)
        for loja, data in (("centro", self.dia), ("bairro", "2000-01-01")):
            corpo = '{"loja":"%s","data":"%s","reservas":[%s]}' % (loja, data, linha)
            pg.unroute("**/painel/reservas*")
            pg.route("**/painel/reservas*", lambda r, _req=None, b=corpo: r.fulfill(status=200, content_type="application/json", body=b))
            pg.goto(f"{self.base}/painel?loja=bairro&data={self.dia}")
            expect(pg.locator("#estado")).to_contain_text("resposta_invalida")
            expect(pg.locator("#linhas tr")).to_have_count(0)


if __name__ == "__main__":
    unittest.main()
