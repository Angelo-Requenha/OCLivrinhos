"""
Livrinho — transforma um PDF de paginas verticais em folhas horizontais
para imprimir frente e verso, recortar e grampear um mini livro.

Uso:
    python main.py arquivo.pdf "Titulo do Livro"
    python main.py arquivo.pdf "Titulo do Livro" -o saida.pdf --config outro_config.txt
    python main.py --fontes          (lista as fontes e seus indices)
    python main.py --calibrar        (folha para medir o deslocamento da impressora)
    python main.py volume.pdf "Titulo" --capitulos 5 27 49 --fim 70 [--manga]
                                     (um livrinho por capitulo)

As opcoes de montagem (modo, borda, papel, margens...) ficam no config.txt.
"""

import argparse
import sys
from pathlib import Path

from src import fontes
from src.calibracao import gerar_calibracao
from src.arquivos import caminho_livre, nome_do_titulo
from src.configuracao import ErroConfig, carregar
from src.capitulos import dividir, ler_paginas, paginas_do_capitulo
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
    ap.add_argument("--calibrar", action="store_true",
                    help="gera livrinhos/calibracao.pdf para centralizar as linhas de corte")
    ap.add_argument("--capitulos", type=int, nargs="+", metavar="PAGINA",
                    help="pagina onde comeca cada capitulo; gera um livrinho por capitulo")
    ap.add_argument("--fim", type=int, metavar="PAGINA",
                    help="pagina onde acaba o ultimo capitulo (obrigatorio com --capitulos)")
    ap.add_argument("--titulos", nargs="+", metavar="TITULO",
                    help='titulo de cada capitulo (padrao: "<titulo> - Capitulo N")')
    ap.add_argument("--manga", action="store_true",
                    help="inverte as paginas do PDF antes de montar (leitura da direita p/ esquerda)")
    a = ap.parse_args()

    if a.fontes:
        print(f"Fontes em {PASTA_FONTES} (indice = ordem de chegada na pasta):")
        print(fontes.descrever(PASTA_FONTES))
        return 0

    try:
        cfg = carregar(a.config)
    except ErroConfig as e:
        print(e)
        return 1

    if a.calibrar:
        saida = gerar_calibracao(a.saida or PASTA_LIVROS / "calibracao.pdf", cfg)
        print(f"Gerado  : {saida}")
        print(f"Imprima frente e verso, {orientacao(cfg)}, virar na borda {cfg.borda}, tamanho real (100%),")
        print("e siga as instrucoes impressas na folha.")
        return 0

    if a.entrada is None or a.titulo is None:
        ap.error("informe o PDF e o titulo da capa, ex.: python main.py livro.pdf \"Meu Titulo\"")
    if a.capitulos is None and (a.fim is not None or a.titulos):
        ap.error("--fim e --titulos so valem junto com --capitulos")
    if a.capitulos is not None and a.fim is None:
        ap.error("com --capitulos, informe tambem --fim (pagina onde acaba o ultimo capitulo)")

    if not a.entrada.is_file():
        print(f"Arquivo nao encontrado: {a.entrada}")
        return 1

    titulo = " ".join(a.titulo.split())
    if not titulo:
        print("O titulo nao pode ficar vazio.")
        return 1

    try:
        fonte = fontes.carregar(PASTA_FONTES, cfg.titulo_fonte)
    except fontes.ErroFonte as e:
        print(e)
        return 1

    try:
        paginas = ler_paginas(a.entrada, cfg.cortar_margem_branca)
    except ValueError as e:
        print(f"Erro: {e}")
        return 1

    if a.capitulos is None:
        livro = paginas[::-1] if a.manga else paginas
        saida = a.saida or caminho_livre(PASTA_LIVROS, nome_do_titulo(titulo))
        if not gerar(livro, saida, titulo, cfg, fonte):
            return 1
        print()
        instrucoes(cfg)
        return 0

    # ---- um livrinho por capitulo ----
    try:
        caps = dividir(len(paginas), a.capitulos, a.fim)
    except ValueError as e:
        print(f"Erro nos capitulos: {e}")
        return 1
    if a.titulos and len(a.titulos) != len(caps):
        print(f"Erro: {len(caps)} capitulo(s), mas {len(a.titulos)} titulo(s) em --titulos.")
        return 1

    pasta = a.saida or PASTA_LIVROS / nome_do_titulo(titulo)
    fora = (caps[0].inicio - 1) + (len(paginas) - a.fim)
    print(f"PDF     : {len(paginas)} paginas -> {len(caps)} capitulo(s)"
          f"{f', {fora} pagina(s) de fora' if fora else ''}"
          f"{' | manga: paginas invertidas' if a.manga else ''}")
    print(f"Pasta   : {pasta}\n")

    falhas = 0
    for cap in caps:
        nome = " ".join(a.titulos[cap.numero - 1].split()) if a.titulos else \
            f"{titulo} - Capitulo {cap.numero}"
        print(f"Capitulo {cap.numero}: paginas {cap.inicio} a {cap.fim}")
        saida = caminho_livre(pasta, nome_do_titulo(nome))
        if not gerar(paginas_do_capitulo(paginas, cap, a.manga), saida, nome, cfg, fonte):
            falhas += 1
        print()

    instrucoes(cfg)
    return 1 if falhas else 0


def orientacao(cfg) -> str:
    return "retrato" if cfg.modo == "dobra_dupla" else "paisagem"


def instrucoes(cfg) -> None:
    print(f"Imprima: frente e verso, {orientacao(cfg)}, virar na borda {cfg.borda}, tamanho real (100%).")
    if cfg.modo == "dobra_pares":
        print("""
Para montar:
  1. Recorte cada folha em 4 retangulos (linhas tracejadas).
  2. Dobre cada retangulo ao meio, com o lado das linhas de corte para fora.
  3. Empilhe as dobras em ordem: a das paginas 1-4 em cima, depois 5-8, 9-12...
     (na folha: em cima a esquerda, em cima a direita, embaixo a esquerda,
     embaixo a direita, e segue na proxima folha).
  4. Grampeie/costure a pilha perto da dobra, em cima das marcacoes.""")
        return
    if cfg.modo != "dobra_dupla":
        return
    print("""
Para dobrar (cada folha):
  1. Segure a folha em pe pelo lado dos tracinhos de dobra, com as paginas em pe
     embaixo, viradas para voce (na folha 1: paginas 2 e 7).
  2. Dobra 1: traga a metade de cima para baixo, sobre voce.
  3. Gire 90 graus para a DIREITA (a dobra 1 fica do lado direito).
  4. Dobra 2: traga de novo a metade de cima para baixo.
  5. Corte so a dobra 1. Encaixe cada folha no meio da anterior (a folha 1 por fora)
     e grampeie/costure na dobra 2, que e a lombada.""")


def gerar(paginas, saida: Path, titulo: str, cfg, fonte) -> bool:
    """Monta um livrinho e mostra o resumo. Devolve False se deu erro."""
    titulo_capa, trocas, faltando = fonte.adaptar(titulo)
    if trocas:
        print(f"Aviso: a fonte {fonte.arquivo.name} nao tem acentos; trocado {', '.join(trocas)}")
    if faltando:
        print(f"Aviso: a fonte {fonte.arquivo.name} nao tem estes caracteres: {' '.join(faltando)}")

    try:
        r = montar(paginas, saida, cfg, titulo_capa, fonte)
    except ValueError as e:
        print(f"Erro: {e}")
        return False

    print(f"  Entrada : {r.paginas} paginas + capa \"{titulo_capa}\"")
    print(f"  Saida   : {r.folhas} folha(s) = {r.folhas * 2} lados para imprimir")
    if r.brancas:
        print(f"            ({r.brancas} pagina(s) em branco, incluindo o verso da capa)")
    if r.sobra:
        print(f"            ({r.sobra // 4} retangulo(s) vazio(s) na ultima folha: pode descartar)")
    print(f"  Modo    : {cfg.modo} | papel {cfg.papel} | borda {cfg.borda}"
          f" | fonte {cfg.titulo_fonte} = {fonte.arquivo.name}")
    print(f"  Gerado  : {r.saida}")
    return True


if __name__ == "__main__":
    sys.exit(main())
