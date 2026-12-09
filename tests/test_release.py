import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from zero_two.configuracoes import Configuracoes, Preferencias
from zero_two.__main__ import main
from scripts.gerar_icone import gerar
import struct


class TestRelease(unittest.TestCase):
    def test_preferencias(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "config.json"
            config = Configuracoes(caminho)
            self.assertEqual(config.carregar(), Preferencias())
            config.salvar(Preferencias(False, False, 14))
            self.assertEqual(Configuracoes(caminho).carregar(), Preferencias(False, False, 14))
            caminho.write_text("{corrompido", encoding="utf-8")
            self.assertEqual(config.carregar(), Preferencias())

    def test_validacao(self):
        for dados in [(1, True, 11), (True, True, 100), (True, True, True)]:
            with self.assertRaises(ValueError):
                Preferencias(*dados)

    def test_icone(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "icone.ico"
            gerar(caminho)
            dados = caminho.read_bytes()
            self.assertEqual(struct.unpack("<HHH", dados[:6]), (0, 1, 6))
            for i in range(6):
                _, _, _, _, _, _, tamanho, offset = struct.unpack_from("<BBBBHHII", dados, 6+16*i)
                self.assertLessEqual(offset+tamanho, len(dados))
                self.assertEqual(struct.unpack_from("<I", dados, offset)[0], 40)

    def test_autoteste(self):
        self.assertEqual(main(["--autoteste"]), 0)
