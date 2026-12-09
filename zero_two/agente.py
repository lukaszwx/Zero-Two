"""Núcleo local independente de interface e modelo."""
import sqlite3
from http.client import HTTPException
from time import monotonic
from . import __version__
from .intencoes import reconhecer
from .ferramentas import FERRAMENTAS
from .habilidades import Registro
from .memoria import Memoria


class ZeroTwo:
    def __init__(self, memoria=None, modelo=None):
        self.memoria = memoria if memoria is not None else Memoria()
        self.modelo = modelo
        self.registro = Registro()
        self._confirmacao_ate = 0
        for nome, ferramenta in FERRAMENTAS.items():
            self.registro.registrar(nome, ferramenta)
        self.registro.registrar("guardar", self.memoria.guardar)
        self.registro.registrar("lembrar", self.memoria.lembrar)
        self.registro.registrar("listar", self.memoria.listar)
        self.registro.registrar("esquecer", self.memoria.esquecer)

    def responder(self, texto):
        if not isinstance(texto, str) or len(texto) > 1000:
            return "Informe um comando de até 1000 caracteres."
        intencao, argumentos = reconhecer(texto)
        try:
            if intencao == "confirmar_limpar":
                if self._confirmacao_ate <= monotonic():
                    return "Digite limpar memória primeiro."
                self._confirmacao_ate = 0
                return self.memoria.limpar()
            self._confirmacao_ate = 0
            if intencao == "limpar":
                self._confirmacao_ate = monotonic() + 30
                return "Isso remove todas as notas. Digite confirmar limpar memória em até 30 segundos."
            if intencao == "conversar":
                if self.modelo is None:
                    return "IA opcional desativada. As ferramentas locais continuam disponíveis."
                try:
                    return self.modelo.responder(argumentos["texto"])
                except (OSError, ValueError, HTTPException, TypeError):
                    return "Modelo indisponível. As ferramentas locais continuam disponíveis."
            if intencao == "info":
                return f"Zero Two {__version__}: assistente local com ferramentas modulares."
            if intencao == "ajuda":
                return (FERRAMENTAS["ajuda"]() +
                        "\nMemória: guarde chave=valor | lembrar chave | memórias | esqueça chave | limpar memória"
                        "\nIA opcional: ia sua pergunta")
            habilidade = self.registro.obter(intencao)
            if habilidade is None:
                return "Ainda não reconheço esse pedido. Digite ajuda."
            return habilidade.executar(**argumentos)
        except (ValueError, SyntaxError, ArithmeticError, TypeError, OSError,
                RecursionError, sqlite3.Error):
            return "Não consegui executar esse pedido. Confira os valores ou o aplicativo."
