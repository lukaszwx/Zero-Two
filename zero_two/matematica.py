"""Calculadora AST da Zero Two, com limites de recursos."""
import ast
import math
import operator
import re

OPERADORES = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
}
LIMITE = 10 ** 100


def calcular(expressao):
    if not isinstance(expressao, str) or len(expressao) > 200:
        raise ValueError("Expressão longa demais.")
    expressao = expressao.strip().replace(",", ".")
    # Mantém o fatorial simples da versão Discord.
    expressao = re.sub(r"(?<![\w.])(\d+)(?![\w.])!", r"fact(\1)", expressao)
    arvore = ast.parse(expressao, mode="eval")
    if sum(1 for _ in ast.walk(arvore)) > 100:
        raise ValueError("Expressão complexa demais.")

    def limitar(valor):
        if type(valor) not in (int, float) or abs(valor) > LIMITE or not math.isfinite(valor):
            raise ValueError("Resultado fora do limite.")
        return valor

    def avaliar(no):
        if isinstance(no, ast.Constant) and type(no.value) in (int, float):
            return limitar(no.value)
        if isinstance(no, ast.UnaryOp) and type(no.op) in (ast.UAdd, ast.USub):
            valor = avaliar(no.operand)
            return limitar(-valor if isinstance(no.op, ast.USub) else valor)
        if isinstance(no, ast.BinOp) and type(no.op) in OPERADORES:
            a, b = avaliar(no.left), avaliar(no.right)
            if isinstance(no.op, ast.Pow) and abs(b) > 100:
                raise ValueError("Expoente fora do limite.")
            return limitar(OPERADORES[type(no.op)](a, b))
        if (isinstance(no, ast.Call) and isinstance(no.func, ast.Name)
                and no.func.id == "fact" and len(no.args) == 1 and not no.keywords):
            n = avaliar(no.args[0])
            if type(n) is not int or not 0 <= n <= 69:
                raise ValueError("Fatorial exige inteiro de 0 a 69.")
            return limitar(math.factorial(n))
        raise ValueError("Operação não permitida.")

    return avaliar(arvore.body)
