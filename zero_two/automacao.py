"""Rotinas locais declarativas: nenhuma execução de shell ou de texto de IA."""
from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3
import unicodedata

PERMITIDAS = frozenset({
    "abrir", "projetos_abrir", "projetos_editar", "projetos_analisar",
    "tarefas_listar", "projetos_listar", "temporizador_iniciar",
    "cronometro_iniciar", "sistema",
})
ALVOS = frozenset({"google", "github", "youtube", "spotify", "calculadora", "bloco de notas"})


def chave_rotina(nome):
    texto = unicodedata.normalize("NFD", nome.strip().casefold())
    return " ".join("".join(c for c in texto if not unicodedata.combining(c)).split())


def validar_passos(passos, reconhecer):
    if not isinstance(passos, list) or not 1 <= len(passos) <= 6:
        raise ValueError("Uma rotina aceita de 1 a 6 ações.")
    resultado = []
    for passo in passos:
        if not isinstance(passo, str) or not passo.strip() or len(passo) > 300:
            raise ValueError("Ação inválida ou longa demais.")
        intencao, argumentos = reconhecer(passo)
        if intencao not in PERMITIDAS:
            raise ValueError(f"Ação não permitida em rotinas: {passo}")
        if intencao == "abrir" and argumentos["alvo"] not in ALVOS:
            raise ValueError("Use somente atalhos conhecidos, sem aproximações.")
        if intencao == "temporizador_iniciar" and not 1 <= argumentos["segundos"] <= 86400:
            raise ValueError("Duração inválida: use 1 segundo a 24 horas.")
        if intencao.startswith("projetos_") and "nome" in argumentos and not argumentos["nome"].strip():
            raise ValueError("Informe um projeto cadastrado.")
        resultado.append((passo, intencao, argumentos))
    for unica in ("temporizador_iniciar", "cronometro_iniciar"):
        if sum(intencao == unica for _, intencao, _ in resultado) > 1:
            raise ValueError("A rotina só pode iniciar cada relógio uma vez.")
    return resultado


class Rotinas:
    def __init__(self, caminho, reconhecer):
        self.caminho = Path(caminho)
        self.reconhecer = reconhecer

    def _conectar(self):
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        conexao = sqlite3.connect(self.caminho, timeout=3)
        try:
            conexao.execute("CREATE TABLE IF NOT EXISTS rotinas (chave TEXT PRIMARY KEY, nome TEXT NOT NULL, passos TEXT NOT NULL)")
            conexao.commit()
            return conexao
        except Exception:
            conexao.close()
            raise

    def cadastrar(self, nome, sequencia):
        nome = nome.strip()
        chave = chave_rotina(nome)
        if not chave or len(nome) > 80 or any(c in nome for c in "\r\n\t"):
            raise ValueError("Nome de rotina inválido.")
        passos = [passo.strip() for passo in sequencia.split("|")]
        validar_passos(passos, self.reconhecer)
        with closing(self._conectar()) as conexao, conexao:
            cursor = conexao.execute("INSERT OR IGNORE INTO rotinas VALUES (?, ?, ?)",
                                     (chave, nome, json.dumps(passos, ensure_ascii=False)))
            if not cursor.rowcount:
                return "Rotina já cadastrada. Remova a anterior para alterar."
        return f"Rotina cadastrada: {nome}. Nenhuma ação foi executada."

    def listar(self):
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute("SELECT nome FROM rotinas ORDER BY chave LIMIT 51").fetchall()
        return ("\n".join(linha[0] for linha in linhas[:50]) +
                ("\nMais rotinas disponíveis." if len(linhas) > 50 else "")) if linhas else "Nenhuma rotina cadastrada."

    def obter(self, nome):
        with closing(self._conectar()) as conexao:
            linha = conexao.execute("SELECT nome, passos FROM rotinas WHERE chave=?", (chave_rotina(nome),)).fetchone()
        if not linha:
            return None
        return linha[0], validar_passos(json.loads(linha[1]), self.reconhecer)

    def remover(self, nome):
        with closing(self._conectar()) as conexao, conexao:
            quantidade = conexao.execute("DELETE FROM rotinas WHERE chave=?", (chave_rotina(nome),)).rowcount
        return "Rotina removida. Nenhuma ação foi executada." if quantidade else "Rotina não cadastrada."


def reconhecer_automacao(texto, normalizado):
    fixos = {
        "rotinas": "rotinas_listar", "minhas rotinas": "rotinas_listar",
        "listar rotinas": "rotinas_listar", "confirmar rotina": "rotina_confirmar",
    }
    if normalizado in fixos:
        return fixos[normalizado], {}
    cadastro = re.fullmatch(r"(?:criar|cadastrar) rotina\s+([^=]+)=(.+)", texto, re.I)
    if cadastro:
        return "rotinas_cadastrar", {"nome": cadastro.group(1), "sequencia": cadastro.group(2)}
    acao = re.fullmatch(r"(executar|ver|remover) rotina\s+(.+)", texto, re.I)
    if acao:
        return "rotinas_" + acao.group(1).casefold(), {"nome": acao.group(2).strip()}
    sessao = re.fullmatch(r"(?:sessao de (estudo|desenvolvimento)|foco)(?: de)? ([0-9]{1,4}) minutos?", normalizado)
    if sessao:
        tipo, minutos = sessao.groups()
        return "rotina_sessao", {"tipo": tipo or "foco", "minutos": int(minutos)}
    return None


def descrever(nome, passos):
    return nome + "\n" + "\n".join(f"{i}. {passo}" for i, (passo, _, _) in enumerate(passos, 1))


def executar_passos(passos, registro, workspace, tempo):
    # Validação de pré-requisitos antes de causar efeitos externos.
    for _, intencao, argumentos in passos:
        if intencao.startswith("projetos_") and "nome" in argumentos:
            if workspace._localizar(argumentos["nome"]) is None:
                return "Rotina não iniciada: projeto não cadastrado."
        if registro.obter(intencao) is None:
            return "Rotina não iniciada: habilidade indisponível."
    with tempo.trava:
        if any(i == "temporizador_iniciar" for _, i, _ in passos) and tempo.prazo is not None:
            return "Rotina não iniciada: já existe um temporizador."
        if any(i == "cronometro_iniciar" for _, i, _ in passos) and tempo.inicio is not None:
            return "Rotina não iniciada: cronômetro já em execução."
    respostas = []
    for numero, (passo, intencao, argumentos) in enumerate(passos, 1):
        try:
            resposta = registro.obter(intencao).executar(**argumentos)
        except (ValueError, TypeError, OSError, RuntimeError, sqlite3.Error):
            respostas.append(f"{numero}. {passo}: falha; sequência interrompida.")
            break
        respostas.append(f"{numero}. {passo}\n{resposta}")
        # Aberturas externas podem falhar sem lançar exceção; não prossiga nesses casos.
        if intencao in {"abrir", "projetos_abrir", "projetos_editar", "temporizador_iniciar", "cronometro_iniciar"}:
            prefixos = ("Solicitação", "Aplicativo solicitado:", "Temporizador iniciado:", "Cronômetro iniciado.")
            if not resposta.startswith(prefixos):
                respostas.append("Sequência interrompida após ação indisponível.")
                break
    return "Relatório da rotina (ações anteriores não são revertidas):\n" + "\n".join(respostas)
