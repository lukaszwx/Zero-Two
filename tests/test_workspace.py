import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zero_two.agente import ZeroTwo
from zero_two.memoria import Memoria
from zero_two.workspace import Workspace, inspecionar, pasta_local


class TestWorkspace(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.base = Path(pasta.name)
        self.projeto = self.base / "Projeto Com Espaço"
        self.projeto.mkdir()
        self.banco = self.base / "dados.db"
        self.agente = ZeroTwo(memoria=Memoria(self.banco))

    def cadastrar(self):
        return self.agente.responder(f'cadastrar projeto CajÚ="{self.projeto}"')

    def test_catalogo_persistente(self):
        self.assertIn("cadastrado", self.cadastrar())
        novo = ZeroTwo(memoria=Memoria(self.banco))
        self.assertIn("Projeto Com Espaço", novo.responder("projetos"))
        self.assertIn("já cadastrado", self.cadastrar())
        self.assertIn("removido", novo.responder("remover projeto caju"))
        self.assertTrue(self.projeto.is_dir())

    def test_inspecao(self):
        self.cadastrar()
        (self.projeto / "pom.xml").touch()
        (self.projeto / "Main.java").touch()
        (self.projeto / ".git").mkdir()
        (self.projeto / ".env").write_text("segredo")
        dependencias = self.projeto / "node_modules"
        dependencias.mkdir()
        (dependencias / "interno.js").touch()
        resposta = self.agente.responder("analisar projeto CAJU")
        self.assertIn("Java (1)", resposta)
        self.assertIn("Maven", resposta)
        self.assertIn("Git", resposta)
        self.assertNotIn("JavaScript", resposta)
        self.assertNotIn("segredo", resposta)
        self.assertIn("Arquivos considerados: 2", resposta)

    def test_limite(self):
        for numero in range(10):
            (self.projeto / f"{numero}.py").touch()
        arquivos, _, _, parcial = inspecionar(self.projeto, limite=3)
        self.assertLessEqual(arquivos, 3)
        self.assertTrue(parcial)

    def test_pasta_invalida(self):
        for caminho in ["relativo", str(Path(self.projeto.anchor)), str(self.base / "ausente")]:
            with self.subTest(caminho=caminho), self.assertRaises((ValueError, OSError)):
                pasta_local(caminho)

    @patch("zero_two.workspace.abrir_pasta", return_value="ok")
    @patch("zero_two.workspace.abrir_editor", return_value="ok")
    def test_abertura_explicita(self, editor, abrir):
        self.cadastrar()
        self.agente.responder("não abrir projeto caju")
        self.agente.responder("abrir projeto outro")
        abrir.assert_not_called()
        editor.assert_not_called()
        self.agente.responder("abrir projeto caju")
        abrir.assert_called_once_with(self.projeto.resolve())
        self.agente.responder("editar projeto caju")
        editor.assert_called_once_with(self.projeto.resolve())

    def test_memoria_separada(self):
        self.cadastrar()
        self.agente.responder("limpar memória")
        self.agente.responder("confirmar limpar memória")
        self.assertIn("CajÚ", self.agente.responder("projetos"))

    def test_link(self):
        fora = self.base / "fora"
        fora.mkdir()
        (fora / "externo.py").touch()
        try:
            (self.projeto / "link").symlink_to(fora, target_is_directory=True)
        except OSError:
            self.skipTest("Ambiente não permite links simbólicos.")
        arquivos, linguagens, _, _ = inspecionar(self.projeto)
        self.assertEqual(arquivos, 0)
        self.assertFalse(linguagens)
