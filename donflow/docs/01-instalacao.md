# 1. Instalação

[Voltar ao início](../README.md) · Próximo: [Bandas e DOS](02-bandas-e-dos.md)

Você precisa de Python 3 com Tk. O SIESTA só é necessário para rodar cálculos: para analisar resultados prontos, ele não faz falta.

## Linux (Ubuntu ou Debian)

```bash
sudo apt install git python3-tk python3-venv
git clone https://github.com/HenriqueDFT/donflow.git
cd donflow
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python Donflow.py
```

O `venv` cria um ambiente separado, para que as bibliotecas do Donflow não interfiram em outros programas. Nas próximas vezes, bastam dois comandos dentro da pasta `donflow`:

```bash
source .venv/bin/activate
python Donflow.py
```

## Windows

As ferramentas de análise são Python puro e devem abrir no Windows, mas o Donflow só foi testado no Linux. Instale o Python de [python.org](https://www.python.org/downloads/), que já traz o Tk, e rode no terminal, dentro da pasta do projeto:

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python Donflow.py
```

## Conferir o SIESTA

Para rodar cálculos, o comando `siesta` precisa ser encontrado pelo terminal:

```bash
which siesta
```

Se nada aparecer, acrescente a pasta do executável ao `PATH`, trocando o caminho pelo seu:

```bash
echo 'export PATH="$HOME/siesta-4.1.5/Obj:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

## Deu certo?

Esta janela deve aparecer:

![Janela principal do Donflow](donflow.png)

Se algo falhar, veja [Problemas comuns](05-problemas-comuns.md).
