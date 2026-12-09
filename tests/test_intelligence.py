import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zero_two.agente import ZeroTwo
from zero_two.memoria import Memoria
from zero_two.contexto import Contexto


class TestIntelligence(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.base = Path(pasta.name)
        self.projeto = self.base / "Caju"
        self.projeto.mkdir()
        (self.projeto / "Main.java").touch()
        self.memoria = Memoria(self.base / "dados.db")
        self.agente = ZeroTwo(memoria=self.memoria)
        self.agente.responder(f"cadastrar projeto Caju={self.projeto}")

    def test_contexto_explicito(self):
        self.assertIn("Nenhum projeto", self.agente.responder("analisar esse projeto"))
        self.assertEqual(self.agente.responder("selecionar projeto caju"), "Projeto atual: Caju")
        self.assertIn("Java (1)", self.agente.responder("analisar esse projeto"))
        self.assertIn("Caju", self.agente.responder("sugestões"))
        novo = ZeroTwo(memoria=self.memoria)
        self.assertIn("Projeto atual: nenhum", novo.responder("contexto"))
        self.agente.responder("limpar contexto")
        self.assertIn("Nenhum projeto", self.agente.responder("analisar esse projeto"))

    @patch("zero_two.workspace.abrir_editor", return_value="ok")
    def test_confirmar_referencia(self, editor):
        self.agente.responder("selecionar projeto Caju")
        self.assertIn("confirmar referência", self.agente.responder("editar projeto atual"))
        editor.assert_not_called()
        self.agente.responder("confirmar referência")
        editor.assert_called_once_with(self.projeto.resolve())
        self.agente.responder("confirmar referência")
        editor.assert_called_once()

    @patch("zero_two.workspace.abrir_pasta")
    def test_cancelar_e_expirar(self, abrir):
        self.agente.responder("selecionar projeto Caju")
        self.agente.responder("abrir projeto atual")
        self.agente.responder("cancelar")
        self.agente.responder("confirmar referência")
        with patch("zero_two.agente.monotonic", return_value=100):
            self.agente.responder("abrir projeto atual")
        with patch("zero_two.agente.monotonic", return_value=131):
            self.agente.responder("confirmar referência")
        abrir.assert_not_called()

    def test_contexto_expira(self):
        agora = [10]
        contexto = Contexto(relogio=lambda: agora[0])
        contexto.selecionar("Caju")
        agora[0] += 1800
        self.assertIn("Projeto atual: nenhum", contexto.descrever())

    def test_busca(self):
        self.agente.responder("guarde estudo=Álgebra em Java")
        self.agente.responder("adicionar tarefa Revisar Java")
        resposta = self.agente.responder("buscar nas notas java")
        self.assertIn("Álgebra em Java", resposta)
        self.assertIn("Revisar Java", resposta)
        self.assertIn("Caju", self.agente.responder("buscar informações locais Caju"))
        self.assertNotIn(str(self.projeto), self.agente.responder("buscar informações locais Caju"))
        self.assertIn("Nenhuma", self.agente.responder("buscar nas notas inexistente"))

    def test_remocao_e_rotinas(self):
        self.agente.responder("selecionar projeto Caju")
        self.assertNotIn("Rotina cadastrada", self.agente.responder("criar rotina x=editar projeto atual"))
        self.agente.responder("remover projeto Caju")
        self.assertIn("Projeto atual: nenhum", self.agente.responder("contexto"))
