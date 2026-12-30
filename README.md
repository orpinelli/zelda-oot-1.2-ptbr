# Zelda: Ocarina of Time em português, para a versão 1.2

Leva a tradução de fã para português do Brasil de *The Legend of Zelda: Ocarina of Time*
(Nintendo 64), que foi feita para a versão americana 1.0, para a **versão americana 1.2**.

![Antes e depois](docs/img/antes-depois.png)

## Em que este projeto se baseia

A tradução **não é nossa**. Ela é o trabalho do grupo **Zelda 64 BR**, distribuído com o
**[Patcher64+ Tool](https://github.com/Admentus64/Patcher64Plus-Tool)**, que credita:

> Fserve (v1.8), Mex Maximus BR, Projeto BR e GhostlyDark

| O quê | Autoria |
|---|---|
| Diálogos, itens, menus e imagens em português | Zelda 64 BR (créditos acima) |
| Adaptação dos textos para os endereços da versão 1.2 | este projeto |
| Letras acentuadas que faltavam na fonte (Ã, Õ, Í, Ó, Ú) | este projeto |
| "TECLE START" na tela de título | este projeto |

O arquivo da tradução **não foi copiado para cá**: o script o baixa do repositório
original, na versão testada.

![Mapa em português](docs/img/mapa.png)

## Como montar

É preciso ter a sua própria cópia do jogo. **Este repositório não contém o jogo** e não
ajuda a obtê-lo.

| Arquivo compatível | |
|---|---|
| Versão | americana 1.2 (Rev 2), formato `.z64`, 33.554.432 bytes |
| MD5 | `57a9719ad547c516342e1a15d5c28c3d` |

Requisitos: Python 3.11 ou mais recente e um compilador C (`cc`, `gcc` ou `clang`).

```sh
python3 ferramentas/montar.py "Legend of Zelda, The - Ocarina of Time (USA) (Rev 2).z64"
```

O resultado fica em `build/`, com MD5 `08f60613cd33f41cefa24f03f723099b`.

## Como a adaptação foi feita

- A tradução só registra os bytes que mudam em relação à versão 1.0. Na 1.2, os textos estão
  deslocados; `adaptacao/falas.json` guarda esses deslocamentos, 71 bytes corrigidos nas
  emendas e o endereço de cada fala.
- As imagens ficam no mesmo lugar nas duas versões e são aplicadas diretamente.
- Cada arquivo alterado é recomprimido **no espaço que já ocupava**, então nada muda de lugar
  no cartucho. O início do jogo fica intacto, e a soma de verificação continua válida.

## Situação

Testado no ParaLLEl N64 do título até as primeiras cenas na Floresta Kokiri, sem travamentos.
**Ainda não foi testado até o fim**; pode haver algum texto com erro nas emendas.

Continuam em inglês: o logotipo, o aviso de "sem controle" e alguns detalhes, como os créditos.

## Contribuições

O repositório é público para leitura. Sugestões podem ser enviadas por *pull request*, a
partir de um *fork*; só entram no projeto depois de aprovadas pelo dono do repositório.

## Avisos

Projeto de fã, gratuito e sem fins lucrativos, sem ligação com a Nintendo. *The Legend of
Zelda* é marca da Nintendo. As capturas servem apenas para mostrar o que foi alterado.

Código feito com a ajuda do Claude, da Anthropic.
