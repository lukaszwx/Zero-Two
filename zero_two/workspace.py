"""Catálogo explícito de projetos. Inspeção local, limitada e somente leitura."""
from collections import Counter
from contextlib import closing
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import unicodedata

IGNORADOS = {"node_modules", "vendor", "target", "build", "dist", "out",
             "venv", "env", "__pycache__", "coverage", "bin", "obj"}
EXTENSOES = {
    ".py": "Python", ".java": "Java", ".js": "JavaScript", ".jsx": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript", ".c": "C", ".cpp": "C++",
    ".cs": "C#", ".go": "Go", ".rs": "Rust", ".kt": "Kotlin",
    ".html": "HTML", ".css": "CSS", ".sql": "SQL", ".php": "PHP",
    ".vue": "Vue", ".svelte": "Svelte", ".swift": "Swift",
}
MARCADORES = {
    "package.json": "Node.js", "tsconfig.json": "TypeScript", "pom.xml": "Maven",
    "build.gradle": "Gradle", "build.gradle.kts": "Gradle", "requirements.txt": "Python",
    "pyproject.toml": "Python", "cargo.toml": "Rust/Cargo", "go.mod": "Go",
    "dockerfile": "Docker", "compose.yml": "Docker Compose",
    "docker-compose.yml": "Docker Compose", "compose.yaml": "Docker Compose",
    "docker-compose.yaml": "Docker Compose",
}


def chave_projeto(nome):
    texto = unicodedata.normalize("NFD", nome.strip().casefold())
    return " ".join("".join(c for c in texto if not unicodedata.combining(c)).split())


def pasta_local(caminho):
    caminho = str(caminho).strip()
    if len(caminho) >= 2 and caminho[0] == caminho[-1] == '"':
        caminho = caminho[1:-1]
    # Não abre compartilhamentos UNC nem caminhos relativos.
    if caminho.startswith(("\\\\", "//")):
        raise ValueError("Escolha uma pasta local.")
    pasta = Path(caminho).expanduser()
    if not pasta.is_absolute():
        raise ValueError("Informe um caminho absoluto.")
    pasta = pasta.resolve(strict=True)
    if str(pasta).startswith(("\\\\", "//")) or not pasta.is_dir() or pasta == Path(pasta.anchor):
        raise ValueError("Escolha uma pasta de projeto, não a raiz do disco.")
    if pasta == Path.home().resolve():
        raise ValueError("Escolha uma pasta específica, não toda a pasta pessoal.")
    return pasta


def inspecionar(pasta, limite=5000, profundidade=6):
    contagem = Counter()
    tecnologias = set()
    arquivos = 0
    visitados = 0
    parcial = False
    pilha = [(pasta, 0)]
    while pilha and visitados < limite:
        diretorio, nivel = pilha.pop()
        try:
            with os.scandir(diretorio) as entradas:
                for entrada in entradas:
                    if visitados >= limite:
                        parcial = True
                        break
                    visitados += 1
                    nome = entrada.name.casefold()
                    if entrada.is_symlink() or (hasattr(entrada, "is_junction") and entrada.is_junction()):
                        continue
                    # Python 3.10/3.12: evita também reparse points no Windows.
                    if sys.platform == "win32" and getattr(entrada.stat(follow_symlinks=False), "st_file_attributes", 0) & 0x400:
                        continue
                    if nivel == 0 and nome == ".git":
                        tecnologias.add("Git")
                    if nome.startswith(".") or nome in IGNORADOS:
                        continue
                    if entrada.is_dir(follow_symlinks=False):
                        if nivel < profundidade:
                            pilha.append((Path(entrada.path), nivel + 1))
                        else:
                            parcial = True
                    elif entrada.is_file(follow_symlinks=False):
                        arquivos += 1
                        if nome in MARCADORES:
                            tecnologias.add(MARCADORES[nome])
                        linguagem = EXTENSOES.get(Path(nome).suffix)
                        if linguagem:
                            contagem[linguagem] += 1
        except OSError:
            parcial = True
    if pilha or visitados >= limite:
        parcial = True
    return arquivos, contagem, tecnologias, parcial


def abrir_pasta(pasta):
    if sys.platform == "win32":
        os.startfile(str(pasta))
    else:
        programa = "open" if sys.platform == "darwin" else "xdg-open"
        executavel = shutil.which(programa)
        if not executavel:
            return "Gerenciador de arquivos indisponível."
        subprocess.Popen([executavel, str(pasta)], shell=False)
    return "Solicitação de abertura da pasta enviada."


def abrir_editor(pasta):
    if sys.platform == "win32":
        candidatos = [
            Path(os.environ[var]) / relativo
            for var, relativo in [
                ("LOCALAPPDATA", "Programs/Microsoft VS Code/Code.exe"),
                ("ProgramFiles", "Microsoft VS Code/Code.exe"),
                ("ProgramFiles(x86)", "Microsoft VS Code/Code.exe"),
            ] if os.environ.get(var)
        ]
        executavel = next((str(p) for p in candidatos if p.is_file()), None)
    else:
        executavel = shutil.which("code")
    if not executavel:
        return "VS Code não encontrado. Instale-o ou use abrir projeto."
    # Não executa scripts do projeto nem desativa as proteções do editor.
    subprocess.Popen([executavel, "--new-window", str(pasta)], shell=False)
    return "Solicitação de abertura no VS Code enviada."


class Workspace:
    def __init__(self, caminho):
        self.banco = Path(caminho)

    def _conectar(self):
        self.banco.parent.mkdir(parents=True, exist_ok=True)
        conexao = sqlite3.connect(self.banco, timeout=3)
        try:
            conexao.execute("CREATE TABLE IF NOT EXISTS projetos (chave TEXT PRIMARY KEY, nome TEXT NOT NULL, caminho TEXT NOT NULL)")
            conexao.commit()
            return conexao
        except Exception:
            conexao.close()
            raise

    def cadastrar(self, nome, caminho):
        nome = nome.strip()
        chave = chave_projeto(nome)
        if not chave or len(nome) > 80 or any(c in nome for c in "\r\n\t"):
            raise ValueError("Informe um nome de projeto válido.")
        pasta = pasta_local(caminho)
        with closing(self._conectar()) as conexao, conexao:
            existente = conexao.execute("SELECT 1 FROM projetos WHERE chave=?", (chave,)).fetchone()
            if existente:
                return "Nome já cadastrado. Remova o cadastro anterior para alterar a pasta."
            conexao.execute("INSERT INTO projetos VALUES (?, ?, ?)", (chave, nome, str(pasta)))
        return f"Projeto cadastrado: {nome}."

    def listar(self):
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute("SELECT nome, caminho FROM projetos ORDER BY chave LIMIT 51").fetchall()
        if not linhas:
            return "Nenhum projeto cadastrado."
        return "\n".join(f"{nome} | {caminho}" for nome, caminho in linhas[:50]) + (
            "\nMais projetos disponíveis." if len(linhas) > 50 else "")

    def remover(self, nome):
        with closing(self._conectar()) as conexao, conexao:
            quantidade = conexao.execute("DELETE FROM projetos WHERE chave=?", (chave_projeto(nome),)).rowcount
        return "Cadastro removido. Nenhum arquivo foi apagado." if quantidade else "Projeto não cadastrado."

    def _localizar(self, nome):
        with closing(self._conectar()) as conexao:
            linha = conexao.execute("SELECT nome, caminho FROM projetos WHERE chave=?", (chave_projeto(nome),)).fetchone()
        if not linha:
            return None
        pasta = pasta_local(linha[1])
        if pasta != Path(linha[1]):
            raise ValueError("O destino da pasta mudou. Cadastre novamente.")
        return linha[0], pasta

    def analisar(self, nome):
        localizado = self._localizar(nome)
        if not localizado:
            return "Projeto não cadastrado."
        nome, pasta = localizado
        arquivos, linguagens, tecnologias, parcial = inspecionar(pasta)
        return (f"Projeto: {nome}\nArquivos considerados: {arquivos}\n"
                f"Linguagens por extensão: {', '.join(f'{k} ({v})' for k, v in linguagens.most_common()) or 'não identificadas'}\n"
                f"Tecnologias por marcadores: {', '.join(sorted(tecnologias)) or 'não identificadas'}\n"
                + ("Inspeção parcial: limite de profundidade/entradas ou acesso." if parcial else
                   "Inspeção concluída dentro dos limites definidos."))

    def abrir(self, nome):
        localizado = self._localizar(nome)
        return abrir_pasta(localizado[1]) if localizado else "Projeto não cadastrado."

    def editor(self, nome):
        localizado = self._localizar(nome)
        return abrir_editor(localizado[1]) if localizado else "Projeto não cadastrado."


def reconhecer_workspace(texto, normalizado):
    if normalizado in ("projetos", "meus projetos", "listar projetos"):
        return "projetos_listar", {}
    cadastro = re.fullmatch(r"(?:cadastrar|registrar) projeto\s+([^=]+)=(.+)", texto, re.I)
    if cadastro:
        return "projetos_cadastrar", {"nome": cadastro.group(1), "caminho": cadastro.group(2)}
    acao = re.fullmatch(r"(analisar|abrir|remover|editar) projeto\s+(.+)", texto, re.I)
    if acao:
        return "projetos_" + acao.group(1).casefold(), {"nome": acao.group(2).strip()}
    return None


def registrar_workspace(registro, workspace):
    for nome, funcao in {
        "projetos_listar": workspace.listar, "projetos_cadastrar": workspace.cadastrar,
        "projetos_remover": workspace.remover, "projetos_analisar": workspace.analisar,
        "projetos_abrir": workspace.abrir, "projetos_editar": workspace.editor,
    }.items():
        registro.registrar(nome, funcao)
