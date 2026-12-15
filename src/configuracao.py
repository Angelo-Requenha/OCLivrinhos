"""Leitura e validacao do arquivo config.txt."""

from dataclasses import dataclass
from pathlib import Path

MM = 72 / 25.4  # pontos por milimetro

# largura x altura em pontos, ja na horizontal (paisagem)
PAPEIS = {
    "A4": (297 * MM, 210 * MM),
    "A3": (420 * MM, 297 * MM),
    "LETTER": (11 * 72, 8.5 * 72),
}

SIM = {"sim", "s", "true", "1", "yes"}
NAO = {"nao", "não", "n", "false", "0", "no"}


class ErroConfig(Exception):
    pass


@dataclass
class Config:
    modo: str = "corte"
    borda: str = "longa"
    papel: str = "A4"
    margem_folha_mm: float = 5.0
    espacamento_mm: float = 3.0
    marcas_corte: bool = True
    mesma_escala: bool = False
    titulo_tamanho_fonte: float = 60.0
    titulo_fonte: int = 0
    margem_encadernacao_mm: float = 6.0
    encadernacao: str = "grampo"
    pontos_encadernacao: int = 2
    zoom_pagina_pct: float = 100.0
    cortar_margem_branca: bool = False
    ajuste_frente_x_mm: float = 0.0
    ajuste_frente_y_mm: float = 0.0
    ajuste_verso_x_mm: float = 0.0
    ajuste_verso_y_mm: float = 0.0

    @property
    def tamanho_papel(self) -> tuple[float, float]:
        return PAPEIS[self.papel.upper()]


def _texto(v: str, opcoes: set[str]) -> str:
    v = v.lower()
    if v not in opcoes:
        raise ValueError(f"use um destes: {', '.join(sorted(opcoes))}")
    return v


def _numero(v: str) -> float:
    try:
        n = float(v.replace(",", "."))
    except ValueError:
        raise ValueError("precisa ser um numero") from None
    if n < 0:
        raise ValueError("nao pode ser negativo")
    return n


def _ajuste(v: str) -> float:
    """Deslocamento de calibracao: pode ser negativo, ate 20 mm."""
    n = _numero(v.replace("-", "", 1)) * (-1 if v.strip().startswith("-") else 1)
    if abs(n) > 20:
        raise ValueError("use de -20 a 20")
    return n


def _zoom(v: str) -> float:
    n = _numero(v)
    if not 100 <= n <= 200:
        raise ValueError("use de 100 a 200")
    return n


def _fonte(v: str) -> float:
    n = _numero(v)
    if n < 8:
        raise ValueError("use 8 ou mais")
    return n


def _indice(v: str) -> int:
    if not v.isdigit():
        raise ValueError("use um numero inteiro: 0, 1, 2...")
    return int(v)


def _pontos(v: str) -> int:
    n = _indice(v)
    if n > 20:
        raise ValueError("use de 0 a 20")
    return n


def _booleano(v: str) -> bool:
    v = v.lower()
    if v in SIM:
        return True
    if v in NAO:
        return False
    raise ValueError("use sim ou nao")


def _papel(v: str) -> str:
    if v.upper() not in PAPEIS:
        raise ValueError("use A4, A3 ou Letter")
    return v.upper()


CONVERSORES = {
    "modo": lambda v: _texto(v, {"corte", "dobra", "dobra_dupla", "dobra_pares"}),
    "borda": lambda v: _texto(v, {"curta", "longa"}),
    "papel": _papel,
    "margem_folha_mm": _numero,
    "espacamento_mm": _numero,
    "marcas_corte": _booleano,
    "mesma_escala": _booleano,
    "titulo_tamanho_fonte": _fonte,
    "titulo_fonte": _indice,
    "margem_encadernacao_mm": _numero,
    "encadernacao": lambda v: _texto(v, {"grampo", "costura"}),
    "pontos_encadernacao": _pontos,
    "zoom_pagina_pct": _zoom,
    "cortar_margem_branca": _booleano,
    "ajuste_frente_x_mm": _ajuste,
    "ajuste_frente_y_mm": _ajuste,
    "ajuste_verso_x_mm": _ajuste,
    "ajuste_verso_y_mm": _ajuste,
}


def carregar(caminho: Path) -> Config:
    """Le o config.txt. Opcoes ausentes ficam com o valor padrao."""
    cfg = Config()
    if not caminho.is_file():
        print(f"Aviso: {caminho.name} nao encontrado, usando valores padrao.")
        return cfg

    erros = []
    for num, linha in enumerate(caminho.read_text(encoding="utf-8").splitlines(), 1):
        linha = linha.split("#", 1)[0].strip()
        if not linha:
            continue
        if "=" not in linha:
            erros.append(f"linha {num}: falta o '=' em '{linha}'")
            continue
        chave, valor = (p.strip() for p in linha.split("=", 1))
        chave = chave.lower()
        if chave not in CONVERSORES:
            erros.append(f"linha {num}: opcao desconhecida '{chave}'")
            continue
        try:
            setattr(cfg, chave, CONVERSORES[chave](valor))
        except ValueError as e:
            erros.append(f"linha {num}: valor invalido para '{chave}' ({valor}): {e}")

    if erros:
        raise ErroConfig("Problemas no config.txt:\n  " + "\n  ".join(erros))

    W, H = cfg.tamanho_papel
    if cfg.margem_folha_mm * MM * 2 >= H:
        raise ErroConfig("margem_folha_mm grande demais para o papel escolhido.")
    return cfg
