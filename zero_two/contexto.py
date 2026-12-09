"""Contexto explícito de sessão e recuperação lexical de informações locais."""
from contextlib import closing
from dataclasses import dataclass, field
import re
import unicodedata
from time import monotonic

DURACAO = 30 * 60
MAX_REFERENCIAS = 5


def normalizar(texto):
    texto = unicodedata.normalize("NFD", texto.casefold())
    return " ".join("".join(c for c in texto if not unicodedata.combining(c)).split())


@dataclass
class Contexto:
    relogio: object = monotonic
    projeto: str = ""
    caminho: object = None
    recentes: list = field(default_factory=list)
    validade: float = 0

    def verificar(self):
        if self.validade and self.relogio() >= self.validade:
            self.limpar()

    def selecionar(self, nome, caminho=None):
        self.verificar()
        chave = normalizar(nome)
        self.recentes = [item for item in self.recentes if normalizar(item) != chave]
        self.recentes.insert(0, nome)
        del self.recentes[MAX_REFERENCIAS:]
        self.projeto = nome
        self.caminho = caminho
        self.validade = self.relogio() + DURACAO

    def remover(self, nome):
        self.verificar()
        chave = normalizar(nome)
        self.recentes = [item for item in self.recentes if normalizar(item) != chave]
        if normalizar(self.projeto) == chave:
            self.projeto = ""
            self.caminho = None

    def limpar(self):
        self.projeto = ""
        self.caminho = None
        self.recentes.clear()
        self.validade = 0

    def descrever(self):
        self.verificar()
        return ("Projeto atual: " + (self.projeto or "nenhum") +
                "\nProjetos recentes: " + (", ".join(self.recentes) or "nenhum") +
                "\nContexto temporário; não é gravado em disco.")


def reconhecer_contexto(texto, normalizado):
    fixos = {
        "contexto": "contexto_ver", "contexto atual": "contexto_ver",
        "projeto atual": "contexto_ver", "limpar contexto": "contexto_limpar",
        "sugestoes": "contexto_sugerir", "o que posso fazer agora": "contexto_sugerir",
        "analisar projeto atual": "contexto_analisar", "analisar esse projeto": "contexto_analisar",
        "analise esse projeto": "contexto_analisar", "analise o projeto": "contexto_analisar",
        "abrir projeto atual": "contexto_abrir", "abra esse projeto": "contexto_abrir",
        "abrir esse projeto": "contexto_abrir", "editar projeto atual": "contexto_editar",
        "editar esse projeto": "contexto_editar", "abra no vscode": "contexto_editar",
    }
    if normalizado in fixos:
        return fixos[normalizado], {}
    escolha = re.fullmatch(r"(?:selecionar|selecionar o|trabalhar no|focar no) projeto\s+(.+)", texto, re.I)
    if escolha:
        return "contexto_selecionar", {"nome": escolha.group(1).strip()}
    busca = re.fullmatch(r"(?:buscar|encontrar|procurar) (?:nas notas|na mem[oó]ria|informa[cç][oõ]es locais)(?: sobre)?\s+(.+)", texto, re.I)
    if busca:
        return "contexto_buscar", {"consulta": busca.group(1).strip()}
    return None


def buscar_local(consulta, memoria, tarefas, workspace):
    """Busca literal em chaves, notas, tarefas e nomes de projeto, sem ler arquivos."""
    termos = normalizar(consulta).split()
    if not termos or len(termos) > 12 or len(consulta) > 120:
        return "Informe uma busca de até 120 caracteres e 12 palavras."
    fontes = [
        (memoria, "SELECT chave, valor FROM notas ORDER BY chave LIMIT 501", "Nota"),
        (tarefas, "SELECT CAST(id AS TEXT), titulo FROM tarefas ORDER BY id LIMIT 501", "Tarefa"),
        (workspace, "SELECT nome, nome FROM projetos ORDER BY chave LIMIT 501", "Projeto"),
    ]
    encontrados = []
    parcial = False
    for fonte, sql, tipo in fontes:
        with closing(fonte._conectar()) as conexao:
            linhas = conexao.execute(sql).fetchall()
        parcial = parcial or len(linhas) > 500
        for chave, valor in linhas[:500]:
            titulo = normalizar(chave)
            corpo = normalizar(valor)
            combinado = titulo + " " + corpo
            if all(termo in combinado for termo in termos):
                pontos = sum(3 if termo in titulo else 1 for termo in termos)
                encontrados.append((pontos, tipo, chave, valor))
    encontrados.sort(key=lambda item: (-item[0], item[1], item[2]))
    if not encontrados:
        resposta = "Nenhuma informação local correspondente."
    else:
        resposta = "\n".join(f"{tipo} [{chave}]: {valor[:180]}" for _, tipo, chave, valor in encontrados[:10])
        if len(encontrados) > 10:
            resposta += "\nMostrando 10 resultados."
    if parcial:
        resposta += "\nBusca parcial: até 500 registros por categoria."
    return resposta
