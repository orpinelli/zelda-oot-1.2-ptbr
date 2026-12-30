"""Desenha as letras acentuadas que faltam na fonte do jogo (Ã, Õ, Í, Ó, Ú e minúsculas)."""
import struct

FONTE = 0x8ED000
CODIGO = (0xA87000, 0xB8ADA0)
AGUDO = ((0, ((0, 9), (1, 15), (2, 9))), (1, ((-1, 15), (0, 15), (1, 9))))
TIL = ((0, ((-2, 9), (-1, 15), (0, 10), (1, 2), (2, 13))),
       (1, ((-3, 10), (-2, 5), (-1, 2), (0, 9), (1, 15), (2, 8))))
# (letra de destino, letra de base, acento, primeira linha do acento)
LETRAS = ((0x83, 0x83, TIL, 0), (0x89, 0x89, AGUDO, 0), (0x8B, 0x8B, TIL, 0),
          (0x8C, 0x8B, AGUDO, 0), (0x8E, 0x8E, AGUDO, 0),
          (0x93, 0x93, TIL, 2), (0x99, 0x99, AGUDO, 2), (0x9B, 0x9B, TIL, 2),
          (0x9C, 0x9B, AGUDO, 2), (0x9E, 0x9E, AGUDO, 2))


def posicao(letra):
    return letra - 0x20 if letra < 0x7F else 0x5F + letra - 0x7F


def le(v, letra):
    b = FONTE + posicao(letra) * 128
    return [[v[b + y * 8 + x // 2] >> 4 if x % 2 == 0 else v[b + y * 8 + x // 2] & 15
             for x in range(16)] for y in range(16)]


def grava(v, letra, g):
    b = FONTE + posicao(letra) * 128
    for y in range(16):
        for x in range(0, 16, 2):
            v[b + y * 8 + x // 2] = g[y][x] << 4 | g[y][x + 1]


def larguras(original):
    """Endereço da tabela com a largura de cada letra."""
    def f(p):
        return struct.unpack_from('>f', original, p)[0]
    for p in range(CODIGO[0], CODIGO[1] - 400, 4):
        if f(p) == 8 and f(p + 4) == 8 and all(2 <= f(p + 4 * j) <= 18 for j in range(0x80)):
            return p
    raise ValueError('tabela de larguras não encontrada')


def desenha(v, original):
    bases = {base: le(v, base) for _, base, _, _ in LETRAS}
    for destino, base, acento, cima in LETRAS:
        g = [linha[:] for linha in bases[base]]
        for y in range(cima + 2):
            g[y] = [0] * 16
        colunas = [x for linha in g for x in range(16) if linha[x] > 4]
        centro = 1 if destino == 0x99 else (min(colunas) + max(colunas)) / 2
        x0 = round(centro + 0.1) if acento is TIL else round(centro)
        for dy, pontos in acento:
            for dx, tom in pontos:
                if 0 <= x0 + dx < 16:
                    linha = g[cima + dy]
                    linha[x0 + dx] = max(linha[x0 + dx], tom)
        grava(v, destino, g)
    w = larguras(original)
    for destino, base in ((0x8C, 0x8B), (0x9C, 0x9B)):
        a, b = w + 4 * posicao(destino), w + 4 * posicao(base)
        v[a:a + 4] = original[b:b + 4]
