"""Nome e local do arquivo do livro gerado."""

import re
import unicodedata
from pathlib import Path

NOME_PADRAO = "livro"


def nome_do_titulo(titulo: str) -> str:
    """'A Aventura do Dragão!' -> 'a-aventura-do-dragao'

    Sem acentos, tudo minusculo, espacos e sinais (que podem ser invalidos
    em nome de arquivo) viram um unico '-'.
    """
    sem_acento = "".join(c for c in unicodedata.normalize("NFKD", titulo)
                         if not unicodedata.combining(c))
    texto = sem_acento.lower()
    texto = re.sub(r"[^a-z0-9]+", " ", texto)   # qualquer sinal vira separador
    texto = re.sub(r"[\s-]+", "-", texto).strip("-")
    return texto or NOME_PADRAO


def caminho_livre(pasta: Path, nome: str, extensao: str = ".pdf") -> Path:
    """Caminho na pasta que ainda nao existe: nome.pdf, nome-1.pdf, nome-2.pdf..."""
    pasta.mkdir(parents=True, exist_ok=True)
    caminho = pasta / f"{nome}{extensao}"
    numero = 1
    while caminho.exists():
        caminho = pasta / f"{nome}-{numero}{extensao}"
        numero += 1
    return caminho
