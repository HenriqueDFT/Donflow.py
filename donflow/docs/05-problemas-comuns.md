# 5. Problemas comuns e limitações

[Voltar ao início](../README.md) · Anterior: [Campo elétrico](04-campo-eletrico.md)

## Problemas comuns

| O que aparece | O que fazer |
|---|---|
| `No module named 'tkinter'` | `sudo apt install python3-tk` |
| `No module named 'PyQt5'` ou outro módulo | Ative o ambiente com `source .venv/bin/activate` e rode `pip install -r requirements.txt` |
| `could not load the Qt platform plugin "xcb"` | `sudo apt install libxcb-xinerama0 libxcb-icccm4 libxcb-keysyms1 libxkbcommon-x11-0` |
| O cálculo termina na hora e o `.out` diz `siesta: not found` | O comando `siesta` não está no `PATH`. Veja [Instalação](01-instalacao.md#conferir-o-siesta) |
| "Não foi possível encontrar o arquivo bands.dat" | Gere o `bands.dat` na mesma pasta do `.bands` |
| Bandas longe do zero | O `bands.dat` foi gerado sem a opção `-F` do `gnubands` |
| "Não foi possível encontrar o bloco mulliken" | Inclua `WriteMullikenPop 1` no `.fdf` e refaça o cálculo |
| Gap ou distância `N/A` no CSV | O `.bands` ou o `.xyz` não tem o mesmo nome do `SystemName` |

## Limitações conhecidas

Leia esta parte antes de usar os resultados num trabalho.

**O gap pode sair errado.** O Relatório Estrutural e os Resultados de Campo leem todos os números do `.bands` como se fossem energias, inclusive as coordenadas dos pontos k e o cabeçalho. Se algum desses números cair entre o topo da valência e o fundo da condução, o gap sai menor que o real. Isso é provável quando o nível de Fermi está perto de zero ou é positivo. Num teste com gap de 4,6 eV:

| Nível de Fermi | Gap calculado |
|---|---|
| −3,0 eV | 4,60 eV (certo) |
| −1,5 eV | 3,80 eV (errado) |
| 0,0 eV | 0,75 eV (errado) |

Compare sempre com o gráfico de bandas. Pelo mesmo motivo, um metal pode aparecer com um gap pequeno.

**PDOS de elementos com símbolo de duas letras.** Si, Fe, Mo e outros são ignorados, com um aviso no log, embora a mensagem final diga que a extração deu certo. Elementos de uma letra, como B, C, N e O, funcionam. A DOS total não é afetada.

**Cálculos com spin.** A Plotagem DOS lê só arquivos de duas colunas, ou seja, sem polarização de spin.

**Distância entre camadas.** As duas ferramentas usam critérios diferentes: o Relatório Estrutural compara os dois primeiros e os dois últimos átomos; os Resultados de Campo usam a diferença entre o maior e o menor z. Em camadas onduladas, os valores não coincidem.

**Cargas.** No modo de arquivo único, a exportação sai vazia ou com erro; use o modo Pasta Mestre. O resumo mostra zero em "Camadas Identificadas", mas a tabela por camada está certa. Uma soma igual a zero em Hirshfeld ou Voronoi aparece como `N/A`.

Encontrou outro problema? Abra uma *issue* e anexe, se puder, um arquivo pequeno que o reproduza.
