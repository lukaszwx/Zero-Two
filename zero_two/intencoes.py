"""Compreensão por regras: frases naturais, argumentos preservados e sugestões."""
import re
import unicodedata
from .utilidades import reconhecer_utilidade
from .workspace import reconhecer_workspace
from .automacao import reconhecer_automacao
from .contexto import reconhecer_contexto


def normalizar(texto):
    texto = unicodedata.normalize("NFD", texto.casefold())
    return " ".join("".join(c for c in texto if not unicodedata.combining(c)).split())


FIXOS = {
    "oi": "saudar", "ola": "saudar", "bom dia": "saudar",
    "boa tarde": "saudar", "boa noite": "saudar",
    "ajuda": "ajuda", "comandos": "ajuda", "o que voce consegue fazer": "ajuda",
    "quais sao suas habilidades": "ajuda", "quem e voce": "info",
    "info": "info", "ping": "ping", "que horas sao": "hora",
    "hora": "hora", "qual e a hora": "hora", "me diga as horas": "hora",
    "qual o horario agora": "hora", "data": "data", "que dia e hoje": "data",
    "qual e a data de hoje": "data", "qual a data de hoje": "data",
    "listar memorias": "listar", "memorias": "listar",
    "o que voce lembra": "listar", "mostre minhas notas": "listar",
    "limpar memoria": "limpar", "confirmar limpar memoria": "confirmar_limpar",
    "confirmar atalho": "confirmar_atalho", "cancelar": "cancelar",
}

# Remove apenas fórmulas de cortesia no início. Não procura verbos no meio
# de frases, evitando interpretar citações e negações como ordens.
PREFIXO = re.compile(r"^(?:zero\s+two\s*[, :]\s*|por\s+favor\s*[, :]?\s+)", re.I)
PEDIDO = re.compile(r"^(?:voc[eê]\s+pode|pode|poderia|quero\s+que\s+voc[eê])\s+", re.I)
ALVOS = {"google", "github", "youtube", "spotify", "calculadora", "bloco de notas"}


def reconhecer(texto):
    texto = texto.strip()
    # Limita prefixos para manter o reconhecimento previsível.
    for _ in range(3):
        novo = PREFIXO.sub("", texto, count=1)
        if novo == texto:
            break
        texto = novo
    comando = normalizar(texto).rstrip("?!.")
    if comando in FIXOS:
        return FIXOS[comando], {}

    texto = PEDIDO.sub("", texto, count=1)
    comando = normalizar(texto).rstrip("?!.")
    if comando in FIXOS:
        return FIXOS[comando], {}

    contexto = reconhecer_contexto(texto, comando)
    if contexto is not None:
        return contexto

    utilidade = reconhecer_utilidade(texto, comando)
    if utilidade is not None:
        return utilidade

    workspace = reconhecer_workspace(texto, comando)
    if workspace is not None:
        return workspace

    automacao = reconhecer_automacao(texto, comando)
    if automacao is not None:
        return automacao

    # O argumento bruto não perde acentos, caixa, pontuação ou espaços.
    partes = texto.split(maxsplit=1)
    if len(partes) < 2:
        return "desconhecida", {}
    verbo, argumento = normalizar(partes[0]), partes[1].strip()

    if verbo in ("calcule", "calcular", "calc"):
        return "calcular", {"expressao": argumento}
    natural = re.fullmatch(r"(?:quanto\s+[eé]|quanto\s+d[aá]|qual\s+[eé]\s+o\s+resultado\s+de)\s+(.+?)\s*\??", texto, re.I)
    if natural:
        # Não converte linguagem arbitrária em código; só a AST autorizada calcula.
        return "calcular", {"expressao": natural.group(1)}
    if verbo in ("pesquise", "pesquisar", "busque", "buscar", "procure", "procurar"):
        consulta = re.sub(r"^(?:na\s+internet\s+|no\s+google\s+)?(?:sobre\s+)?", "", argumento, count=1, flags=re.I)
        return "pesquisar", {"consulta": consulta}
    if verbo in ("abra", "abrir", "inicie", "iniciar"):
        alvo = re.sub(r"^(?:o|a|site|aplicativo)\s+", "", normalizar(argumento))
        alvo = re.sub(r"^(?:do|da|o|a)\s+", "", alvo).rstrip("?!.")
        return "abrir", {"alvo": alvo}
    if verbo in ("lembre", "guarde") and "=" in argumento:
        chave, valor = argumento.split("=", 1)
        return "guardar", {"chave": normalizar(chave), "valor": valor.strip()}
    nota = re.fullmatch(r"(?:anote|guarde|lembre)(?:\s+que)?\s+(.+?)\s+[eé]\s+(.+)", texto, re.I)
    if nota:
        return "guardar", {"chave": normalizar(nota.group(1)), "valor": nota.group(2).strip()}
    if verbo in ("lembrar", "recupere"):
        return "lembrar", {"chave": normalizar(argumento)}
    consulta = re.fullmatch(r"(?:o\s+que\s+voc[eê]\s+lembra\s+sobre|qual\s+[eé]\s+a\s+nota\s+de)\s+(.+?)\s*\??", texto, re.I)
    if consulta:
        return "lembrar", {"chave": normalizar(consulta.group(1))}
    if verbo in ("esqueca", "esquecer"):
        return "esquecer", {"chave": normalizar(argumento)}
    if verbo == "ia":
        return "conversar", {"texto": argumento}
    return "desconhecida", {}
