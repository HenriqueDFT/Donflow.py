<a name="top"></a>
<p align="center"><img src="docs/imagens/banner.svg" alt="Donflow: do .fdf ao gráfico, oito ferramentas para cálculos DFT com o SIESTA" width="100%"></p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white" alt="Python 3">
  <img src="https://img.shields.io/badge/SIESTA-4.1.5-2E7D32" alt="SIESTA 4.1.5">
  <img src="https://img.shields.io/badge/Testado_no-Linux-5D6D7E?logo=linux&logoColor=white" alt="Testado no Linux">
  <a href="#-registro-de-software"><img src="https://img.shields.io/badge/INPI-BR512025006093--9-F9A825" alt="Registro INPI BR512025006093-9"></a>
</p>

<p align="center">
  <a href="#-comece-em-5-minutos"><b>🚀 Começar</b></a> ·
  <a href="#-ferramentas"><b>🧰 Ferramentas</b></a> ·
  <a href="#-aprenda-passo-a-passo"><b>📚 Guias</b></a> ·
  <a href="#-autores"><b>👥 Autores</b></a> ·
  <a href="#-como-citar"><b>📝 Citar</b></a>
</p>

O **Donflow** reúne programas gráficos para preparar, executar e analisar cálculos feitos com o [SIESTA](https://siesta-project.org). Ele nasceu no Grupo de Nanofísica Computacional (GNC) da Universidade Federal do Piauí, para o estudo de nanomateriais e de sua resposta a campos elétricos.

<p align="center"><img src="docs/imagens/demo.gif" alt="Demonstração: extração da PDOS, gráficos de bandas e DOS, e série de campos elétricos" width="820"></p>
<p align="center"><sub>Telas reais do programa, com os <a href="exemplos/README.md">dados de exemplo</a> do repositório.</sub></p>

## 🧭 O que você quer fazer?

| Eu quero... | Use | Aprenda |
|---|---|---|
| ver o gap e a forma das bandas | 📉 Plotagem Bandas | [Guia 2](docs/02-bandas-e-dos.md#plotar-as-bandas) |
| saber qual elemento domina perto do nível de Fermi | 🔍 Extrair PDOS e DOS | [Guia 2](docs/02-bandas-e-dos.md#extrair-a-pdos) |
| montar uma figura com bandas e DOS | 📊 Plotagem Combinada | [Guia 2](docs/02-bandas-e-dos.md#juntar-bandas-e-dos) |
| medir ligações e distância entre camadas | 🏗️ Relatório Estrutural | [Guia 3](docs/03-estrutura-e-cargas.md#relatório-estrutural) |
| saber quem cede e quem recebe elétrons | 🔢 Extrair Cargas | [Guia 3](docs/03-estrutura-e-cargas.md#extrair-cargas) |
| aplicar campo elétrico e comparar os resultados | ⚡ Cálculo de Campo Elétrico | [Guia 4](docs/04-campo-eletrico.md) |

## 🔄 Como tudo se conecta

```mermaid
flowchart LR
  F([".fdf + .psf"]) --> O["⚡ OMNI<br>uma pasta por campo"]
  O --> S{{"SIESTA"}}
  S -->|".out .xyz .bands"| R["📋 Resultados de Campo"]
  S -->|".PDOS"| P["🔍 Extrair PDOS e DOS"]
  S -->|".bands"| B["📉 Plotagem Bandas"]
  S -->|".xyz .bands"| L["🏗️ Relatório Estrutural"]
  S -->|".out"| Q["🔢 Extrair Cargas"]
  P -->|".dat"| D["📈 Plotagem DOS"]
  P -->|".dat"| J["📊 Plotagem Combinada"]
  S -->|".bands"| J
  classDef entrada fill:#f5b041,stroke:#b9770e,color:#1c2833
  classDef motor fill:#2c3e50,stroke:#1c2833,color:#ffffff
  classDef ferramenta fill:#3498db,stroke:#21618c,color:#ffffff
  class F entrada
  class S motor
  class O,R,P,B,L,Q,D,J ferramenta
```

## 🧰 Ferramentas

**Clique numa ferramenta para ver a tela, os arquivos e os passos.**

### Campo elétrico

<details>
<summary><b>⚡ Cálculo de Campo Elétrico</b>: roda uma série de cálculos com campo externo</summary>
<br>

<p align="center"><img src="docs/telas/omni.png" alt="Tela da ferramenta Cálculo de Campo Elétrico" width="760"></p>

**Entrada:** `.fdf` e pseudopotenciais `.psf`<br>
**Saída:** uma pasta por campo

1. Crie uma sessão no gerenciador. O **OMNI** (*Orchestrated Modeling of Nanomaterials under electric-field Influence*) abre em seguida.
2. Escolha o `.fdf`, o `siesta.py` e os `.psf`.
3. Defina início, fim e passo em X, Y ou Z e clique em **Gerar Campos**.
4. Clique em **Preparar Arquivos** e depois em **Executar Cálculos**. Cada cálculo parte da geometria final do anterior.

[Ver o guia completo →](docs/04-campo-eletrico.md)

</details>

<details>
<summary><b>📋 Resultados de Campo</b>: reúne a série numa tabela e desenha os gráficos</summary>
<br>

<p align="center"><img src="docs/telas/campo-energia.png" alt="Tela da ferramenta Resultados de Campo" width="760"></p>

**Entrada:** pasta da série de cálculos<br>
**Saída:** CSV e gráficos

1. Adicione a pasta da série.
2. Clique em **Gerar Catálogo CSV**. Ele traz energia total, nível de Fermi, dipolo, gap e distâncias.
3. Clique em **Visualizar Gráficos em Abas**.

[Ver o guia completo →](docs/04-campo-eletrico.md)

</details>

### Estrutura eletrônica

<details>
<summary><b>🔍 Extrair PDOS e DOS</b>: separa a densidade de estados por elemento e orbital</summary>
<br>

<p align="center"><img src="docs/telas/extrair-pdos.png" alt="Tela da ferramenta Extrair PDOS e DOS" width="760"></p>

**Entrada:** `.PDOS`<br>
**Saída:** um `.dat` por orbital e a DOS total

1. Selecione o arquivo `.PDOS`.
2. Digite os elementos, como `B, N`.
3. Clique em **Extrair PDOS Projetado** ou em **Extrair TDOS**.

[Ver o guia completo →](docs/02-bandas-e-dos.md)

</details>

<details>
<summary><b>📈 Plotagem DOS</b>: sobrepõe várias curvas de PDOS</summary>
<br>

<p align="center"><img src="docs/telas/plotagem-dos.png" alt="Tela da ferramenta Plotagem DOS" width="760"></p>

**Entrada:** `.dat` e, para o nível de Fermi, `.bands`<br>
**Saída:** PNG ou PDF

1. Carregue o nível de Fermi do `.bands`.
2. Carregue os arquivos `.dat`.
3. Mude cores, nomes e eixos, e exporte.

[Ver o guia completo →](docs/02-bandas-e-dos.md)

</details>

<details>
<summary><b>📉 Plotagem Bandas</b>: desenha uma ou mais estruturas de bandas</summary>
<br>

<p align="center"><img src="docs/telas/plotagem-bandas.png" alt="Tela da ferramenta Plotagem Bandas" width="760"></p>

**Entrada:** `.bands` e `bands.dat`, na mesma pasta<br>
**Saída:** PNG, PDF ou SVG

1. Carregue o arquivo `.bands`.
2. Ajuste o intervalo de energia.
3. Clique em **Plotar Bandas** e exporte.

[Ver o guia completo →](docs/02-bandas-e-dos.md)

</details>

<details>
<summary><b>📊 Plotagem Combinada</b>: põe bandas e DOS na mesma figura</summary>
<br>

<p align="center"><img src="docs/telas/plotagem-combinada.png" alt="Tela da ferramenta Plotagem Combinada" width="760"></p>

**Entrada:** `.bands`, `bands.dat` e a pasta com a DOS<br>
**Saída:** PNG ou PDF

1. Selecione os dois arquivos de bandas.
2. Selecione a pasta com os `.dat` da DOS.
3. Informe o intervalo de energia e clique em **Gerar Gráfico**.

[Ver o guia completo →](docs/02-bandas-e-dos.md)

</details>

### Estrutura e cargas

<details>
<summary><b>🏗️ Relatório Estrutural</b>: mede distâncias e gap, e gera um PDF</summary>
<br>

<p align="center"><img src="docs/telas/relatorio-estrutural.png" alt="Tela da ferramenta Relatório Estrutural" width="760"></p>

**Entrada:** `.xyz` e `.bands`<br>
**Saída:** PDF

1. Escolha a aba: camadas, átomos ou gap.
2. Selecione o arquivo e calcule.
3. Gere o PDF com os resultados.

[Ver o guia completo →](docs/03-estrutura-e-cargas.md)

</details>

<details>
<summary><b>🔢 Extrair Cargas</b>: lê cargas de Mulliken, Hirshfeld e Voronoi</summary>
<br>

<p align="center"><img src="docs/telas/extrair-cargas-atomos.png" alt="Tela da ferramenta Extrair Cargas" width="760"></p>

**Entrada:** `.out`<br>
**Saída:** Excel, PDF ou CSV, no modo Pasta Mestre

1. Escolha um arquivo ou uma pasta inteira.
2. Informe o tipo de sistema: monocamada, bicamada, multicamada ou nanotubo.
3. Clique em **EXECUTAR ANÁLISE** e veja as cargas por camada e por átomo.

[Ver o guia completo →](docs/03-estrutura-e-cargas.md)

</details>

## 🚀 Comece em 5 minutos

Você não precisa do SIESTA para este teste.

**1. Instale** (Ubuntu ou Debian):

```bash
sudo apt install git python3-tk python3-venv
git clone https://github.com/HenriqueDFT/donflow.git
cd donflow
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**2. Abra o programa:**

```bash
python Donflow.py
```

**3. Faça o primeiro gráfico.** Abra **Plotagem Combinada** e selecione, em `exemplos/bandas_dos`:

- [ ] o arquivo `hBN.bands`
- [ ] o arquivo `bands.dat`
- [ ] a pasta `dos`

Use o intervalo de -9 a 9 eV e clique em **Gerar Gráfico**.

<details>
<summary><b>👀 Ver o resultado esperado</b></summary>
<br>
<p align="center"><img src="docs/telas/plotagem-combinada.png" alt="Bandas e DOS do modelo de h-BN" width="760"></p>

O gap é direto, no ponto K, e vale 4,6 eV. Abaixo do nível de Fermi domina o nitrogênio; acima, o boro.

</details>

<details>
<summary><b>🧠 Teste seu entendimento</b></summary>
<br>

Olhe a figura acima e tente responder antes de abrir cada resposta.

<details>
<summary>Por que os picos da DOS aparecem perto de ±3,3 eV?</summary>
<br>

É a energia das bandas no ponto M, onde elas ficam quase planas. Muitos pontos k têm quase a mesma energia, e os estados se acumulam ali.

</details>

<details>
<summary>Este material seria condutor ou isolante?</summary>
<br>

Isolante. O nível de Fermi está dentro de um gap de 4,6 eV, e a DOS é nula ali.

</details>

<details>
<summary>De qual átomo sai o elétron excitado do topo da valência para o fundo da condução?</summary>
<br>

Principalmente do nitrogênio, e vai para o boro. A PDOS mostra que o N domina a valência e o B domina a condução.

</details>

</details>

<details>
<summary><b>🖥️ Vou rodar cálculos: o que mais preciso?</b></summary>
<br>

O comando `siesta` precisa estar no `PATH`. O SIESTA e os pseudopotenciais não acompanham este repositório.

O Donflow foi usado com o **SIESTA 4.1.5**, compilado com GNU Fortran 11.4.0 no Ubuntu 22.04, e o `siesta.py` executa o cálculo sem MPI. As ferramentas leem os textos que essa versão escreve no `.out`. Em outras versões, confira os resultados antes de usá-los.

</details>

## 📚 Aprenda passo a passo

| | Guia | O que você aprende |
|:-:|---|---|
| 1 | [Instalação](docs/01-instalacao.md) | Instalar o Donflow e conferir o SIESTA |
| 2 | [Bandas e DOS](docs/02-bandas-e-dos.md) | Extrair a PDOS, plotar bandas e interpretar os gráficos |
| 3 | [Estrutura e cargas](docs/03-estrutura-e-cargas.md) | Medir distâncias e ler cargas atômicas |
| 4 | [Campo elétrico](docs/04-campo-eletrico.md) | Rodar uma série de campos e reunir os resultados |
| 5 | [Problemas comuns](docs/05-problemas-comuns.md) | Resolver erros e conhecer as limitações |

> [!WARNING]
> O cálculo automático do gap pode sair errado, conforme o nível de Fermi. Confira sempre no gráfico de bandas e leia as [limitações conhecidas](docs/05-problemas-comuns.md#limitações-conhecidas) antes de publicar um resultado.

<details>
<summary><b>📁 Estrutura do projeto</b></summary>

```text
Donflow.py            janela principal
requirements.txt      dependências
docs/                 guias e imagens
exemplos/             arquivos para treinar, sem SIESTA
scripts/              uma ferramenta por arquivo
  control.py          gerenciador de sessões
  OMNI.py             séries de cálculos com campo elétrico
  siesta.py           executa um cálculo do SIESTA
  tabel_2.py          resultados de campo
  orbi.py             extração de PDOS e DOS (usa core/ e gui/)
  view.py             plotagem de DOS
  bando.py            plotagem de bandas
  bandos-plot.py      plotagem combinada
  layer.py            relatório estrutural
  charges.py          extração de cargas
  imagens/            logos e QR code
```

</details>

## 👥 Autores

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>Henrique Lago Liberato</h3>
      <p>Físico formado pela UFPI e mestrando em Física na mesma universidade. Desenvolveu o Donflow no Grupo de Nanofísica Computacional (GNC).</p>
      <p>
        📄 <a href="https://busca-cv-lattes.cnpq.br/curriculo/7679754814514224">Currículo Lattes</a><br>
        💻 <a href="https://github.com/HenriqueDFT">@HenriqueDFT</a><br>
        ✉️ <a href="mailto:henrique.liberato@ufpi.edu.br">henrique.liberato@ufpi.edu.br</a>
      </p>
    </td>
    <td width="50%" valign="top">
      <h3>Prof. Dr. Ramon Sampaio Ferreira</h3>
      <p>Docente do Departamento de Física da UFPI e orientador do projeto. É doutor em Física pela Universidade Federal do Ceará, com estágio sanduíche na Université Claude Bernard Lyon 1. Estuda nanoestruturas sob pressão e temperatura extremas com DFT e dinâmica molecular.</p>
      <p>
        📄 <a href="https://busca-cv-lattes.cnpq.br/curriculo/2876521599114637">Currículo Lattes</a><br>
        🏛️ <a href="https://sigaa.ufpi.br/sigaa/public/docente/portal.jsf?siape=1340442">Página no SIGAA</a><br>
        🎓 <a href="https://scholar.google.com/citations?user=1ZylOdYAAAAJ">Google Acadêmico</a>
      </p>
    </td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center"><img src="docs/imagens/nanomaterial.png" alt="Logotipo do GNC: folhas de grafeno e uma nanoestrutura" width="130"><br><sub>Grupo de Nanofísica Computacional</sub></td>
    <td align="center"><a href="https://instagram.com/nanofisica"><img src="docs/imagens/qrcode-instagram.png" alt="QR code do Instagram do GNC, @nanofisica" width="130"></a><br><sub><a href="https://instagram.com/nanofisica">@nanofisica</a></sub></td>
    <td align="center"><img src="docs/imagens/ufpi.png" alt="Logotipo da Universidade Federal do Piauí" width="190"><br><sub>Universidade Federal do Piauí</sub></td>
  </tr>
</table>

## 🏅 Registro de software

O Donflow é um programa de computador registrado no Instituto Nacional da Propriedade Industrial (INPI), processo **BR512025006093-9**.

<details>
<summary><b>Ver os dados e o certificado</b></summary>
<br>

| Campo | Registro |
|---|---|
| Processo | BR512025006093-9 |
| Título | Donflow |
| Titular | Universidade Federal do Piauí |
| Autores | Henrique Lago Liberato e Ramon Sampaio Ferreira |
| Criação e publicação | 14/11/2025 |
| Expedição do certificado | 02/12/2025 |
| Linguagens | Python e JSON |

<p align="center"><img src="docs/registro-inpi.png" alt="Certificado de registro do Donflow no INPI, processo BR512025006093-9" width="534"></p>

</details>

## 📝 Como citar

> LIBERATO, H. L.; FERREIRA, R. S. **Donflow**. Titular: Universidade Federal do Piauí. Programa de computador. Registro INPI BR512025006093-9, 2025.

<details>
<summary><b>Copiar em BibTeX</b></summary>

```bibtex
@misc{donflow2025,
  author       = {Liberato, Henrique Lago and Ferreira, Ramon Sampaio},
  title        = {Donflow},
  year         = {2025},
  howpublished = {Programa de computador. Titular: Universidade Federal do Piau{\'i}},
  note         = {Registro INPI BR512025006093-9},
  url          = {https://github.com/HenriqueDFT/donflow}
}
```

</details>

## 📜 Licença

A titular dos direitos é a Universidade Federal do Piauí. O cabeçalho de `scripts/OMNI.py` indica a [Apache License 2.0](LICENSE). Para usar, modificar ou redistribuir os demais arquivos, consulte os autores.

<p align="center"><a href="#top">⬆️ Voltar ao topo</a></p>
# Donflow

**Do `.fdf` ao gráfico: oito ferramentas para cálculos DFT com o SIESTA, numa só janela.**

O Donflow reúne programas gráficos para preparar, executar e analisar cálculos feitos com o [SIESTA](https://siesta-project.org). Ele nasceu no Grupo de Nanofísica Computacional (GNC) da Universidade Federal do Piauí, para o estudo de nanomateriais e de sua resposta a campos elétricos.

![Janela principal do Donflow](docs/donflow.png)

## Por que usar

Uma série de cálculos com campo elétrico exige editar um `.fdf` para cada valor de campo, reaproveitar a geometria relaxada do ponto anterior, acompanhar as execuções e depois recolher os resultados de dezenas de pastas. O Donflow faz esse trabalho pela interface gráfica, sem escrever scripts.

As ferramentas de análise também servem para qualquer cálculo do SIESTA, com ou sem campo elétrico.

## O que ele faz

### Cálculos com campo elétrico

- **Cálculo de Campo Elétrico:** abre o gerenciador de sessões do **OMNI** (*Orchestrated Modeling of Nanomaterials under electric-field Influence*). Você define início, fim e passo do campo em X, Y e Z, e o OMNI cria uma pasta por campo e executa os cálculos em sequência. Cada um parte da geometria final do anterior.
- **Resultados de Campo:** percorre as pastas dos cálculos e reúne num CSV a energia total, o nível de Fermi, o dipolo, o gap e as distâncias. Também desenha essas propriedades em função do campo aplicado.

### Estrutura eletrônica

- **Extrair PDOS e DOS:** lê o arquivo `.PDOS` e separa a densidade de estados por elemento e orbital, além da DOS total.
- **Plotagem DOS:** sobrepõe várias curvas de PDOS, alinhadas pelo nível de Fermi.
- **Plotagem Bandas:** desenha uma ou mais estruturas de bandas, com os pontos de alta simetria.
- **Plotagem Combinada:** coloca bandas e densidade de estados na mesma figura.

### Estrutura e cargas

- **Relatório Estrutural:** calcula a distância entre camadas, as distâncias atômicas e o gap, e gera um relatório em PDF.
- **Extrair Cargas:** lê as cargas de Mulliken, Hirshfeld e Voronoi, por átomo e por camada, em um arquivo ou em uma pasta inteira. Atende monocamadas, bicamadas, multicamadas e nanotubos.

## Arquivos de entrada e saída

| Ferramenta | Entrada | Saída |
|---|---|---|
| Cálculo de Campo Elétrico | `.fdf`, `.psf` | uma pasta por campo |
| Resultados de Campo | pastas de cálculo | CSV e gráficos |
| Extrair PDOS e DOS | `.PDOS` | `.dat` |
| Plotagem DOS | `.dat`, `.bands` | PNG, PDF |
| Plotagem Bandas | `.bands` | PNG, PDF, SVG |
| Plotagem Combinada | `.bands`, `.dat` | PNG, PDF |
| Relatório Estrutural | `.xyz`, `.bands` | PDF |
| Extrair Cargas | `.out` | Excel, PDF, CSV |

## Instalação

Requer Python 3 com Tk. No Ubuntu ou Debian:

```bash
sudo apt install python3-tk python3-venv
git clone https://github.com/HenriqueDFT/donflow.git
cd donflow
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Para executar cálculos, o comando `siesta` precisa estar no `PATH`. As ferramentas de análise funcionam sem ele. O SIESTA e os pseudopotenciais não acompanham este repositório.

## Primeiros passos

```bash
python3 Donflow.py
```

Clique na ferramenta desejada. Cada uma abre em janela própria e também pode ser iniciada sozinha, por exemplo com `python scripts/view.py`.

Para rodar uma série com campo elétrico:

1. Abra **Cálculo de Campo Elétrico** e crie uma sessão.
2. No OMNI, escolha o `.fdf`, o `siesta.py` (em `scripts/`) e os pseudopotenciais `.psf`.
3. Defina os campos e clique em **Gerar Campos**.
4. Clique em **Preparar Arquivos** e depois em **Executar Cálculos**.
5. Ao terminar, abra **Resultados de Campo** e selecione a pasta da série.

## Estrutura do projeto

```
Donflow.py            janela principal
requirements.txt      dependências
docs/                 imagens da documentação
scripts/              uma ferramenta por arquivo
  control.py          gerenciador de sessões
  OMNI.py             séries de cálculos com campo elétrico
  siesta.py           executa um cálculo do SIESTA
  tabel_2.py          resultados de campo
  orbi.py             extração de PDOS e DOS (usa core/ e gui/)
  view.py             plotagem de DOS
  bando.py            plotagem de bandas
  bandos-plot.py      plotagem combinada
  layer.py            relatório estrutural
  charges.py          extração de cargas
  imagens/            logos e QR code
```

## Autoria e contato

Desenvolvido por **Henrique Lago Liberato** no Grupo de Nanofísica Computacional (GNC) da UFPI, sob orientação do Prof. Dr. Ramon Sampaio Ferreira.

Dúvidas, sugestões e colaborações: henrique.liberato@ufpi.edu.br · Instagram [@nanofisica](https://instagram.com/nanofisica)

## Licença

`scripts/OMNI.py` é distribuído sob a [Apache License 2.0](LICENSE). Os demais arquivos: © 2025 Henrique L. Liberato.
