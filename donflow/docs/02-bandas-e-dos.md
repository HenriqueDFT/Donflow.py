# 2. Bandas e densidade de estados

[Voltar ao início](../README.md) · Anterior: [Instalação](01-instalacao.md) · Próximo: [Estrutura e cargas](03-estrutura-e-cargas.md)

Neste guia você extrai uma PDOS, desenha bandas e junta as duas numa figura. Tudo usa os arquivos de [`exemplos/bandas_dos`](../exemplos/bandas_dos), então dá para seguir sem o SIESTA.

> Os dados são de um modelo simples de h-BN, não de um cálculo DFT. O modelo tem só um orbital p<sub>z</sub> por átomo e um gap de 4,6 eV no ponto K.

## O que são essas grandezas

- **Estrutura de bandas:** as energias permitidas para os elétrons ao longo de um caminho na zona de Brillouin.
- **DOS:** quantos estados existem em cada energia, somando todos os pontos k.
- **PDOS:** a parte da DOS que vem de cada elemento e orbital. Mostra quem forma as bandas perto do gap.
- **Nível de Fermi:** a referência de energia. Nos gráficos ele fica em zero.

## Extrair a PDOS

1. Na janela principal, abra **Extrair PDOS e DOS**.
2. Em **Procurar...**, escolha `exemplos/bandas_dos/hBN.PDOS`.
3. Em **Elementos**, digite `B, N`.
4. Dê um nome à pasta de saída, como `resultado_pdos`.
5. Clique em **Extrair PDOS Projetado** e depois em **Extrair TDOS**.

![Extração da PDOS do exemplo](telas/extrair-pdos.png)

A pasta de saída é criada no diretório de onde o Donflow foi aberto. Ela recebe um arquivo por orbital, como `B_2p_pdos.dat`, e o `TOTAL_DOS.dat`. No exemplo, os arquivos `2s` saem zerados, porque o modelo não tem orbitais s.

## Plotar a DOS

1. Abra **Plotagem DOS** e clique em **Seguir**.
2. Clique em **Carregar Nível de Fermi (.bands)** e escolha `hBN.bands`.
3. Clique em **Carregar Arquivos PDOS** e selecione os três arquivos da pasta `dos/`.
4. Clique numa curva da lista para mudar a cor e o nome. As cores iniciais são sorteadas.
5. Ajuste os eixos e exporte em PNG ou PDF.

![PDOS do modelo de h-BN](telas/plotagem-dos.png)

**Como ler:** abaixo de zero domina o nitrogênio, e acima domina o boro. A banda de valência está mais no N, e a de condução, mais no B. Entre elas a DOS é nula: é o gap.

## Plotar as bandas

Esta ferramenta usa dois arquivos **na mesma pasta**:

- o `.bands`, de onde saem o nível de Fermi e os pontos de alta simetria;
- o `bands.dat`, de onde saem as curvas, já com o Fermi em zero.

Para gerar o segundo a partir de um cálculo seu, use o `gnubands`, que acompanha o SIESTA. A opção `-F` desloca o Fermi para zero:

```bash
gnubands -F < sistema.bands > bands.dat
```

Com os arquivos prontos:

1. Abra **Plotagem Bandas** e clique em **Seguir**.
2. Clique em **Carregar Arquivos de Bandas** e escolha `hBN.bands`.
3. Defina o intervalo de energia, por exemplo de -9 a 9 eV.
4. Clique em **Plotar Bandas** e exporte em PNG, PDF ou SVG.

![Bandas do modelo de h-BN](telas/plotagem-bandas.png)

**Como ler:** o topo da valência e o fundo da condução estão no mesmo ponto, K, a -2,3 e +2,3 eV. O gap é direto e vale 4,6 eV.

Para comparar materiais, ponha cada um numa pasta própria, com o seu `.bands` e o seu `bands.dat`.

## Juntar bandas e DOS

1. Abra **Plotagem Combinada**.
2. Selecione o `hBN.bands`, o `bands.dat` e a pasta `dos/`.
3. Informe o intervalo de energia e clique em **Gerar Gráfico**.

![Bandas e DOS na mesma figura](telas/plotagem-combinada.png)

**Como ler:** os dois painéis dividem o eixo de energia. Os picos da DOS estão na altura do ponto M, onde as bandas ficam quase planas.

## O que pedir ao SIESTA

Para obter esses arquivos nos seus cálculos, inclua no `.fdf`. Os pontos k abaixo são de uma rede hexagonal, e os números são só um ponto de partida:

```
BandLinesScale  ReciprocalLatticeVectors
%block BandLines
 1   0.000000  0.000000  0.0  \Gamma
50   0.500000  0.000000  0.0  M
30   0.333333  0.333333  0.0  K
60   0.000000  0.000000  0.0  \Gamma
%endblock BandLines

%block ProjectedDensityOfStates
 -20.0  10.0  0.10  1000  eV
%endblock ProjectedDensityOfStates
```

Confira as coordenadas do ponto K na sua célula: elas mudam com o ângulo entre os vetores de rede.
