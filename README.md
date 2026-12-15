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

Quer páginas maiores? O modo `dobra_dupla` usa a folha em pé com **4 páginas por
lado**, cada uma com o dobro da área (veja **Modos de montagem**).

---

## ✅ Requisitos

- Python 3.10 ou mais recente
- Bibliotecas `pypdf` e `reportlab`

```bash
pip install pypdf reportlab
```

Opcional, só para usar `cortar_margem_branca = sim`:

```bash
pip install pymupdf numpy
```

Sem elas, o programa avisa e gera o livrinho sem cortar a margem.

## 🚀 Como usar

```bash
python main.py meu_arquivo.pdf "Título do Livro"
```

O **título é obrigatório**. Use aspas quando ele tiver espaços.

Para ver as fontes disponíveis para a capa e seus índices:

```bash
python main.py --fontes
```

O resultado é salvo na pasta **`livrinhos/`**, com o nome tirado do título (veja abaixo).

Outras formas:

```bash
python main.py meu_arquivo.pdf "Título" -o saida.pdf          # escolhe o nome da saída
python main.py meu_arquivo.pdf "Título" -c outro_config.txt   # usa outra configuração
```

## 📚 Dividir um volume em capítulos

Um PDF grande com vários capítulos pode virar **um livrinho por capítulo**.
Informe a página onde **começa cada capítulo** e a página onde **acaba o último**:

```
python main.py volume.pdf "Contos Esmagadores" --capitulos 5 27 49 --fim 70
```

| Capítulo | Páginas do PDF | Livrinho gerado |
|---|---|---|
| 1 | 5 a 26  | `contos-esmagadores-capitulo-1.pdf` |
| 2 | 27 a 48 | `contos-esmagadores-capitulo-2.pdf` |
| 3 | 49 a 70 | `contos-esmagadores-capitulo-3.pdf` |

- **Números de página:** os que o leitor de PDF mostra (a primeira página é a 1).
- **Páginas de fora:** as que vêm antes do primeiro capítulo (1 a 4, como capa e
  índice do volume) e depois do `--fim` (71 em diante) são ignoradas.
- **Onde salva:** numa pasta com o nome do volume, dentro de `livrinhos/`
  (ex.: `livrinhos/contos-esmagadores/`).
- **Capa de cada livrinho:** por padrão, "Título - Capitulo N". Para dar um
  nome a cada capítulo, use `--titulos`, um por capítulo, na mesma ordem:
  ```
  python main.py volume.pdf "Contos" --capitulos 5 27 49 --fim 70 --titulos "A Escuridao" "O Tunel" "Fim"
  ```
- Com `-o`, você escolhe outra pasta para salvar os capítulos.

### 🇯🇵 Mangá (`--manga`)
Mangá é lido da direita para a esquerda. Com `--manga`, o PDF inteiro é
**invertido antes do corte** e cada capítulo é montado de trás pra frente: a
última página do capítulo vira a página 1 do livrinho e a capa (última página)
fica do lado certo para quem lê mangá.

```
python main.py volume.pdf "Contos" --capitulos 5 27 49 --fim 70 --manga
```

Continue informando as páginas **como aparecem no PDF original**: o programa faz
a conta de trás pra frente sozinho. O `--manga` também funciona sem
`--capitulos`, para um livrinho só.

## 📁 Onde o livro é salvo

Todo livro gerado vai para a pasta `livrinhos/`, na raiz do projeto. O nome do arquivo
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

Para salvar em outro lugar, use `-o caminho/arquivo.pdf` (a pasta precisa já existir).

## ⚙️ Configuração (`config.txt`)

Todas as opções de montagem ficam no `config.txt`, ao lado do `main.py`.
Basta abrir no Bloco de Notas, mudar o valor e salvar.

| Opção             | Valores                   | Padrão      | O que faz |
|-------------------|---------------------------|-------------|-----------|
| `modo`            | `corte` / `dobra` / `dobra_pares` / `dobra_dupla` | `corte` | Forma de montar o livrinho (veja abaixo) |
| `borda`           | `longa` / `curta`         | `longa`     | Borda de virada escolhida na impressora. Verso de cabeça para baixo? Troque o valor |
| `papel`           | `A4` / `A3` / `Letter`    | `A4`        | Tamanho do papel da impressão |
| `margem_folha_mm` | número                    | `5`         | Faixa em branco nas bordas da folha, com contorno de corte. Com `0`, as linhas ficam nas posições exatas da folha |
| `ajuste_frente_x_mm` / `ajuste_frente_y_mm` | número (-20 a 20) | `0` | Calibração: desloca a frente para compensar a impressora |
| `ajuste_verso_x_mm` / `ajuste_verso_y_mm`   | número (-20 a 20) | `0` | Calibração: desloca o verso |
| `espacamento_mm`  | número                    | `3`         | Folga entre o conteúdo e a linha de corte |
| `marcas_corte`    | `sim` / `nao`             | `sim`       | Desenha as linhas tracejadas de corte (só na frente da folha). No `dobra_dupla`, desenha só tracinhos nas pontas das dobras |
| `cortar_margem_branca` | `sim` / `nao`        | `nao`       | Corta a moldura branca que já vem em volta das páginas do PDF. O desenho fica maior sem perder conteúdo. Precisa de `pymupdf` e `numpy` |
| `zoom_pagina_pct` | número (100 a 200)        | `100`       | Aumenta as páginas; o que passar do espaço é cortado por igual dos lados. Use para texto pequeno |
| `mesma_escala`    | `sim` / `nao`             | `nao`       | Só para PDFs com páginas de tamanhos diferentes: `nao` faz cada página ocupar todo o seu espaço; `sim` mantém a proporção do original |
| `titulo_tamanho_fonte` | número (mín. 8)      | `60`        | Tamanho máximo da fonte do título na capa |
| `titulo_fonte`    | índice (0, 1, 2...)       | `0`         | Qual fonte de `uteis/fontes` usar no título |
| `margem_encadernacao_mm` | número             | `6`         | Margem extra no lado do grampo/costura |
| `encadernacao`    | `grampo` / `costura`      | `grampo`    | Tipo de marcação na margem de encadernação |
| `pontos_encadernacao` | 0 a 20                | `2`         | Quantos grampos (ou furos) marcar; `0` = sem marcação |

Se o arquivo tiver algum erro, o programa mostra a linha e o motivo.
Se o `config.txt` não existir, valem os valores padrão.
Salve o arquivo em **UTF-8** (o padrão do Bloco de Notas no Windows 10/11);
em ANSI, um acento como em "não" impede a leitura.

## 🏷️ Capa

O programa cria uma página extra no **final** do livrinho, do mesmo tamanho das páginas do PDF,
com o título em **fonte grande** e **centralizado** no meio da página.

- Títulos longos são quebrados em várias linhas e a fonte diminui sozinha para caber.
- O verso da capa (a penúltima página) fica **sempre em branco**.
- Capa e verso ocupam 2 posições: o livrinho de 16 páginas leva **até 14 páginas** do PDF
  (no `dobra_dupla`, a primeira folha leva até 6).
- Se o PDF tiver menos páginas, os espaços vazios ficam entre o conteúdo e a capa.
  No modo `corte`, as folhinhas totalmente em branco podem ser descartadas.
- A fonte vem da pasta `uteis/fontes` (padrão: **Alt System Code Bold**).

### 🔤 Fontes do título

- Coloque arquivos `.ttf` em `uteis/fontes/`. Arquivos `.otf` só funcionam se forem
  do tipo TrueType (os do tipo CFF são recusados com aviso).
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

Nos modos `corte` e `dobra_pares`, a marcação fica no meio da faixa livre ao lado
do corte ou da dobra. Nos modos `dobra` e `dobra_dupla`, fica em cima da dobra da lombada. Páginas em branco, como o verso da capa, não recebem marcação.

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
- Como tudo vira um caderno só, o livro é completado até múltiplo de 16 páginas e as
  páginas em branco se espalham pelos retângulos de fora (num capítulo de 22 páginas,
  metade de 5 retângulos fica vazia). Para evitar isso, use `dobra_pares`.

### `dobra_pares`: dobra cada retângulo e empilha as dobras

- Recorte em **4 retângulos**, como no `dobra`, mas cada retângulo leva **4 páginas
  seguidas** (o primeiro tem 1 a 4, o segundo 5 a 8...).
- Dobre cada retângulo ao meio, **com o lado das linhas de corte para fora**.
- Empilhe as dobras em ordem (a das páginas 1 a 4 em cima). Na folha, a ordem é: em
  cima à esquerda, em cima à direita, embaixo à esquerda, embaixo à direita, e segue
  na próxima folha.
- Grampeie ou costure a pilha **perto da dobra**, em cima das marcações. Elas ficam
  dos dois lados da dobra e coincidem quando o retângulo está dobrado.
- O livro só é completado até múltiplo de 4 páginas. Os retângulos que sobram na
  última folha saem **vazios** e podem ser descartados (o programa avisa quantos).

### `dobra_dupla`: folha em pé, 2 dobras, corta só a primeira dobra

Cada página fica com o **dobro da área** (no A4, ~105 × 148 mm em vez de ~74 × 105 mm),
bom para mangá. Em troca, cada folha leva 8 páginas em vez de 16.

```
  LADO DOS TRACINHOS (de dentro)      OUTRO LADO (visto por trás)
┌─────────┬─────────┐            ┌─────────┬─────────┐
│  3 (↓)  │  6 (↓)  │            │  5 (↓)  │  4 (↓)  │   ↓ = de cabeça para baixo
├─────────┼─────────┤            ├─────────┼─────────┤
│    2    │    7    │            │    8    │    1    │
└─────────┴─────────┘            └─────────┴─────────┘
```

As páginas de cima saem invertidas de propósito: a primeira dobra as desvira.
O exemplo é de um livrinho de 8 páginas; com mais folhas os números mudam, mas o
jeito de dobrar é sempre o mesmo:

1. Segure a folha **em pé**, pelo lado dos tracinhos de dobra, com as páginas em pé
   embaixo, viradas para você.
2. **Dobra 1:** traga a metade de cima para baixo, sobre você.
3. Gire o papel dobrado **90° para a direita** (a dobra 1 fica do lado direito).
   Este é o passo que não pode inverter: girando para a esquerda, a ordem sai errada.
4. **Dobra 2:** traga de novo a metade de cima para baixo.
5. Gire para a dobra 2 ficar à esquerda: ela é a lombada, e a página 1 fica na sua frente.
6. **Corte só a dobra 1** (agora em cima) para soltar as páginas.
7. Com mais de uma folha, corte cada uma e encaixe no meio da anterior (a folha 1 por
   fora). Grampeie ou costure tudo junto na lombada.

O programa mostra esse passo a passo no fim de cada geração.

## 📄 PDFs com mais de 16 páginas

O programa cria **mais uma folha** com a mesma grade de 8 partes por lado
(no `dobra_dupla`, 4 partes por lado: veja a tabela de baixo).
As páginas que sobram ficam do **mesmo tamanho** das demais, e os espaços
vazios ficam em branco.

| Páginas no PDF (sem a capa) | Folhas geradas | Lados para imprimir |
|-----------------------------|----------------|---------------------|
| 1 a 14                      | 1              | 2                   |
| 15 a 30                     | 2              | 4                   |
| 31 a 46                     | 3              | 6                   |

No `dobra_pares`, a quantidade de folhas é a mesma da tabela de cima, mas os
retângulos que sobram na última folha saem inteiros em branco.

No `dobra_dupla` (8 páginas por folha):

| Páginas no PDF (sem a capa) | Folhas geradas | Lados para imprimir |
|-----------------------------|----------------|---------------------|
| 1 a 6                       | 1              | 2                   |
| 7 a 14                      | 2              | 4                   |
| 15 a 22                     | 3              | 6                   |

- No modo `corte`, a numeração continua de uma folha para a outra. Junte
  todas as folhinhas em ordem e grampeie tudo junto.
- No modo `dobra`, todas as folhas formam **um único livro**. Encaixe os
  retângulos da folha 1 por fora e os das folhas seguintes por dentro.

## 🖨️ Na hora de imprimir

1. **Frente e verso** ativado
2. Orientação **paisagem** (`corte`, `dobra` e `dobra_pares`) ou **retrato** (`dobra_dupla`)
3. **Virar na borda longa**, que é o padrão da maioria das impressoras (combina com `borda = longa`)
4. Tamanho **real / 100%**. Não use "ajustar à página".
5. Para mangá e quadrinhos em preto e branco: **escala de cinza** e qualidade **alta**.

### Verso de cabeça para baixo?
Troque o `borda` no `config.txt` (`longa` ↔ `curta`), gere de novo e imprima
**com a mesma configuração** da impressora. O verso passa a sair na posição certa.

### 🎯 Linhas de corte fora do centro? Calibre a impressora
Com `margem_folha_mm = 0`, as linhas de corte ficam no PDF nas posições exatas
(1/4, 1/2 e 3/4 da largura e metade da altura). No papel elas podem sair alguns milímetros
deslocadas, porque toda impressora puxa o papel com uma pequena folga. Para
compensar, faça a calibração **uma vez** por impressora:

1. Gere a folha de calibração:
   ```
   python main.py --calibrar
   ```
2. Imprima `livrinhos/calibracao.pdf` frente e verso, **tamanho real (100%)**.
3. Dobre a folha exatamente ao meio, alinhando as bordas, e leia o número onde
   a dobra cruza a régua (cada tracinho = 1 mm). Faça isso nos dois sentidos e
   nos dois lados (FRENTE e VERSO).
4. Copie os números, com o sinal, no `config.txt`:
   ```
   ajuste_frente_x_mm = 2
   ajuste_frente_y_mm = -1
   ajuste_verso_x_mm = -2
   ajuste_verso_y_mm = 1
   ```
A partir daí, todo livrinho sai com as linhas no centro real do papel e as
páginas ficam do mesmo tamanho, mesmo com `margem_folha_mm = 0`.

A folha de calibração sai na orientação do `modo` do `config.txt` (em pé no
`dobra_dupla`, deitada nos outros). A calibração vale para uma orientação só: ao
trocar entre `dobra_dupla` e os outros modos, calibre de novo.

> O PDF gerado já avisa o leitor de PDF para imprimir em tamanho real e frente
> e verso na borda certa. Se o seu leitor ainda mostrar "Ajustar à página",
> troque para "Tamanho real": ajustar encolhe a folha e tira as linhas do lugar.

### Qualidade da impressão
O programa não recomprime nada: as imagens do PDF entram no livrinho
exatamente como estão no original. A nitidez final depende da resolução do PDF
de origem. Se o PDF já tem imagens pequenas (de site, por exemplo), elas saem
com essa mesma qualidade.

> 💡 **Dica:** faça um teste com um PDF de páginas numeradas antes da versão
> final e confira se o 2 ficou atrás do 1. Cada impressora vira o papel de um jeito.

## 🗂️ Estrutura do projeto

```
livrinho/
├── main.py              ← ponto de entrada (linha de comando)
├── config.txt           ← suas configurações
├── README.md
├── LICENSE
├── livrinhos/           ← livros gerados (nome = título)
├── uteis/
│   └── fontes/          ← fontes .ttf para o título (índice 0, 1, 2...)
└── src/
    ├── configuracao.py  ← lê e valida o config.txt
    ├── capa.py          ← cria a página de capa com o título
    ├── fontes.py        ← lista e carrega as fontes de uteis/fontes
    ├── calibracao.py    ← folha de calibração da impressora (--calibrar)
    ├── capitulos.py     ← divide o PDF em capítulos e inverte para mangá
    ├── bordas.py        ← corta a margem branca das páginas originais
    ├── arquivos.py      ← nome e local do arquivo gerado
    ├── ordem.py         ← decide qual página vai em cada posição da folha
    └── montagem.py      ← gera o PDF final e as linhas de corte
```
