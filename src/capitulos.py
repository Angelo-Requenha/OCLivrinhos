"""Leitura do PDF e divisao em capitulos (cada capitulo vira um livrinho)."""

from dataclasses import dataclass
from pathlib import Path

from pypdf import PageObject, PdfReader

from .bordas import cortar_margens


@dataclass
class Capitulo:
    numero: int        # 1, 2, 3... na ordem do PDF
    inicio: int        # pagina inicial no PDF original (contando do 1)
    fim: int           # pagina final no PDF original (inclusive)


def ler_paginas(entrada: Path, cortar_margem_branca: bool = False) -> list[PageObject]:
    paginas = list(PdfReader(str(entrada)).pages)
    if not paginas:
        raise ValueError("O PDF de entrada nao tem paginas.")
    if cortar_margem_branca:
        n = cortar_margens(entrada, paginas)
        if n:
            print(f"Margem branca cortada em {n} de {len(paginas)} paginas.")
    for p in paginas:
        p.transfer_rotation_to_content()   # normaliza paginas com /Rotate
    return paginas


def dividir(total: int, inicios: list[int], fim: int) -> list[Capitulo]:
    """Monta os intervalos: cada capitulo vai do seu inicio ate a pagina antes do proximo.

    O ultimo vai ate 'fim'. Paginas antes do primeiro inicio e depois de 'fim'
    ficam de fora. Numeros de pagina = os que o leitor de PDF mostra (1 = primeira).
    """
    erros = []
    if any(p < 1 or p > total for p in inicios + [fim]):
        erros.append(f"as paginas precisam estar entre 1 e {total} (total do PDF)")
    if any(b <= a for a, b in zip(inicios, inicios[1:])):
        erros.append(f"os inicios precisam estar em ordem crescente, sem repetir: {inicios}")
    if fim < inicios[-1]:
        erros.append(f"o fim ({fim}) vem antes do inicio do ultimo capitulo ({inicios[-1]})")
    if erros:
        raise ValueError("; ".join(erros))

    fins = [p - 1 for p in inicios[1:]] + [fim]
    return [Capitulo(i, a, b) for i, (a, b) in enumerate(zip(inicios, fins), 1)]


def paginas_do_capitulo(paginas: list[PageObject], cap: Capitulo, manga: bool) -> list[PageObject]:
    """Paginas do capitulo na ordem em que entram no livrinho.

    Manga: o PDF inteiro e invertido antes do corte. A pagina p do original vira
    a pagina (total + 1 - p), entao o intervalo do capitulo e recalculado de tras
    pra frente e as paginas saem da ultima para a primeira.
    """
    if not manga:
        return paginas[cap.inicio - 1:cap.fim]
    invertido = paginas[::-1]
    n = len(paginas)
    a, b = n + 1 - cap.fim, n + 1 - cap.inicio
    return invertido[a - 1:b]
