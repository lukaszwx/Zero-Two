"""Coordena reconhecimento e execução; desconhecidos não executam nada."""
from .intencoes import reconhecer
from .ferramentas import FERRAMENTAS


class ZeroTwo:
    def responder(self, texto):
        if not isinstance(texto, str) or len(texto) > 1000:
            return "Informe um comando de até 1000 caracteres."
        intencao, argumentos = reconhecer(texto)
        ferramenta = FERRAMENTAS.get(intencao)
        if ferramenta is None:
            return "Ainda não reconheço esse pedido. Digite ajuda."
        try:
            return ferramenta(**argumentos)
        except (ValueError, SyntaxError, ArithmeticError, TypeError, OSError, RecursionError):
            return "Não consegui executar esse pedido. Confira os valores ou o aplicativo."
