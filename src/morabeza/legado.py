
"""Funções antigas do projeto Morabeza, revistas com Ruff."""


def margem(preco_venda, preco_custo):
    """Calcula a margem em relação ao preço de venda.

    Args:
        preco_venda: Valor pelo qual o produto foi vendido.
        preco_custo: Custo de aquisição do produto.

    Returns:
        Margem em formato decimal.
        Devolve 0 se o preço de venda for zero.
    """

    diferenca = preco_venda - preco_custo

    if preco_venda == 0:
        return 0

    return diferenca / preco_venda
