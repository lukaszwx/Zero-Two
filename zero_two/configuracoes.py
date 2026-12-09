"""Preferências locais, validadas e escritas atomicamente."""
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import tempfile


@dataclass(frozen=True)
class Preferencias:
    som_temporizador: bool = True
    animacao: bool = True
    tamanho_texto: int = 11

    def __post_init__(self):
        if type(self.som_temporizador) is not bool or type(self.animacao) is not bool:
            raise ValueError("Preferências booleanas inválidas.")
        if type(self.tamanho_texto) is not int or not 10 <= self.tamanho_texto <= 16:
            raise ValueError("Tamanho de texto inválido.")


class Configuracoes:
    def __init__(self, caminho=None):
        self.caminho = Path(caminho) if caminho else Path.home() / ".zero_two" / "configuracoes.json"

    def carregar(self):
        try:
            with self.caminho.open("rb") as arquivo:
                dados = arquivo.read(16385)
            if len(dados) > 16384:
                raise ValueError("Configuração grande demais.")
            dados = json.loads(dados)
            if not isinstance(dados, dict):
                raise ValueError("Formato inválido.")
            padrao = asdict(Preferencias())
            return Preferencias(**{chave: dados.get(chave, valor) for chave, valor in padrao.items()})
        except (OSError, ValueError, TypeError):
            return Preferencias()

    def salvar(self, preferencias):
        if not isinstance(preferencias, Preferencias):
            raise TypeError("Preferências inválidas.")
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        temporario = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                             dir=self.caminho.parent, delete=False) as arquivo:
                temporario = Path(arquivo.name)
                json.dump(asdict(preferencias), arquivo, ensure_ascii=False, indent=2)
                arquivo.flush()
                os.fsync(arquivo.fileno())
            os.replace(temporario, self.caminho)
        finally:
            if temporario is not None:
                temporario.unlink(missing_ok=True)
