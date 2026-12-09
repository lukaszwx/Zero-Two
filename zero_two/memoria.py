"""Memória explícita, local e independente da conversa."""
import sqlite3
from contextlib import closing
from pathlib import Path


class Memoria:
    def __init__(self, caminho=None):
        self.caminho = Path(caminho) if caminho else Path.home() / ".zero_two" / "memoria.sqlite3"

    def _conectar(self):
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        conexao = sqlite3.connect(self.caminho, timeout=3)
        try:
            conexao.execute("CREATE TABLE IF NOT EXISTS notas (chave TEXT PRIMARY KEY, valor TEXT NOT NULL)")
            conexao.commit()
            return conexao
        except Exception:
            conexao.close()
            raise

    def guardar(self, chave, valor):
        if not chave or len(chave) > 80 or not valor.strip() or len(valor) > 900:
            raise ValueError("Chave ou nota inválida.")
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute("INSERT INTO notas VALUES (?, ?) ON CONFLICT(chave) DO UPDATE SET valor=excluded.valor", (chave, valor))
        return f"Guardei: {chave}."

    def lembrar(self, chave):
        with closing(self._conectar()) as conexao:
            linha = conexao.execute("SELECT valor FROM notas WHERE chave=?", (chave,)).fetchone()
        return linha[0] if linha else "Não tenho uma nota com essa chave."

    def listar(self):
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute("SELECT chave FROM notas ORDER BY chave LIMIT 100").fetchall()
        return "\n".join(linha[0] for linha in linhas) or "Nenhuma nota guardada."

    def esquecer(self, chave):
        with closing(self._conectar()) as conexao, conexao:
            quantidade = conexao.execute("DELETE FROM notas WHERE chave=?", (chave,)).rowcount
        return "Nota esquecida." if quantidade else "Nota não encontrada."

    def limpar(self):
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute("DELETE FROM notas")
        return "Memória limpa."
