"""Geracao da pagina de capa com o titulo do livrinho."""

from io import BytesIO

from pypdf import PageObject, PdfReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

from .fontes import Fonte

TAMANHO_MINIMO = 8
AREA_UTIL = 0.8       # o titulo ocupa no maximo 80% da largura e da altura
ENTRELINHA = 1.2      # distancia entre linhas, proporcional a fonte


def _quebrar_linhas(texto: str, fonte: str, tamanho: float, largura_max: float) -> list[str]:
    """Quebra o texto em linhas que caibam na largura (palavra por palavra)."""
    linhas, atual = [], ""
    for palavra in texto.split():
        tentativa = f"{atual} {palavra}".strip()
        if not atual or stringWidth(tentativa, fonte, tamanho) <= largura_max:
            atual = tentativa
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def _ajustar(titulo: str, fonte: str, largura: float, altura: float,
             tamanho_max: float) -> tuple[float, list[str]]:
    """Maior fonte (ate tamanho_max) em que o titulo cabe na area util."""
    larg_util, alt_util = largura * AREA_UTIL, altura * AREA_UTIL
    tamanho = tamanho_max
    while True:
        linhas = _quebrar_linhas(titulo, fonte, tamanho, larg_util)
        cabe_largura = all(stringWidth(l, fonte, tamanho) <= larg_util for l in linhas)
        cabe_altura = len(linhas) * tamanho * ENTRELINHA <= alt_util
        if (cabe_largura and cabe_altura) or tamanho <= TAMANHO_MINIMO:
            return tamanho, linhas
        tamanho = max(TAMANHO_MINIMO, tamanho - 2)


def criar_capa(titulo: str, fonte: Fonte, largura: float, altura: float,
               tamanho_max: float) -> PageObject:
    """Pagina do tamanho informado com o titulo centralizado."""
    tamanho, linhas = _ajustar(titulo, fonte.nome, largura, altura, tamanho_max)
    passo = tamanho * ENTRELINHA
    maiuscula = tamanho * fonte.altura_maiuscula

    # centraliza o bloco de texto na vertical
    altura_bloco = (len(linhas) - 1) * passo + maiuscula
    y = altura / 2 + altura_bloco / 2 - maiuscula

    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=(largura, altura))
    c.setTitle(titulo)
    c.setFont(fonte.nome, tamanho)
    for linha in linhas:
        c.drawCentredString(largura / 2, y, linha)
        y -= passo
    c.showPage()
    c.save()

    buffer.seek(0)
    return PdfReader(buffer).pages[0]
