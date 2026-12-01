
"""Laboratório 4 — Sessão 7: Análise de vendas com pandas.

Projeto: Morabeza
Objetivo:
    Ler vendas, clientes e produtos.
    Juntar as tabelas e calcular indicadores de faturação.
    Produzir análises mensais, rankings, quotas e descontos.
"""

from pathlib import Path

import numpy as np
import pandas as pd

# =====================================================
# PARTE 1 — CARREGAR AS TABELAS
# =====================================================

def carregar(
    pasta: str
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Lê os três CSV e devolve os DataFrames."""

    pasta = Path(pasta)

    # Ler vendas e converter a coluna data
    vendas = pd.read_csv(
        pasta / "vendas.csv",
        parse_dates=["data"]
    )

    # Ler clientes e converter data_registo
    clientes = pd.read_csv(
        pasta / "clientes.csv",
        parse_dates=["data_registo"]
    )

    # Ler produtos
    produtos = pd.read_csv(
        pasta / "produtos.csv"
    )

    return vendas, clientes, produtos


# =====================================================
# PARTE 1 — JUNTAR AS TABELAS
# =====================================================

def juntar(
    vendas: pd.DataFrame,
    clientes: pd.DataFrame,
    produtos: pd.DataFrame
) -> pd.DataFrame:
    """Junta as vendas aos clientes e aos produtos."""

    # Juntar informação dos clientes às vendas
    df = vendas.merge(
        clientes[["cliente_id", "tipo", "ilha"]],
        on="cliente_id",
        how="left"
    )

    # Juntar informação dos produtos
    df = df.merge(
        produtos[["produto_id", "nome", "categoria"]],
        on="produto_id",
        how="left"
    )

    # Calcular o total de cada venda
    df["total"] = (
        df["quantidade"] * df["preco_unitario"]
    )

    return df


# =====================================================
# PARTE 2 — FATURAÇÃO MENSAL POR ILHA
# =====================================================

def faturacao_mensal_por_ilha(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Cria uma tabela mensal de faturação por ilha."""

    # Evitar alterar a tabela original
    df = df.copy()

    # Criar o mês no formato AAAA-MM
    df["mes"] = df["data"].dt.strftime("%Y-%m")

    # Criar tabela dinâmica
    tabela = df.pivot_table(
        index="mes",
        columns="ilha",
        values="total",
        aggfunc="sum",
        fill_value=0
    )

    return tabela


# =====================================================
# PARTE 2 — PRODUTOS COM MAIOR FATURAÇÃO
# =====================================================

def top_produtos(
    df: pd.DataFrame,
    n: int = 5
) -> pd.Series:
    """Devolve os n produtos que mais faturaram."""

    # Agrupar, somar, ordenar e selecionar os primeiros
    top = (
        df.groupby("nome")["total"]
        .sum()
        .sort_values(ascending=False)
        .head(n)
    )

    return top


# =====================================================
# PARTE 3 — QUOTA POR TIPO DE CLIENTE
# =====================================================

def quota_por_tipo(
    df: pd.DataFrame
) -> pd.Series:
    """Calcula a percentagem da faturação por tipo."""

    # Somar faturação por tipo de cliente
    por_tipo = df.groupby("tipo")["total"].sum()

    # Calcular faturação geral
    total_geral = df["total"].sum()

    # Calcular as quotas percentuais
    quotas = (
        por_tipo / total_geral * 100
    ).round(1)

    return quotas


# =====================================================
# PARTE 3 — APLICAR DESCONTOS
# =====================================================

def aplicar_desconto(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Aplica 5% de desconto a vendas de 20+ unidades."""

    # Criar uma cópia para preservar a tabela original
    df = df.copy()

    # Aplicar o desconto com NumPy
    df["total_com_desconto"] = np.where(
        df["quantidade"] >= 20,
        df["total"] * 0.95,
        df["total"]
    )

    return df


# =====================================================
# EXTENSÃO OPCIONAL 1 — OTIMIZAR TIPOS
# =====================================================

def otimizar_tipos(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Reduz o consumo de memória do DataFrame."""

    df = df.copy()

    # Converter textos repetitivos em category
    df["ilha"] = df["ilha"].astype("category")
    df["tipo"] = df["tipo"].astype("category")
    df["categoria"] = df["categoria"].astype("category")
    df["nome"] = df["nome"].astype("category")
    df["produto_id"] = df["produto_id"].astype("category")
    df["cliente_id"] = df["cliente_id"].astype("category")

    # Reduzir os tipos das colunas inteiras
    df["quantidade"] = pd.to_numeric(
        df["quantidade"],
        downcast="integer"
    )

    df["preco_unitario"] = pd.to_numeric(
        df["preco_unitario"],
        downcast="integer"
    )

    df["total"] = pd.to_numeric(
        df["total"],
        downcast="integer"
    )

    return df


# =====================================================
# EXTENSÃO OPCIONAL 2 — FORMATO LONGO
# =====================================================

def formato_longo(
    tabela: pd.DataFrame
) -> pd.DataFrame:
    """Transforma a tabela mensal para formato longo."""

    # Converter o índice mes numa coluna
    tabela = tabela.reset_index()

    # Transformar colunas das ilhas em linhas
    longo = tabela.melt(
        id_vars="mes",
        var_name="ilha",
        value_name="total"
    )

    return longo
