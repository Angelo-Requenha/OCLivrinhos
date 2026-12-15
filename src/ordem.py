"""Ordem das paginas na folha (imposicao).

Cada modo divide a folha numa grade de celulas iguais:

    corte / dobra / dobra_pares -> folha deitada (paisagem), 4 colunas x 2 linhas = 8 por lado
    dobra_dupla   -> folha em pe (retrato),   2 colunas x 2 linhas = 4 por lado

Cada celula fisica e descrita por:

    (linha, coluna, pagina_na_frente, pagina_atras, invertida)

Paginas numeradas a partir de 1. Linha 0 = topo, coluna 0 = esquerda,
sempre vistas pela frente da folha. 'invertida' = a pagina e impressa de
cabeca para baixo nos dois lados (a dobra a desvira).
"""

from dataclasses import dataclass

Celula = tuple[int, int, int, int, bool]


@dataclass(frozen=True)
class Layout:
    cols: int
    linhas: int
    retrato: bool       # folha em pe (True) ou deitada (False)
    unidade: int = 0    # o livro e completado ate multiplo disto (0 = folha inteira)

    @property
    def por_lado(self) -> int:
        return self.cols * self.linhas

    @property
    def por_folha(self) -> int:
        return self.por_lado * 2

    @property
    def bloco(self) -> int:
        return self.unidade or self.por_folha


LAYOUTS = {
    "corte": Layout(4, 2, retrato=False),
    "dobra": Layout(4, 2, retrato=False),
    "dobra_dupla": Layout(2, 2, retrato=True),
    "dobra_pares": Layout(4, 2, retrato=False, unidade=4),
}


def layout_do_modo(modo: str) -> Layout:
    return LAYOUTS[modo]


def celulas_corte(folha: int) -> list[Celula]:
    """8 folhinhas soltas: frente impar, verso par. Continua de folha em folha."""
    lay = LAYOUTS["corte"]
    celulas = []
    for i in range(lay.por_lado):
        folhinha = folha * lay.por_lado + i
        celulas.append((i // lay.cols, i % lay.cols, 2 * folhinha + 1, 2 * folhinha + 2, False))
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
        celulas.append((linha, col, total - 2 * k, total - 1 - 2 * k, False))
        celulas.append((linha, col + 1, 1 + 2 * k, 2 + 2 * k, False))
    return celulas


def celulas_dobra_pares(folha: int, total: int) -> list[Celula]:
    """4 bifolios por folha, cada um dobrado sozinho e depois empilhado.

    O bifolio b leva 4 paginas seguidas: por fora (4b+4 | 4b+1) e por
    dentro (4b+2 | 4b+3). Bifolios alem do fim do livro ficam vazios
    (retangulos que podem ser descartados).
    """
    celulas = []
    for j in range(4):
        b = folha * 4 + j
        if 4 * b >= total:
            break
        linha, col = j // 2, 2 * (j % 2)
        celulas.append((linha, col, 4 * b + 4, 4 * b + 3, False))
        celulas.append((linha, col + 1, 4 * b + 1, 4 * b + 2, False))
    return celulas


def celulas_dobra_dupla(folha: int, total: int) -> list[Celula]:
    """Folha em pe dobrada 2 vezes, sempre de cima para baixo, na direcao de quem dobra.

    A FRENTE da folha e o lado virado para quem dobra, que fica por DENTRO
    do livrinho. Dobra 1 = linha horizontal do meio (vira o topo, que e
    cortado); dobra 2 = linha vertical do meio (lombada).

    Cada folha vira 2 bifolios encaixados: a metade de baixo e o bifolio
    2f (por fora) e a de cima o 2f+1 (por dentro, impresso invertido).
    Folhas seguintes entram no meio da anterior. Com 8 paginas:

        frente (vista de frente)        verso (visto por tras)
          3(inv) | 6(inv)                 5(inv) | 4(inv)
          2      | 7                      8      | 1
    """
    k = 2 * folha          # metade de baixo
    i = k + 1              # metade de cima
    return [
        (1, 0, 2 + 2 * k, 1 + 2 * k, False),
        (1, 1, total - 1 - 2 * k, total - 2 * k, False),
        (0, 0, 1 + 2 * i, 2 + 2 * i, True),
        (0, 1, total - 2 * i, total - 1 - 2 * i, True),
    ]


def celulas_da_folha(modo: str, folha: int, total: int) -> list[Celula]:
    if modo == "corte":
        return celulas_corte(folha)
    if modo == "dobra":
        return celulas_dobra(folha, total)
    if modo == "dobra_pares":
        return celulas_dobra_pares(folha, total)
    return celulas_dobra_dupla(folha, total)


def posicao_verso(linha: int, col: int, borda: str, lay: Layout) -> tuple[int, int, bool]:
    """Onde a pagina de tras aparece no verso e se precisa girar 180 graus.

    Se a impressora vira o papel pela borda de cima (borda longa com a folha
    deitada, borda curta com a folha em pe), o verso sai de cabeca para baixo:
    as linhas se espelham e a pagina e girada para compensar. Senao, o papel
    vira pela lateral e so as colunas se espelham.
    """
    vira_pelo_topo = (borda == "longa") != lay.retrato
    if vira_pelo_topo:
        return lay.linhas - 1 - linha, col, True
    return linha, lay.cols - 1 - col, False
