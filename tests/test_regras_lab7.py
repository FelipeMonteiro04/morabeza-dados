
"""Laboratório 7 — Testes às regras de negócio.

Sessão 10: Testes e Qualidade de Dados.

Executar:
    pytest tests/test_regras_lab7.py -v
"""

import pytest

# =====================================================
# TESTE 1 — MARGENS NORMAIS
# Este teste já vem fornecido como modelo.
# =====================================================

@pytest.mark.parametrize(
    "preco, custo, esperado",
    [
        (100, 60, 0.4),
        (250, 200, 0.2),
        (80, 80, 0.0),
    ],
)
def test_margem_valores_normais(
    regras, preco, custo, esperado
):
    assert regras.margem(preco, custo) == esperado


# =====================================================
# TESTE 2 — PREÇO DE VENDA IGUAL A ZERO
# =====================================================

def test_margem_preco_zero_da_erro(regras):
    """Preço zero deve produzir ValueError."""

    with pytest.raises(ValueError):
        regras.margem(0, 50)


# =====================================================
# TESTE 3 — CLASSIFICAÇÃO DOS CLIENTES
# =====================================================

@pytest.mark.parametrize(
    "faturacao, esperado",
    [
        (0, "Bronze"),
        (99_999, "Bronze"),
        (100_000, "Prata"),
        (499_999, "Prata"),
        (500_000, "Ouro"),
        (2_000_000, "Ouro"),
    ],
)
def test_classe_cliente(
    regras, faturacao, esperado
):
    """Verifica classes e valores de fronteira."""

    assert (
        regras.classe_cliente(faturacao)
        == esperado
    )


# =====================================================
# TESTE 4 — FATURAÇÃO NEGATIVA
# =====================================================

def test_classe_negativa_da_erro(regras):
    """Faturação negativa deve produzir ValueError."""

    with pytest.raises(ValueError):
        regras.classe_cliente(-1)


# =====================================================
# TESTE 5 — DESCONTOS
# =====================================================

@pytest.mark.parametrize(
    "quantidade, classe, esperado",
    [
        (5, "Bronze", 0.0),
        (10, "Bronze", 0.05),
        (50, "Prata", 0.10),
        (10, "Ouro", 0.10),
        (50, "Ouro", 0.12),
    ],
)
def test_desconto(
    regras, quantidade, classe, esperado
):
    """Verifica os descontos e o limite máximo."""

    assert (
        regras.desconto(quantidade, classe)
        == esperado
    )
