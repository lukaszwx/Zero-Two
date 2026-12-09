"""Adaptadores opcionais. Respostas de modelos são texto, nunca comandos."""
import http.client
import json
from typing import Protocol


class Modelo(Protocol):
    def responder(self, texto: str) -> str: ...


class OllamaLocal:
    def __init__(self, nome, porta=11434):
        if not nome.strip():
            raise ValueError("Informe o nome de um modelo instalado.")
        self.nome = nome
        self.porta = porta

    def responder(self, texto):
        # Não segue redirecionamentos nem envia notas, histórico ou ferramentas.
        conexao = http.client.HTTPConnection("127.0.0.1", self.porta, timeout=30)
        try:
            dados = json.dumps({"model": self.nome, "prompt": texto,
                                "stream": False, "options": {"num_predict": 512}})
            conexao.request("POST", "/api/generate", dados, {"Content-Type": "application/json"})
            resposta = conexao.getresponse()
            if resposta.status != 200:
                raise ValueError("Modelo indisponível.")
            corpo = resposta.read(256001)
            if len(corpo) > 256000:
                raise ValueError("Resposta grande demais.")
            dados = json.loads(corpo)
            if not isinstance(dados, dict):
                raise ValueError("Resposta inválida.")
            valor = dados.get("response")
            if not isinstance(valor, str) or not valor.strip():
                raise ValueError("Resposta inválida.")
            return valor[:8000]
        finally:
            conexao.close()
