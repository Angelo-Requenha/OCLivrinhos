"""Ordem das paginas na folha (imposicao).

A folha horizontal e dividida em uma grade de 4 colunas x 2 linhas = 8 partes
por lado. Cada celula fisica e descrita por:

    (linha, coluna, pagina_na_frente, pagina_atras)

Paginas numeradas a partir de 1. Linha 0 = topo, coluna 0 = esquerda,
sempre vistas pela frente da folha.
"""

COLS, LINHAS = 4, 2
POR_LADO = COLS * LINHAS      # 8 paginas por lado
POR_FOLHA = POR_LADO * 2      # 16 paginas por folha

Celula = tuple[int, int, int, int]


def celulas_corte(folha: int) -> list[Celula]:
    """8 folhinhas soltas: frente impar, verso par. Continua de folha em folha."""
    celulas = []
    for i in range(POR_LADO):
        folhinha = folha * POR_LADO + i
        celulas.append((i // COLS, i % COLS, 2 * folhinha + 1, 2 * folhinha + 2))
    return celulas


def celulas_dobra(folha: int, total: int) -> list[Celula]:
    """4 bifolios por folha; todas as folhas formam um unico livro encaixado.

    O bifolio k (0 = mais externo) leva por fora (total-2k | 1+2k)
    e por dentro (2+2k | total-1-2k).
    """
    celulas = []
    for j in range(4):
        k = folha * 4 + j
        linha, col = j // 2, 2 * (j % 2)
        celulas.append((linha, col, total - 2 * k, total - 1 - 2 * k))
        celulas.append((linha, col + 1, 1 + 2 * k, 2 + 2 * k))
    return celulas


def posicao_verso(linha: int, col: int, borda: str) -> tuple[int, int, bool]:
    """Onde a pagina de tras aparece no verso e se precisa girar 180 graus."""
    if borda == "curta":
        return linha, COLS - 1 - col, False
    # borda longa: a impressora vira o verso de cabeca para baixo; compensamos
    return LINHAS - 1 - linha, col, True


def celulas_da_folha(modo: str, folha: int, total: int) -> list[Celula]:
    return celulas_corte(folha) if modo == "corte" else celulas_dobra(folha, total)
