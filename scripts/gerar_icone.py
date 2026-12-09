"""Gera um ICO original sem bibliotecas externas."""
from pathlib import Path
import struct
import math


def bitmap(tamanho):
    pixels = bytearray()
    mascara = bytearray()
    for y in range(tamanho - 1, -1, -1):
        linha = bytearray(((tamanho + 31) // 32) * 4)
        for x in range(tamanho):
            u, v = (x + 0.5) / tamanho, (y + 0.5) / tamanho
            distancia = math.hypot(u - 0.5, v - 0.5)
            if distancia > 0.48:
                cor = (0, 0, 0, 0)
                linha[x // 8] |= 128 >> (x % 8)
            elif distancia < 0.24 or (0.35 < distancia < 0.40 and not (u < 0.5 and v < 0.35)):
                cor = (154, 120, 242, 255)
            else:
                cor = (21, 16, 16, 255)
            pixels.extend(cor)
        mascara.extend(linha)
    cabecalho = struct.pack("<IiiHHIIiiII", 40, tamanho, tamanho * 2, 1, 32,
                           0, len(pixels), 0, 0, 0, 0)
    return cabecalho + pixels + mascara


def gerar(destino):
    tamanhos = [16, 32, 48, 64, 128, 256]
    imagens = [bitmap(tamanho) for tamanho in tamanhos]
    dados = bytearray(struct.pack("<HHH", 0, 1, len(tamanhos)))
    offset = 6 + 16 * len(tamanhos)
    for tamanho, imagem in zip(tamanhos, imagens):
        largura = tamanho if tamanho < 256 else 0
        dados.extend(struct.pack("<BBBBHHII", largura, largura, 0, 0, 1, 32, len(imagem), offset))
        offset += len(imagem)
    for imagem in imagens:
        dados.extend(imagem)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(dados)


if __name__ == "__main__":
    gerar(Path("zero_two/assets/zero_two.ico"))
