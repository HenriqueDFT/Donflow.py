# 4. Cálculos com campo elétrico

[Voltar ao início](../README.md) · Anterior: [Estrutura e cargas](03-estrutura-e-cargas.md) · Próximo: [Problemas comuns](05-problemas-comuns.md)

A ideia é repetir o mesmo cálculo para vários valores de campo externo e ver como o material responde. Três programas participam:

```mermaid
flowchart LR
  A[Gerenciador de sessões] --> B[OMNI]
  B --> C[siesta.py]
  C --> D[Uma pasta por campo]
  D --> E[Resultados de Campo]
  E --> F[CSV e gráficos]
```

## Primeiro, veja o resultado final

Antes de gastar horas de cálculo, treine com a série pronta de [`exemplos/serie_campo`](../exemplos/serie_campo). São cinco campos, de 0 a 0,4 V/Å, com números inventados.

1. Abra **Resultados de Campo**.
2. Clique em **Adicionar Pasta** e escolha `exemplos/serie_campo`.
3. Escolha uma pasta de saída. Sem ela, o CSV é gravado dentro da própria série.
4. Clique em **Gerar Catálogo CSV** e depois em **Visualizar Gráficos em Abas**.

| Energia total | Dipolo | Gap |
|---|---|---|
| ![Energia em função do campo](telas/campo-energia.png) | ![Dipolo em função do campo](telas/campo-dipolo.png) | ![Gap em função do campo](telas/campo-gap.png) |

**Como ler:** o exemplo segue a resposta linear. O dipolo cresce em linha reta, `p = αF`, e a energia cai como uma parábola, `E = E(0) − αF²/2`. A inclinação da reta do dipolo dá a polarizabilidade α.

## Rodar a sua série

Você precisa de um `.fdf` que já funcione, dos pseudopotenciais `.psf` e do comando `siesta` no `PATH`.

### 1. Crie a sessão

Em **Cálculo de Campo Elétrico**, clique em **Nova Sessão** e dê um nome. A sessão ganha uma pasta em `scripts/sessoes/`, e o OMNI abre.

![Gerenciador de sessões](telas/sessoes.png)

### 2. Escolha os arquivos

Na aba **Configuração Principal**, informe o `.fdf`, o `siesta.py` e os `.psf`. O OMNI encontra sozinho o `siesta.py` da sessão.

### 3. Defina os campos

Na aba **Campos Elétricos**, marque o eixo **Ativo**, preencha início, fim e passo em V/Å e clique em **Gerar Campos**.

![Campos elétricos no OMNI](telas/omni.png)

Se marcar mais de um eixo, o OMNI combina todos os valores: 5 campos em X e 5 em Z dão 25 cálculos.

### 4. Prepare e execute

Na aba **Execução e Logs**, clique em **Preparar Arquivos** e depois em **Executar Cálculos**. As pastas recebem o valor do campo no nome, com `p` no lugar do ponto e `m` no lugar do sinal de menos: `E_0p0000_0p0000_m0p1000` é −0,1 V/Å em Z.

O primeiro campo usa o seu `.fdf`. Cada um dos seguintes parte da geometria final do anterior. Se um cálculo não relaxar, o OMNI pausa e pede um novo `.fdf`.

### 5. Reúna os resultados

Quando a série terminar, abra **Resultados de Campo** e selecione a pasta `electric_field_calculations` da sessão. Os arquivos `.xyz` e `.bands` precisam ter o mesmo nome do `SystemName` do `.fdf`.

## Se o cálculo for interrompido

O OMNI salva o progresso a cada campo concluído. Ao abrir a sessão de novo, ele continua do primeiro campo que faltou. O botão **Auto-ativação de campos**, na janela principal, faz o gerenciador abrir junto com o Donflow.

## Antes de confiar nos números

- Use vácuo suficiente na direção do campo e confira se o resultado muda ao aumentá-lo.
- Campo ao longo de uma direção periódica não faz sentido nesse método. Numa folha no plano xy, aplique o campo em z.
- Verifique se todos os campos aparecem como `CONCLUÍDO` no CSV.
