"""
Livrinho — transforma um PDF de paginas verticais em folhas horizontais
para imprimir frente e verso, recortar e grampear um mini livro.

Uso:
    python main.py arquivo.pdf "Titulo do Livro"
    python main.py arquivo.pdf "Titulo do Livro" -o saida.pdf --config outro_config.txt
    python main.py --fontes          (lista as fontes e seus indices)

As opcoes de montagem (modo, borda, papel, margens...) ficam no config.txt.
"""

import argparse
import sys
from pathlib import Path

from src import fontes
from src.arquivos import caminho_livre, nome_do_titulo
from src.configuracao import ErroConfig, carregar
from src.montagem import montar

PASTA = Path(__file__).resolve().parent
PASTA_FONTES = PASTA / "uteis" / "fontes"
PASTA_LIVROS = PASTA / "livrinhos"


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Monta PDF para mini livro (8 paginas por lado, frente e verso).")
    ap.add_argument("entrada", type=Path, nargs="?", help="PDF com as paginas verticais")
    ap.add_argument("titulo", nargs="?",
                    help='titulo da capa; use aspas se tiver espacos, ex.: "Minha Historia"')
    ap.add_argument("-o", "--saida", type=Path,
                    help="PDF de saida (padrao: livrinhos/<titulo>.pdf)")
    ap.add_argument("-c", "--config", type=Path, default=PASTA / "config.txt",
                    help="arquivo de configuracao (padrao: config.txt ao lado do main.py)")
    ap.add_argument("--fontes", action="store_true",
                    help="lista as fontes de uteis/fontes com seus indices e sai")
    a = ap.parse_args()

    if a.fontes:
        print(f"Fontes em {PASTA_FONTES} (indice = ordem de chegada na pasta):")
        print(fontes.descrever(PASTA_FONTES))
        return 0

    if a.entrada is None or a.titulo is None:
        ap.error("informe o PDF e o titulo da capa, ex.: python main.py livro.pdf \"Meu Titulo\"")

    if not a.entrada.is_file():
        print(f"Arquivo nao encontrado: {a.entrada}")
        return 1

    titulo = " ".join(a.titulo.split())
    if not titulo:
        print("O titulo nao pode ficar vazio.")
        return 1

    try:
        cfg = carregar(a.config)
    except ErroConfig as e:
        print(e)
        return 1

    try:
        fonte = fontes.carregar(PASTA_FONTES, cfg.titulo_fonte)
    except fontes.ErroFonte as e:
        print(e)
        return 1

    titulo_capa, trocas, faltando = fonte.adaptar(titulo)
    if trocas:
        print(f"Aviso: a fonte {fonte.arquivo.name} nao tem acentos; trocado {', '.join(trocas)}")
    if faltando:
        print(f"Aviso: a fonte {fonte.arquivo.name} nao tem estes caracteres: {' '.join(faltando)}")

    saida = a.saida or caminho_livre(PASTA_LIVROS, nome_do_titulo(titulo))

    try:
        r = montar(a.entrada, saida, cfg, titulo_capa, fonte)
    except ValueError as e:
        print(f"Erro: {e}")
        return 1

    print(f"Entrada : {r.paginas} paginas + capa \"{titulo_capa}\"")
    print(f"Saida   : {r.folhas} folha(s) = {r.folhas * 2} lados para imprimir")
    if r.brancas:
        print(f"           ({r.brancas} pagina(s) em branco, incluindo o verso da capa)")
    print(f"Modo    : {cfg.modo} | papel {cfg.papel} | borda {cfg.borda}")
    print(f"Fonte   : {cfg.titulo_fonte} = {fonte.arquivo.name}")
    print(f"Gerado  : {r.saida}")
    print(f"\nImprima: frente e verso, paisagem, virar na borda {cfg.borda}, tamanho real (100%).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
