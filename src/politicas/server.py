"""Servidor local 127.0.0.1:9860 — só biblioteca padrão."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import avaliar, resultado_demo
from .web import PAGINA_HTML

PORTA_PADRAO = 9860


class Manipulador(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silêncio no terminal
        pass

    def _json(self, status: int, valor) -> None:
        corpo = json.dumps(valor, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        rota = self.path.split("?")[0]
        if rota == "/":
            corpo = PAGINA_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)
        elif rota == "/api/health":
            self._json(200, {
                "ok": True, "agente": "ara986",
                "nome": "Políticas Públicas em Dados",
                "porta": PORTA_PADRAO, "simulacao": True,
            })
        elif rota == "/api/demo":
            self._json(200, resultado_demo())
        elif rota == "/api/avaliar":
            self._json(405, {"erro": "use POST"})
        else:
            self._json(404, {"erro": "rota desconhecida"})

    def do_POST(self):
        rota = self.path.split("?")[0]
        if rota != "/api/avaliar":
            self._json(404, {"erro": "rota desconhecida"})
            return
        try:
            tamanho = min(int(self.headers.get("Content-Length", 0)), 65536)
            entrada = json.loads(self.rfile.read(tamanho).decode("utf-8"))
            self._json(200, avaliar(entrada))
        except (ValueError, json.JSONDecodeError) as e:
            self._json(400, {"erro": str(e)})


def criar_servidor(porta: int = PORTA_PADRAO) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)


def servir(porta: int = PORTA_PADRAO) -> None:
    servidor = criar_servidor(porta)
    print(f"ARA 986 — mesa de gabinete em http://127.0.0.1:{porta} (só nesta máquina)")
    print("SIMULAÇÃO ROTULADA: indicadores fictícios, não avalia política real.")
    servidor.serve_forever()
