
"""Lab 5 — Extração de dados de quatro fontes.

Fontes:
    CSV — vendas
    Excel — produtos
    SQLite — clientes
    JSON — promoções

As operações de limpeza ficam em transformar.py.
"""

import json
import sqlite3

import pandas as pd


def ler_vendas_csv(caminho):
    """Lê o CSV preservando os valores como texto."""

    return pd.read_csv(caminho, dtype=str)


def ler_produtos_excel(caminho):
    """Lê a folha 'produtos' do ficheiro Excel."""

    return pd.read_excel(
        caminho,
        sheet_name="produtos"
    )


def ler_clientes_sqlite(caminho):
    """Consulta todos os clientes da base de dados SQLite."""

    # Criar uma ligação à base de dados
    conn = sqlite3.connect(caminho)

    try:
        # Executar a consulta SQL e obter um DataFrame
        clientes = pd.read_sql_query(
            "SELECT * FROM clientes",
            conn
        )

        return clientes

    finally:
        # Fechar a ligação mesmo que haja uma exceção
        conn.close()


def ler_promocoes_json(caminho):
    """Lê as promoções de uma resposta JSON simulada.

    Se o estado da resposta não for 'ok',
    lança a exceção ValueError.
    """

    # Ler o ficheiro JSON
    with open(caminho, encoding="utf-8") as ficheiro:
        resposta = json.load(ficheiro)

    # Validar o estado da resposta
    if resposta.get("estado") != "ok":
        raise ValueError(
            "Estado inválido na resposta das promoções"
        )

    # Converter os registos para DataFrame
    return pd.DataFrame(resposta["dados"])
