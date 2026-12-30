#!/usr/bin/env python3
"""Monta o Zelda: Ocarina of Time (versão 1.2) em português a partir da SUA cópia do jogo.

    python3 ferramentas/montar.py "Legend of Zelda, The - Ocarina of Time (USA) (Rev 2).z64"

1. confere se o arquivo é a versão americana 1.2;
2. baixa a tradução Zelda 64 BR (feita para a versão 1.0), na versão testada;
3. leva as falas para os endereços da 1.2, com os dados de adaptacao/falas.json;
4. completa as letras acentuadas (fonte.py) e recomprime o que mudou (yaz0.c);
5. salva o resultado em build/.
"""
import hashlib
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fonte

RAIZ = Path(__file__).resolve().parent.parent
PPF_URL = ('https://raw.githubusercontent.com/Admentus64/Patcher64Plus-Tool/'
           '848109a4ffe727acfaf00f617507a4b3379c3841/'
           'Files/Games/Ocarina%20of%20Time/Languages/pt-BR.ppf')
PPF_SHA1 = 'ede031d29b52e12f63d7fe6b01442845cfd84791'
SHA1_ORIGINAL = '41b3bdc48d98c48529219919015a1af22f5057c2'
MD5_FINAL = '08f60613cd33f41cefa24f03f723099b'

ARQUIVOS = 0x7960                       # lista de arquivos do cartucho (1.2)
FALAS, FIM_FALAS = 0x92D000, 0x9650E0
CODIGO, FIM_CODIGO = 0xA87000, 0xB8ADA0
TABELA_10, TABELA_12 = 0xB849EC, 0xB84A5C
APERTE = bytes.fromhex('babcafbdbdbdbeabbcbe')   # "PRESSSTART" na tela de título
TECLE = bytes.fromhex('beafadb6af')              # "TECLE"


def yaz0_abre(d):
    n = struct.unpack_from('>I', d, 4)[0]
    o = bytearray()
    p = 16
    while len(o) < n:
        c = d[p]
        p += 1
        for b in range(8):
            if len(o) >= n:
                break
            if c & (0x80 >> b):
                o.append(d[p])
                p += 1
                continue
            x = d[p] << 8 | d[p + 1]
            p += 2
            volta, tam = (x & 0xFFF) + 1, x >> 12
            if tam:
                tam += 2
            else:
                tam = d[p] + 0x12
                p += 1
            for _ in range(tam):
                o.append(o[-volta])
    return bytes(o)


def lista_arquivos(rom):
    r = []
    p = ARQUIVOS
    while True:
        a = struct.unpack_from('>4I', rom, p)
        p += 16
        if a[0] == a[1] == 0 and len(r) > 2:
            return r
        r.append(a)


def le_ppf(b):
    """Lista de (endereço, bytes) de um arquivo PPF 3.0."""
    if b[:5] != b'PPF30':
        sys.exit('Arquivo de tradução inválido.')
    p = 60 + (1024 if b[57] else 0)
    r = []
    while p < len(b) and b[p:p + 18] != b'@BEGIN_FILE_ID.DIZ':
        n = b[p + 8]
        r.append((struct.unpack_from('<Q', b, p)[0], b[p + 9:p + 9 + n]))
        p += 9 + n * (2 if b[58] else 1)
    return r


def baixa():
    arquivo = RAIZ / 'build' / 'pt-BR.ppf'
    if not arquivo.exists():
        arquivo.parent.mkdir(exist_ok=True)
        with urllib.request.urlopen(PPF_URL) as r:
            arquivo.write_bytes(r.read())
    dados = arquivo.read_bytes()
    if hashlib.sha1(dados).hexdigest() != PPF_SHA1:
        sys.exit(f'O arquivo {arquivo} não é o esperado; apague-o e tente de novo.')
    return dados


def monta_falas(original, patch, adapt):
    """Falas em português: bytes da tradução e, onde ela não mexe, os da 1.2 deslocados."""
    novo = {}
    for o, d in patch:
        for j, x in enumerate(d):
            novo[o + j] = x
    r = bytearray(adapt['tamanho'])
    trechos = adapt['deslocamentos'] + [[len(r), 0]]
    for (ini, desl), (fim, _) in zip(trechos, trechos[1:]):
        for i in range(ini, fim):
            r[i] = novo.get(FALAS + i, original[FALAS + i - desl])
    for ini, dados in adapt['correcoes']:
        r[ini:ini + len(dados)] = bytes(dados)
    return r, novo


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    original_rom = Path(sys.argv[1]).read_bytes()
    if hashlib.sha1(original_rom).hexdigest() != SHA1_ORIGINAL:
        sys.exit('Esta não é a versão americana 1.2 em formato .z64.')
    compilador = shutil.which('cc') or shutil.which('gcc') or shutil.which('clang')
    if not compilador:
        sys.exit('É preciso ter um compilador C (cc, gcc ou clang).')
    patch = le_ppf(baixa())
    adapt = json.loads((RAIZ / 'adaptacao/falas.json').read_text('utf-8'))
    rom = bytearray(original_rom)
    arquivos = lista_arquivos(rom)

    v = bytearray(0x4000000)            # jogo descomprimido
    for a, b, c, d in arquivos:
        if c != 0xFFFFFFFF and b != a:
            v[a:b] = yaz0_abre(rom[c:d]) if d else rom[c:c + b - a]
    original = bytes(v)

    # imagens e demais dados ficam no mesmo lugar nas duas versões
    for o, d in patch:
        if not (FALAS <= o < 0x966000 or CODIGO <= o < FIM_CODIGO):
            v[o:o + len(d)] = d
    # falas e tabela de endereços
    falas, novo = monta_falas(original, patch, adapt)
    v[FALAS:FIM_FALAS] = falas[:FIM_FALAS - FALAS]
    endereco = 0
    for k, passo in enumerate(adapt['enderecos']):
        endereco += passo
        tipo = novo.get(TABELA_10 + 8 * k + 2)
        if tipo is not None:
            v[TABELA_12 + 8 * k + 2] = tipo
        struct.pack_into('>I', v, TABELA_12 + 8 * k + 4, 0x07000000 | endereco)
    fonte.desenha(v, original)
    titulo = original.find(APERTE, FIM_CODIGO)
    v[titulo:titulo + len(TECLE)] = TECLE

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        subprocess.run([compilador, '-O2', '-o', str(tmp / 'yaz0'),
                        str(RAIZ / 'ferramentas/yaz0.c')], check=True)

        def comprime(dados):
            (tmp / 'x').write_bytes(dados)
            subprocess.run([str(tmp / 'yaz0'), str(tmp / 'x'), str(tmp / 'y')],
                           check=True, stdout=subprocess.DEVNULL)
            return (tmp / 'y').read_bytes()

        for a, b, c, d in arquivos:
            if c == 0xFFFFFFFF or v[a:b] == original[a:b]:
                continue
            if not d:
                rom[c:c + b - a] = v[a:b]
                continue
            y = comprime(v[a:b])
            limite = 0
            while len(y) > d - c and limite < 6:
                # dois letreiros passam do tamanho por poucos bytes: limpa só os
                # pontos quase transparentes, que não aparecem na tela
                limite += 1
                for o, dados in patch:
                    if a <= o < b:
                        for j in range(o, o + len(dados)):
                            if v[j] & 15 <= limite:
                                v[j] = 0
                y = comprime(v[a:b])
            if len(y) > d - c or yaz0_abre(y) != v[a:b]:
                sys.exit(f'O arquivo em {a:#x} não coube no espaço original.')
            rom[c:d] = y.ljust(d - c, b'\0')

    destino = RAIZ / 'build' / 'Legend of Zelda, The - Ocarina of Time (PT-BR).z64'
    destino.write_bytes(rom)
    md5 = hashlib.md5(rom).hexdigest()
    print(destino, md5, 'confere' if md5 == MD5_FINAL else 'DIFERENTE do esperado', sep='\n')


if __name__ == '__main__':
    main()
