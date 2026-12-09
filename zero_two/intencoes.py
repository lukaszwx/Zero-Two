"""Reconhecimento determinístico, inspirado no módulo NLP da Akame."""
import re
import unicodedata


def normalizar(texto):
    texto = unicodedata.normalize("NFD", texto.casefold())
    return " ".join("".join(c for c in texto if not unicodedata.combining(c)).split())


def reconhecer(texto):
    texto = texto.strip()
    comando = normalizar(texto).rstrip("?!")
    fixos = {
        "oi": "saudar", "ola": "saudar", "bom dia": "saudar",
        "ajuda": "ajuda", "comandos": "ajuda", "quem e voce": "info",
        "info": "info", "ping": "ping", "que horas sao": "hora",
        "hora": "hora", "data": "data", "que dia e hoje": "data",
    }
    if comando in fixos:
        return fixos[comando], {}
    if re.match(r"^(calcule|calcular|calc)\s+", comando):
        return "calcular", {"expressao": texto.split(maxsplit=1)[1]}
    if re.match(r"^(pesquise|pesquisar|busque)\s+", comando):
        return "pesquisar", {"consulta": texto.split(maxsplit=1)[1]}
    if re.match(r"^(abra|abrir)\s+", comando):
        alvo = comando.split(maxsplit=1)[1]
        alvo = re.sub(r"^(o|a)\s+", "", alvo)
        return "abrir", {"alvo": alvo}
    return "desconhecida", {}
