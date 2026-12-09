"""Registro de habilidades por instância, sem descoberta ou execução de código externo."""
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Habilidade:
    executar: Callable
    descricao: str


class Registro:
    def __init__(self):
        self._habilidades = {}

    def registrar(self, nome, executar, descricao=""):
        if nome in self._habilidades or not callable(executar):
            raise ValueError("Habilidade inválida ou duplicada.")
        self._habilidades[nome] = Habilidade(executar, descricao)

    def obter(self, nome):
        return self._habilidades.get(nome)
