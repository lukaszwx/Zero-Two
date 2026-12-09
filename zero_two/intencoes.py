"""Roteamento determinístico, sem inferir ações a partir de frases vagas."""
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
        "boa tarde": "saudar", "boa noite": "saudar",
        "ajuda": "ajuda", "comandos": "ajuda", "quem e voce": "info",
        "info": "info", "ping": "ping", "que horas sao": "hora",
        "hora": "hora", "data": "data", "que dia e hoje": "data",
        "listar memorias": "listar", "memorias": "listar",
        "limpar memoria": "limpar", "confirmar limpar memoria": "confirmar_limpar",
    }
    if comando in fixos:
        return fixos[comando], {}
    # Preserva texto e acentos dos argumentos; normaliza apenas chaves e atalhos.
    partes = texto.split(maxsplit=1)
    if len(partes) < 2:
        return "desconhecida", {}
    verbo, argumento = normalizar(partes[0]), partes[1].strip()
    if verbo in ("calcule", "calcular", "calc"):
        return "calcular", {"expressao": argumento}
    if verbo in ("pesquise", "pesquisar", "busque"):
        return "pesquisar", {"consulta": argumento}
    if verbo in ("abra", "abrir"):
        alvo = re.sub(r"^(o|a)\s+", "", normalizar(argumento))
        return "abrir", {"alvo": alvo}
    if verbo in ("lembre", "guarde") and "=" in argumento:
        chave, valor = argumento.split("=", 1)
        return "guardar", {"chave": normalizar(chave), "valor": valor.strip()}
    if verbo in ("lembrar", "recupere"):
        return "lembrar", {"chave": normalizar(argumento)}
    if verbo in ("esqueca", "esquecer"):
        return "esquecer", {"chave": normalizar(argumento)}
    if verbo == "ia":
        return "conversar", {"texto": argumento}
    return "desconhecida", {}
