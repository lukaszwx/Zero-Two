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


class TestEstabilidade(unittest.TestCase):
    @patch("zero_two.modelos.http.client.HTTPConnection")
    def test_modelo_resposta_malformada(self, conexao):
        from zero_two.modelos import OllamaLocal
        from zero_two.agente import ZeroTwo
        resposta = conexao.return_value.getresponse.return_value
        resposta.status = 200
        for dados in [b'[]', b'null', b'{}', b'{"response":123}', b'erro']:
            resposta.read.return_value = dados
            self.assertIn("indisponível", ZeroTwo(modelo=OllamaLocal("teste")).responder("ia oi"))
        self.assertEqual(conexao.return_value.close.call_count, 5)

    @patch("zero_two.ferramentas.webbrowser.open")
    def test_cancelar_pendencias(self, navegador):
        from zero_two.agente import ZeroTwo
        agente = ZeroTwo()
        agente.responder("abra githb")
        agente.cancelar_pendencias()
        agente.responder("confirmar atalho")
        navegador.assert_not_called()

    @patch("zero_two.workspace.abrir_editor")
    def test_referencia_nao_muda_de_destino(self, editor):
        from zero_two.agente import ZeroTwo
        from zero_two.memoria import Memoria
        with tempfile.TemporaryDirectory() as pasta:
            base = Path(pasta)
            a, b = base / "a", base / "b"
            a.mkdir()
            b.mkdir()
            agente = ZeroTwo(memoria=Memoria(base / "dados.db"))
            agente.workspace.cadastrar("teste", str(a))
            agente.responder("selecionar projeto teste")
            agente.workspace.remover("teste")
            agente.workspace.cadastrar("teste", str(b))
            self.assertIn("alterado", agente.responder("editar projeto atual"))
            agente.responder("confirmar referência")
            editor.assert_not_called()
