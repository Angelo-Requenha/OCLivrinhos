"""Corte automatico da margem branca que ja vem nas paginas do PDF original.

Scans de manga/quadrinhos costumam ter uma moldura branca em volta do desenho.
Cortando essa moldura, o desenho ocupa mais espaco no livrinho e o texto fica
maior, sem perder nada do conteudo.
"""

from pathlib import Path

from pypdf import PageObject
from pypdf.generic import RectangleObject

DPI = 50          # resolucao da analise (so para achar as bordas)
ESCURO = 235      # pixel com tom abaixo disso (0-255) conta como conteudo
MINIMO = 0.02     # linha/coluna precisa de 2% de pixels escuros (ignora numero de pagina e sujeira)
FOLGA = 2.0       # pontos de folga em volta do conteudo


def cortar_margens(entrada: Path, paginas: list[PageObject]) -> int:
    """Ajusta a CropBox de cada pagina para o retangulo do conteudo. Devolve quantas mudaram."""
    try:
        import fitz
        import numpy as np
    except ImportError:
        print("Aviso: corte de margem branca precisa de 'pip install pymupdf numpy'; ignorado.")
        return 0

    mudadas = 0
    with fitz.open(str(entrada)) as doc:
        for pg, fz in zip(paginas, doc):
            if fz.rotation:                      # pagina girada: deixa como esta
                continue
            pix = fz.get_pixmap(dpi=DPI, colorspace=fitz.csGRAY)
            img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
            escuro = img < ESCURO
            linhas = np.flatnonzero(escuro.mean(axis=1) >= MINIMO)
            colunas = np.flatnonzero(escuro.mean(axis=0) >= MINIMO)
            if len(linhas) == 0 or len(colunas) == 0:
                continue                         # pagina em branco

            k = 72 / DPI                         # pixel -> ponto
            r = fz.rect                          # mesma area da CropBox, origem no topo
            caixa = pg.cropbox
            x0 = float(caixa.left) + max(colunas[0] * k - FOLGA, 0)
            x1 = float(caixa.left) + min((colunas[-1] + 1) * k + FOLGA, r.width)
            y1 = float(caixa.top) - max(linhas[0] * k - FOLGA, 0)
            y0 = float(caixa.top) - min((linhas[-1] + 1) * k + FOLGA, r.height)
            if (x1 - x0) * (y1 - y0) < 0.97 * r.width * r.height:
                pg.cropbox = RectangleObject((x0, y0, x1, y1))
                mudadas += 1
    return mudadas
