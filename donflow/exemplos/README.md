# Arquivos de exemplo

Use estes arquivos para aprender o Donflow sem precisar do SIESTA.

> **Os dados não saíram do SIESTA.** São modelos e números inventados. Não os use em trabalhos científicos.

| Pasta | Conteúdo | Guia |
|---|---|---|
| `bandas_dos/` | Bandas e PDOS de um modelo tight-binding de h-BN, com gap de 4,6 eV | [Bandas e DOS](../docs/02-bandas-e-dos.md) |
| `estrutura_cargas/` | Bicamada de h-BN: geometria e cargas | [Estrutura e cargas](../docs/03-estrutura-e-cargas.md) |
| `serie_campo/` | Cinco campos em z, de 0 a 0,4 V/Å | [Campo elétrico](../docs/04-campo-eletrico.md) |

Para recriar tudo, rode na pasta do projeto:

```bash
python exemplos/gerar_exemplos.py
```

O código do modelo está comentado. Experimente mudar `D`, que controla o gap, e plotar as bandas de novo.
