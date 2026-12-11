"""Fontes da pasta uteis/fontes, numeradas pela ordem de criacao do arquivo.

A fonte mais antiga na pasta e a de indice 0, a seguinte 1, e assim por diante.
O indice escolhido no config.txt (titulo_fonte) aponta para uma delas.
"""

import unicodedata
from dataclasses import dataclass
from pathlib import Path

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont, TTFError

EXTENSOES = {".ttf", ".otf"}


class ErroFonte(Exception):
    pass


@dataclass
class Fonte:
    nome: str                 # nome registrado no reportlab
    arquivo: Path
    altura_maiuscula: float   # altura das maiusculas, proporcional ao tamanho
    caracteres: frozenset[int]  # codigos dos caracteres que a fonte desenha

    def adaptar(self, texto: str) -> tuple[str, list[str], list[str]]:
        """Troca letras acentuadas que a fonte nao tem pela letra sem acento.

        Devolve (texto adaptado, trocas feitas, caracteres que continuam faltando).
        """
        saida, trocas, faltando = [], [], []
        for c in texto:
            if c.isspace() or ord(c) in self.caracteres:
                saida.append(c)
                continue
            base = "".join(b for b in unicodedata.normalize("NFD", c)
                           if not unicodedata.combining(b))
            if base and base != c and all(ord(b) in self.caracteres for b in base):
                saida.append(base)
                if f"{c}->{base}" not in trocas:
                    trocas.append(f"{c}->{base}")
            else:
                saida.append(c)
                if c not in faltando:
                    faltando.append(c)
        return "".join(saida), trocas, faltando


def _criado_em(arquivo: Path) -> float:
    """Data de criacao do arquivo (no Windows, quando ele chegou na pasta)."""
    st = arquivo.stat()
    return getattr(st, "st_birthtime", st.st_ctime)


def listar(pasta: Path) -> list[Path]:
    """Fontes da pasta em ordem de criacao; a posicao na lista e o indice."""
    if not pasta.is_dir():
        return []
    fontes = [f for f in pasta.iterdir() if f.is_file() and f.suffix.lower() in EXTENSOES]
    return sorted(fontes, key=lambda f: (_criado_em(f), f.name.lower()))


def descrever(pasta: Path) -> str:
    fontes = listar(pasta)
    if not fontes:
        return f"Nenhuma fonte (.ttf/.otf) em {pasta}"
    return "\n".join(f"  {i} = {f.name}" for i, f in enumerate(fontes))


def carregar(pasta: Path, indice: int) -> Fonte:
    """Registra no reportlab a fonte do indice informado."""
    fontes = listar(pasta)
    if not fontes:
        raise ErroFonte(f"Nenhuma fonte (.ttf/.otf) encontrada em {pasta}")
    if indice >= len(fontes):
        raise ErroFonte(f"titulo_fonte = {indice} nao existe. Fontes disponiveis:\n"
                        + descrever(pasta))

    arquivo = fontes[indice]
    nome = f"Livrinho-{indice}-{arquivo.stem}"
    try:
        ttf = TTFont(nome, str(arquivo))
    except TTFError as e:
        raise ErroFonte(f"Nao foi possivel usar a fonte {arquivo.name}: {e}\n"
                        "Use um arquivo .ttf (fontes .otf do tipo CFF nao sao suportadas).") from None
    pdfmetrics.registerFont(ttf)

    altura = ttf.face.capHeight / 1000 if ttf.face.capHeight > 0 else 0.72
    return Fonte(nome, arquivo, altura, frozenset(ttf.face.charToGlyph))
