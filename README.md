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
