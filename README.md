# 📖 Livrinho

Transforma um PDF de páginas **verticais** em folhas **horizontais** prontas para
imprimir frente e verso, **recortar e grampear** como um mini livro.

Cada folha impressa leva **8 páginas de cada lado** (grade 4 × 2), ou seja,
**16 páginas por folha**.
A **última página** é sempre uma **capa** gerada com o título que você informar,
com o verso em branco.

```
        FRENTE (ímpares)                     VERSO (pares)
┌──────┬──────┬──────┬──────┐      ┌──────┬──────┬──────┬──────┐
│  1   │  3   │  5   │  7   │      │  8   │  6   │  4   │  2   │
├──────┼──────┼──────┼──────┤      ├──────┼──────┼──────┼──────┤
│  9   │  11  │  13  │  15  │      │  16  │  14  │  12  │  10  │
└──────┴──────┴──────┴──────┘      └──────┴──────┴──────┴──────┘
```

O verso sai espelhado de propósito: assim, depois de impresso, cada página par
fica exatamente atrás da ímpar anterior (o 2 atrás do 1, o 4 atrás do 3...).

---

## ✅ Requisitos

- Python 3.10 ou mais recente
- Bibliotecas `pypdf` e `reportlab`

```bash
pip install pypdf reportlab
```

## 🚀 Como usar

```bash
python main.py meu_arquivo.pdf "Título do Livro"
```

O **título é obrigatório**. Use aspas quando ele tiver espaços.

Para ver as fontes disponíveis para a capa e seus índices:

```bash
python main.py --fontes
```

O resultado é salvo na pasta **`livros/`**, com o nome tirado do título (veja abaixo).

Outras formas:

```bash
python main.py meu_arquivo.pdf "Título" -o saida.pdf          # escolhe o nome da saída
python main.py meu_arquivo.pdf "Título" -c outro_config.txt   # usa outra configuração
```

## 📁 Onde o livro é salvo

Todo livro gerado vai para a pasta `livros/`, na raiz do projeto. O nome do arquivo
vem do título:

- sem acentos e tudo em minúsculas;
- espaços viram `-`;
- sinais como `: ! ? , .` são removidos.

| Título                            | Arquivo                         |
|-----------------------------------|---------------------------------|
| `A Aventura do Pequeno Dragão`    | `a-aventura-do-pequeno-dragao.pdf` |
| `Contos: Volume 2!`               | `contos-volume-2.pdf`           |

Se já existir um arquivo com o mesmo nome, o novo é numerado e o antigo não é tocado:
`meu-livro.pdf` → `meu-livro-1.pdf` → `meu-livro-2.pdf`...

Para salvar em outro lugar, use `-o caminho/arquivo.pdf`.

## ⚙️ Configuração (`config.txt`)

Todas as opções de montagem ficam no `config.txt`, ao lado do `main.py`.
Basta abrir no Bloco de Notas, mudar o valor e salvar.

| Opção             | Valores                   | Padrão      | O que faz |
|-------------------|---------------------------|-------------|-----------|
| `modo`            | `corte` / `dobra`         | `corte`     | Forma de montar o livrinho (veja abaixo) |
| `borda`           | `curta` / `longa`         | `curta`     | Borda de virada escolhida na impressora |
| `papel`           | `A4` / `A3` / `Letter`    | `A4`        | Tamanho do papel da impressão |
| `margem_folha_mm` | número                    | `5`         | Faixa em branco nas bordas da folha (a impressora não imprime ali) |
| `espacamento_mm`  | número                    | `3`         | Folga entre o conteúdo e a linha de corte |
| `marcas_corte`    | `sim` / `nao`             | `sim`       | Desenha as linhas tracejadas de corte |
| `mesma_escala`    | `sim` / `nao`             | `nao`       | Só para PDFs com páginas de tamanhos diferentes: `nao` faz cada página ocupar todo o seu espaço; `sim` mantém a proporção do original |
| `titulo_tamanho_fonte` | número (mín. 8)      | `60`        | Tamanho máximo da fonte do título na capa |
| `titulo_fonte`    | índice (0, 1, 2...)       | `0`         | Qual fonte de `uteis/fontes` usar no título |
| `margem_encadernacao_mm` | número             | `6`         | Margem extra no lado do grampo/costura |
| `encadernacao`    | `grampo` / `costura`      | `grampo`    | Tipo de marcação na margem de encadernação |
| `pontos_encadernacao` | 0 a 20                | `2`         | Quantos grampos (ou furos) marcar; `0` = sem marcação |

Se o arquivo tiver algum erro, o programa mostra a linha e o motivo.
Se o `config.txt` não existir, valem os valores padrão.

## 🏷️ Capa

O programa cria uma página extra no **final** do livrinho, do mesmo tamanho das páginas do PDF,
com o título em **fonte grande** e **centralizado** no meio da página.

- Títulos longos são quebrados em várias linhas e a fonte diminui sozinha para caber.
- O verso da capa (a penúltima página) fica **sempre em branco**.
- Capa e verso ocupam 2 posições: o livrinho de 16 páginas leva **até 14 páginas** do PDF.
- Se o PDF tiver menos páginas, os espaços vazios ficam entre o conteúdo e a capa.
  No modo `corte`, as folhinhas totalmente em branco podem ser descartadas.
- A fonte vem da pasta `uteis/fontes` (padrão: **Alt System Code Bold**).

### 🔤 Fontes do título

- Coloque arquivos `.ttf` em `uteis/fontes/`.
- Cada fonte recebe um **índice a partir de 0**, pela **ordem em que chegou na pasta**
  (data de criação do arquivo): a mais antiga é `0`, a próxima `1`, e assim por diante.
- Escolha a fonte no `config.txt` com `titulo_fonte = <índice>`.
- `python main.py --fontes` mostra a lista com os índices.
- Para o título sair em negrito, use o arquivo **Bold** da fonte.
- Se a fonte não tiver alguma letra acentuada (á, ç, ã, ê...), o programa troca
  pela letra sem acento e avisa. A **Alt System Code Bold** não tem acentos, então
  "Dragão" vira "DRAGAO". Ela também desenha tudo em maiúsculas.

## 📎 Margem de encadernação

Cada página ganha uma margem extra **em um lado só**: o lado onde vai o grampo
ou a costura. O lado alterna entre as páginas:

| Página | Posição no livro aberto | Margem    |
|--------|-------------------------|-----------|
| ímpar  | lado direito            | esquerda  |
| par    | lado esquerdo           | direita   |

Assim, frente e verso de cada folhinha ficam com a margem na **mesma borda do papel**.

Na margem é desenhada a marcação de onde encadernar, conforme o `config.txt`:

- `encadernacao = grampo` desenha **traços** no formato do grampo.
- `encadernacao = costura` desenha **furos** ligados por um pontilhado (o caminho da linha).
- `pontos_encadernacao` define quantos grampos/furos marcar, distribuídos por igual na altura.
- `margem_encadernacao_mm` define a largura da margem.

No modo `corte`, a marcação fica no meio da faixa livre. No modo `dobra`, fica
em cima da dobra. Páginas em branco, como o verso da capa, não recebem marcação.

## ✂️ Modos de montagem

### `corte` (padrão): folhinhas soltas, grampo na lateral

- Frente da folha = páginas **ímpares**, verso = páginas **pares**.
- Recorte nas linhas tracejadas → 8 folhinhas.
- Empilhe na ordem (a do **1** por cima, depois 3, 5...) e grampeie na **borda esquerda**,
  em cima das marcações.

### `dobra`: estilo revistinha, grampo na dobra

- Recorte em **4 retângulos** (cada um com 2 páginas lado a lado).
- Encaixe um dentro do outro: o do 1 por fora, o do 7 no meio.
- Dobre ao meio (há tracinhos marcando a dobra) e grampeie **na dobra**.
- Neste modo cada lado mistura páginas pares e ímpares, porque é o que a dobra exige.

## 📄 PDFs com mais de 16 páginas

O programa cria **mais uma folha** com a mesma grade de 8 partes por lado.
As páginas que sobram ficam do **mesmo tamanho** das demais, e os espaços
vazios ficam em branco.

| Páginas no PDF (sem a capa) | Folhas geradas | Lados para imprimir |
|-----------------------------|----------------|---------------------|
| 1 a 14                      | 1              | 2                   |
| 15 a 30                     | 2              | 4                   |
| 31 a 46                     | 3              | 6                   |

- No modo `corte`, a numeração continua de uma folha para a outra. Junte
  todas as folhinhas em ordem e grampeie tudo junto.
- No modo `dobra`, todas as folhas formam **um único livro**. Encaixe os
  retângulos da folha 1 por fora e os das folhas seguintes por dentro.

## 🖨️ Na hora de imprimir

1. **Frente e verso** ativado
2. Orientação **paisagem**
3. **Virar na borda curta** (ou ajuste `borda = longa` no `config.txt`, se a impressora só tiver essa opção)
4. Tamanho **real / 100%**. Não use "ajustar à página".

> 💡 **Dica:** faça um teste com um PDF de páginas numeradas antes da versão
> final e confira se o 2 ficou atrás do 1. Cada impressora vira o papel de um jeito.

## 🗂️ Estrutura do projeto

```
livrinho/
├── main.py              ← ponto de entrada (linha de comando)
├── config.txt           ← suas configurações
├── README.md
├── livros/              ← livros gerados (nome = título)
├── uteis/
│   └── fontes/          ← fontes .ttf para o título (índice 0, 1, 2...)
└── src/
    ├── configuracao.py  ← lê e valida o config.txt
    ├── capa.py          ← cria a página de capa com o título
    ├── fontes.py        ← lista e carrega as fontes de uteis/fontes
    ├── arquivos.py      ← nome e local do arquivo gerado
    ├── ordem.py         ← decide qual página vai em cada posição da folha
    └── montagem.py      ← gera o PDF final e as linhas de corte
```
