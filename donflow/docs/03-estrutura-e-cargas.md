# 3. Estrutura e cargas

[Voltar ao início](../README.md) · Anterior: [Bandas e DOS](02-bandas-e-dos.md) · Próximo: [Campo elétrico](04-campo-eletrico.md)

Os exemplos estão em [`exemplos/estrutura_cargas`](../exemplos/estrutura_cargas): uma bicamada de h-BN com quatro átomos. As cargas foram inventadas para o exercício.

## Relatório Estrutural

A ferramenta tem três abas:

| Aba | Arquivo | Resultado no exemplo |
|---|---|---|
| Distância entre Camadas | `hBN_bicamada.xyz` | 3,3300 Å |
| Distâncias entre Átomos | `hBN_bicamada.xyz` | ligação B-N de 1,4457 Å |
| Cálculo de Gap | `exemplos/bandas_dos/hBN.bands` | 4,6000 eV |

Em cada aba, selecione o arquivo e clique no botão de calcular. Ao final, gere o PDF, que reúne os três resultados com nome, cargo e orientador.

![Distâncias entre átomos da bicamada](telas/relatorio-estrutural.png)

**Cuidados:**

- A distância entre camadas usa a média de z dos **dois primeiros** e dos **dois últimos** átomos do arquivo. Ordene o `.xyz` por camada.
- As distâncias não consideram as imagens periódicas. Uma ligação que atravessa a borda da célula não aparece.
- Confira o gap antes de usá-lo: ele pode sair errado, conforme o nível de Fermi. Veja [Limitações conhecidas](05-problemas-comuns.md#limitações-conhecidas).

## Extrair Cargas

1. Abra **Extrair Cargas** e escolha `hBN_bicamada.out`.
2. Em **Tipo de Sistema**, deixe `bicamada`.
3. Clique em **EXECUTAR ANÁLISE**.

![Cargas por camada](telas/extrair-cargas.png)

A primeira aba soma as cargas de cada camada. A segunda mostra átomo por átomo:

![Cargas por átomo](telas/extrair-cargas-atomos.png)

**Como ler:** `Q Mulliken` é o número de elétrons no átomo. `ΔQ` é a valência menos esse número: positivo quer dizer que o átomo **perdeu** elétrons. No exemplo, o boro cede cerca de 0,3 elétron ao nitrogênio, e a camada 1 cede 0,02 elétron à camada 2.

Os três métodos dividem a densidade eletrônica de formas diferentes, então os valores não coincidem. Compare sempre o mesmo método entre sistemas. A carga de Mulliken é a que mais depende da base.

Para exportar em Excel, PDF ou CSV, use o modo **Pasta Mestre (MultiCálculo)**, mesmo que a pasta tenha um só `.out`.

## O que pedir ao SIESTA

```
WriteMullikenPop   1
WriteHirshfeldPop  true
WriteVoronoiPop    true
WriteCoorXmol      true
```

A última linha grava o `.xyz`. O bloco de cargas de Mulliken é obrigatório para a ferramenta; os outros dois são opcionais.
