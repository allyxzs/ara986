import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from politicas.core import ENTRADA_DEMO, avaliar, avaliar_indicador, grafico_svg, resultado_demo
from politicas.server import criar_servidor


class TestNucleo(unittest.TestCase):
    def test_did_manual(self):
        ind = avaliar_indicador({
            "nome": "X", "unidade": "u", "maior_melhor": True,
            "tratamento": {"antes": 10, "depois": 16, "n": 100, "desvio": 2},
            "controle": {"antes": 10, "depois": 12, "n": 100, "desvio": 2},
        })
        self.assertEqual(ind["efeito_did"], 4.0)
        self.assertLess(ind["ic95"][0], 4.0)
        self.assertGreater(ind["ic95"][1], 4.0)
        self.assertEqual(ind["veredito"], "favorável no modelo")

    def test_menor_melhor_e_inconclusivo(self):
        r = resultado_demo()
        evasao = next(i for i in r["indicadores"] if i["nome"] == "Evasão escolar")
        self.assertLess(evasao["efeito_did"], 0)
        nota = next(i for i in r["indicadores"] if i["nome"].startswith("Nota"))
        self.assertTrue(nota["veredito"].startswith("inconclusivo"))

    def test_demo_rotulada_e_custo(self):
        r = resultado_demo()
        self.assertTrue(r["simulacao"])
        self.assertIn("SIMULAÇÃO ROTULADA", r["aviso"])
        self.assertEqual(r["custo_por_beneficiado"], 200.0)
        self.assertEqual(len(r["indicadores"]), 4)
        soma = sum(r["resumo"].values())
        self.assertEqual(soma, 4)

    def test_validacao(self):
        with self.assertRaises(ValueError):
            avaliar({"indicadores": []})
        ruim = json.loads(json.dumps(ENTRADA_DEMO))
        ruim["indicadores"][0]["tratamento"]["n"] = 1
        with self.assertRaises(ValueError):
            avaliar(ruim)
        ruim2 = json.loads(json.dumps(ENTRADA_DEMO))
        del ruim2["indicadores"][0]["controle"]
        with self.assertRaises(ValueError):
            avaliar(ruim2)

    def test_grafico_deterministico(self):
        self.assertEqual(grafico_svg(), grafico_svg())
        self.assertIn("simulação", grafico_svg())


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, rota):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{rota}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health_pagina_demo(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        health = json.loads(corpo)
        self.assertTrue(health["ok"])
        self.assertEqual(health["agente"], "ara986")
        self.assertEqual(health["porta"], 9860)
        _, pagina = self._get("/")
        self.assertIn("mesa de gabinete", pagina.lower())
        self.assertIn("EVIDÊNCIA", pagina)
        _, demo = self._get("/api/demo")
        self.assertEqual(len(json.loads(demo)["indicadores"]), 4)

    def test_post_avaliar(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/avaliar",
            data=json.dumps(ENTRADA_DEMO).encode("utf-8"),
            method="POST",
        )
        with urllib.request.urlopen(req) as r:
            self.assertEqual(r.status, 200)
            self.assertTrue(json.loads(r.read())["simulacao"])
        req_ruim = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/avaliar",
            data=b"{quebrado", method="POST",
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req_ruim)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
