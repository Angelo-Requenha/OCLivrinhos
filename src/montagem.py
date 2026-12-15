"""Montagem do PDF final: encaixa as paginas na grade e desenha as marcas."""

from dataclasses import dataclass
from pathlib import Path

from pypdf import PageObject, PdfWriter, Transformation
from pypdf.generic import DecodedStreamObject, NameObject, RectangleObject

from .capa import criar_capa
from .configuracao import MM, Config
from .fontes import Fonte
from .ordem import Layout, celulas_da_folha, layout_do_modo, posicao_verso


@dataclass
class Grade:
    """Geometria da folha: papel, margem externa e tamanho de cada celula."""
    W: float
    H: float
    margem: float
    cols: int
    linhas: int

    @property
    def cw(self) -> float:
        return (self.W - 2 * self.margem) / self.cols

    @property
    def ch(self) -> float:
        return (self.H - 2 * self.margem) / self.linhas

    def origem(self, linha: int, col: int) -> tuple[float, float]:
        """Canto inferior esquerdo da celula (linha 0 = topo)."""
        x = self.margem + col * self.cw
        y = self.H - self.margem - (linha + 1) * self.ch
        return x, y


@dataclass
class Resultado:
    paginas: int          # paginas do PDF original (sem a capa)
    folhas: int
    brancas: int
    saida: Path
    sobra: int = 0        # posicoes sem uso na ultima folha (retangulos vazios)


Area = tuple[float, float, float, float]   # x, y, largura, altura


def tamanho_folha(cfg: Config) -> tuple[float, float]:
    """Largura x altura da folha: deitada nos modos corte/dobra, em pe no dobra_dupla."""
    W, H = cfg.tamanho_papel
    return (H, W) if layout_do_modo(cfg.modo).retrato else (W, H)


def _escala(pagina: PageObject, area_w: float, area_h: float) -> float:
    caixa = pagina.cropbox
    return min(area_w / float(caixa.width), area_h / float(caixa.height))


def _lado_encadernacao(pagina: int, girar: bool) -> str:
    """Lado da folha ('esq'/'dir') onde fica a margem de encadernacao.

    Pagina impar = lado direito do livro aberto -> encadernada a esquerda.
    Pagina par   = lado esquerdo                -> encadernada a direita.
    Se o verso e impresso girado 180 graus, o lado se inverte na folha.
    Assim frente e verso de cada folhinha tem a margem na mesma borda fisica.
    """
    lado = "esq" if pagina % 2 else "dir"
    if girar:
        lado = "dir" if lado == "esq" else "esq"
    return lado


def _area_util(grade: Grade, x: float, y: float, esp: float, mg: float, lado: str) -> Area:
    """Area da celula onde a pagina e desenhada, descontando espacamento e margem."""
    esq = esp + (mg if lado == "esq" else 0)
    dir_ = esp + (mg if lado == "dir" else 0)
    return x + esq, y + esp, grade.cw - esq - dir_, grade.ch - 2 * esp


def _colocar(destino: PageObject, origem: PageObject, area: Area,
             escala: float, girar: bool) -> None:
    """Encaixa 'origem' centralizada na area util.

    Com zoom, a pagina fica maior que a area: o excesso e cortado por igual
    dos dois lados (recorte centralizado), sem invadir as paginas vizinhas.
    """
    ax, ay, aw, ah = area
    caixa = origem.cropbox
    w, h = float(caixa.width), float(caixa.height)
    vw, vh = min(w * escala, aw), min(h * escala, ah)       # parte visivel, na folha
    rw, rh = vw / escala, vh / escala                       # parte visivel, no original
    left = float(caixa.left) + (w - rw) / 2
    bottom = float(caixa.bottom) + (h - rh) / 2
    dx = ax + (aw - vw) / 2
    dy = ay + (ah - vh) / 2

    t = Transformation().translate(-left, -bottom).scale(escala, escala)
    if girar:
        t = t.rotate(180).translate(vw, vh)

    # o pypdf recorta a pagina incluida pela CropBox: troca so durante a juncao
    antes = origem.get(NameObject("/CropBox"))
    origem.cropbox = RectangleObject((left, bottom, left + rw, bottom + rh))
    try:
        destino.merge_transformed_page(origem, t.translate(dx, dy))
    finally:
        if antes is None:
            del origem[NameObject("/CropBox")]
        else:
            origem[NameObject("/CropBox")] = antes


def _circulo(cx: float, cy: float, r: float) -> str:
    k = 0.5523 * r
    return (f"{cx + r:.2f} {cy:.2f} m "
            f"{cx + r:.2f} {cy + k:.2f} {cx + k:.2f} {cy + r:.2f} {cx:.2f} {cy + r:.2f} c "
            f"{cx - k:.2f} {cy + r:.2f} {cx - r:.2f} {cy + k:.2f} {cx - r:.2f} {cy:.2f} c "
            f"{cx - r:.2f} {cy - k:.2f} {cx - k:.2f} {cy - r:.2f} {cx:.2f} {cy - r:.2f} c "
            f"{cx + k:.2f} {cy - r:.2f} {cx + r:.2f} {cy - k:.2f} {cx + r:.2f} {cy:.2f} c f")


def _marcas_encadernacao(cmds: list[str], grade: Grade, x: float, y: float,
                         lado: str, cfg: Config, esp: float, mg: float) -> None:
    """Marca onde grampear (tracos) ou costurar (furos) na borda de encadernacao."""
    n = cfg.pontos_encadernacao
    if n == 0:
        return

    if cfg.modo in ("dobra", "dobra_dupla"):
        # grampo/costura vai em cima da dobra, que e a propria borda da celula
        mx = x if lado == "esq" else x + grade.cw
    else:
        # no meio da faixa livre entre a borda (corte, ou a dobra no dobra_pares) e o conteudo
        d = (esp + mg) / 2
        mx = x + d if lado == "esq" else x + grade.cw - d

    base, topo = y + esp, y + grade.ch - esp
    ys = [base + (topo - base) * (i + 1) / (n + 1) for i in range(n)]

    if cfg.encadernacao == "grampo":
        comp, larg = 6 * MM, 0.8 * MM
        for yi in ys:
            cmds.append(f"{mx - larg / 2:.2f} {yi - comp / 2:.2f} {larg:.2f} {comp:.2f} re f")
    else:
        if n > 1:  # caminho da linha entre os furos
            cmds.append(f"[1.5 1.5] 0 d {mx:.2f} {ys[0]:.2f} m {mx:.2f} {ys[-1]:.2f} l S [] 0 d")
        for yi in ys:
            cmds.append(_circulo(mx, yi, 0.7 * MM))


def _camada(destino: PageObject, W: float, H: float, cmds: list[str]) -> None:
    """Desenha comandos PDF crus por cima da pagina."""
    camada = PageObject.create_blank_page(width=W, height=H)
    fluxo = DecodedStreamObject()
    fluxo.set_data("\n".join(cmds).encode())
    camada[NameObject("/Contents")] = fluxo
    destino.merge_page(camada)


def _marcas_dobra_dupla(destino: PageObject, grade: Grade) -> None:
    """Tracinhos nas pontas das duas dobras; nao ha linha de corte.

    Dobra 1 (horizontal, a que e cortada depois): traco duplo.
    Dobra 2 (vertical, a lombada): traco simples.
    """
    W, H, m = grade.W, grade.H, grade.margem
    t, d = 5 * MM, 0.8 * MM
    cmds = ["q 0.5 G 0.5 w"]
    for x0, x1 in ((m, m + t), (W - m - t, W - m)):
        for y in (H / 2 - d / 2, H / 2 + d / 2):
            cmds.append(f"{x0:.2f} {y:.2f} m {x1:.2f} {y:.2f} l S")
    for y0, y1 in ((m, m + t), (H - m - t, H - m)):
        cmds.append(f"{W / 2:.2f} {y0:.2f} m {W / 2:.2f} {y1:.2f} l S")
    cmds.append("Q")
    _camada(destino, W, H, cmds)


def _desenhar_marcas(destino: PageObject, grade: Grade, modo: str) -> None:
    """Linhas tracejadas de corte (e tracinhos de dobra no modo dobra)."""
    if modo == "dobra_dupla":
        _marcas_dobra_dupla(destino, grade)
        return
    W, H, m = grade.W, grade.H, grade.margem
    cmds = ["q 0.6 G 0.4 w [4 3] 0 d"]

    if modo == "corte":
        verticais = [m + grade.cw * c for c in range(1, grade.cols)]
    else:
        verticais = [W / 2]
    for x in verticais:
        cmds.append(f"{x:.2f} 0 m {x:.2f} {H:.2f} l S")
    cmds.append(f"0 {H / 2:.2f} m {W:.2f} {H / 2:.2f} l S")

    if m > 0:  # contorno da area util, para aparar a margem
        cmds.append(f"{m:.2f} {m:.2f} {W - 2 * m:.2f} {H - 2 * m:.2f} re S")

    if modo in ("dobra", "dobra_pares"):
        cmds.append("[] 0 d")
        t = 4 * MM
        for x in (m + grade.cw, m + 3 * grade.cw):
            for y in (m, H / 2 - t, H / 2, H - m - t):
                cmds.append(f"{x:.2f} {y:.2f} m {x:.2f} {y + t:.2f} l S")
    cmds.append("Q")
    _camada(destino, W, H, cmds)


def preparar_impressao(escritor: PdfWriter, cfg: Config) -> None:
    """Sugere ao leitor de PDF: tamanho real (sem 'ajustar a pagina') e frente e verso.

    Com 'ajustar a pagina' o leitor encolhe a folha e as linhas de corte saem
    do lugar. Acrobat e a maioria dos leitores ja abrem a impressao assim.
    """
    vp = escritor.create_viewer_preferences()
    vp.print_scaling = NameObject("/None")
    vp.duplex = NameObject("/DuplexFlipLongEdge" if cfg.borda == "longa"
                           else "/DuplexFlipShortEdge")


def montar(paginas: list[PageObject], saida: Path, cfg: Config, titulo: str,
           fonte: Fonte) -> Resultado:
    """Gera um livrinho com 'paginas' (ja na ordem final) e a capa no fim."""
    if not paginas:
        raise ValueError("nao ha paginas para montar.")

    # capa do mesmo tamanho da primeira pagina do PDF
    caixa = paginas[0].cropbox
    capa = criar_capa(titulo, fonte, float(caixa.width), float(caixa.height),
                      cfg.titulo_tamanho_fonte)

    # A capa e a ULTIMA pagina do livrinho. A penultima e o verso fisico dela
    # (mesma folhinha / mesmo papel), entao fica sempre em branco.
    # Por isso o conteudo precisa de 2 posicoes livres no fim.
    lay: Layout = layout_do_modo(cfg.modo)
    n = len(paginas)
    total = -(-(n + 2) // lay.bloco) * lay.bloco     # arredonda para cima
    folhas = -(-total // lay.por_folha)
    livro: list[PageObject | None] = paginas + [None] * (total - n - 1) + [capa]

    W, H = tamanho_folha(cfg)
    grade = Grade(W, H, cfg.margem_folha_mm * MM, lay.cols, lay.linhas)
    esp = cfg.espacamento_mm * MM
    mg = cfg.margem_encadernacao_mm * MM
    area_w, area_h = grade.cw - 2 * esp - mg, grade.ch - 2 * esp
    if area_w <= 0 or area_h <= 0:
        raise ValueError("margens/espacamento grandes demais: nao sobra area para as paginas.")

    escalas = [_escala(p, area_w, area_h) if p else 0.0 for p in livro]
    if cfg.mesma_escala:
        escalas = [min(e for p, e in zip(livro, escalas) if p)] * total
    # zoom: aumenta as paginas do PDF (nao a capa) e corta o que passar da area
    zoom = cfg.zoom_pagina_pct / 100
    escalas = [e * zoom for e in escalas[:-1]] + [_escala(capa, area_w, area_h)]

    escritor = PdfWriter()
    for f in range(folhas):
        frente = escritor.add_blank_page(width=W, height=H)
        verso = escritor.add_blank_page(width=W, height=H)
        enc = {"frente": ["q 0.45 g 0.45 G 0.5 w"], "verso": ["q 0.45 g 0.45 G 0.5 w"]}

        for linha, col, pf, pa, invertida in celulas_da_folha(cfg.modo, f, total):
            vl, vc, girar = posicao_verso(linha, col, cfg.borda, lay)
            for lado_folha, pag, (l, c), gira, destino in (
                ("frente", pf, (linha, col), invertida, frente),
                ("verso", pa, (vl, vc), girar != invertida, verso),
            ):
                if livro[pag - 1] is None:     # pagina em branco: nada impresso
                    continue
                x, y = grade.origem(l, c)
                lado = _lado_encadernacao(pag, gira)
                area = _area_util(grade, x, y, esp, mg, lado)
                _colocar(destino, livro[pag - 1], area, escalas[pag - 1], gira)
                _marcas_encadernacao(enc[lado_folha], grade, x, y, lado, cfg, esp, mg)

        for lado_folha, destino in (("frente", frente), ("verso", verso)):
            if len(enc[lado_folha]) > 1:
                _camada(destino, W, H, enc[lado_folha] + ["Q"])
        if cfg.marcas_corte:
            _desenhar_marcas(frente, grade, cfg.modo)

        # calibracao: compensa o deslocamento da impressora (folha --calibrar)
        for destino, ax, ay in ((frente, cfg.ajuste_frente_x_mm, cfg.ajuste_frente_y_mm),
                                (verso, cfg.ajuste_verso_x_mm, cfg.ajuste_verso_y_mm)):
            if ax or ay:
                destino.add_transformation(Transformation().translate(ax * MM, ay * MM))

    preparar_impressao(escritor, cfg)

    with open(saida, "wb") as fh:
        escritor.write(fh)
    return Resultado(n, folhas, total - n - 1, saida, folhas * lay.por_folha - total)
