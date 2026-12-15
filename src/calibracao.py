"""Folha de calibracao: mede quanto a impressora desloca a impressao.

Imprime frente e verso com uma cruz no centro exato da folha e reguas em mm.
O usuario dobra o papel ao meio, le onde a dobra cruza cada regua e copia os
numeros para o config.txt (ajuste_frente_x_mm etc.). O programa entao desloca
a impressao para que as linhas de corte caiam no centro real do papel.
"""

from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas

from .configuracao import MM, Config
from .montagem import preparar_impressao, tamanho_folha

ALCANCE = 10   # reguas de -10 a +10 mm


def _regua_x(c: canvas.Canvas, W: float, y: float) -> None:
    """Regua horizontal cruzando o centro vertical (x = W/2): mede o ajuste X."""
    for k in range(-ALCANCE, ALCANCE + 1):
        x = W / 2 + k * MM
        alto = 5 * MM if k % 5 == 0 else 2.5 * MM
        c.line(x, y - alto / 2, x, y + alto / 2)
        if k % 5 == 0:
            c.drawCentredString(x, y + alto / 2 + 2, f"{k:+d}" if k else "0")


def _regua_y(c: canvas.Canvas, H: float, x: float) -> None:
    """Regua vertical cruzando o centro horizontal (y = H/2): mede o ajuste Y."""
    for k in range(-ALCANCE, ALCANCE + 1):
        y = H / 2 + k * MM
        larg = 5 * MM if k % 5 == 0 else 2.5 * MM
        c.line(x - larg / 2, y, x + larg / 2, y)
        if k % 5 == 0:
            c.drawString(x + larg / 2 + 2, y - 2, f"{k:+d}" if k else "0")


def _lado(c: canvas.Canvas, W: float, H: float, nome: str, chave: str) -> None:
    # linhas de centro, onde ficam as linhas de corte do livrinho
    c.setDash(4, 3)
    c.setStrokeGray(0.6)
    c.line(W / 2, 0, W / 2, H)
    c.line(0, H / 2, W, H / 2)
    c.setDash()
    c.setStrokeGray(0)
    c.setLineWidth(0.4)
    c.setFont("Helvetica", 6)
    for y in (H * 0.25, H * 0.75):
        _regua_x(c, W, y)
    for x in (W * 0.375, W * 0.625):
        _regua_y(c, H, x)

    retrato = H > W
    c.setFont("Helvetica-Bold", 28)
    if retrato:   # folha em pe: titulo embaixo, texto em cima ocupando a largura
        c.drawCentredString(W * 0.25, H * 0.10, nome)
        x_texto, tam = W * 0.06, 8
    else:
        c.drawCentredString(W * 0.25, H * 0.86, nome)
        x_texto, tam = W * 0.53, 9
    c.setFont("Helvetica", tam)
    linhas = [
        "1. Dobre a folha exatamente ao meio, alinhando as bordas do papel.",
        "2. Abra e dobre ao meio no outro sentido.",
        "3. Leia o numero onde cada dobra cruza a regua (conte os tracinhos: 1 mm cada).",
        f"   Dobra vertical  -> regua horizontal -> {chave}_x_mm",
        f"   Dobra horizontal -> regua vertical  -> {chave}_y_mm",
        "4. Copie os numeros (com o sinal) no config.txt.",
        "Esta folha ignora os ajustes atuais: copie o numero lido direto.",
    ]
    for i, t in enumerate(linhas):
        c.drawString(x_texto, H * 0.94 - i * (tam + 3), t)
    c.showPage()


def gerar_calibracao(saida: Path, cfg: Config) -> Path:
    W, H = tamanho_folha(cfg)
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=(W, H))
    _lado(c, W, H, "FRENTE", "ajuste_frente")
    _lado(c, W, H, "VERSO", "ajuste_verso")
    c.save()
    buf.seek(0)

    escritor = PdfWriter()
    for pagina in PdfReader(buf).pages:
        escritor.add_page(pagina)
    preparar_impressao(escritor, cfg)
    saida.parent.mkdir(parents=True, exist_ok=True)
    with open(saida, "wb") as fh:
        escritor.write(fh)
    return saida
