
"""Lab 5 — Transformar (limpar) as vendas com funções puras.

Uma função pura não altera os dados recebidos e devolve
sempre o mesmo resultado para a mesma entrada.

Testar com:
    pytest tests/test_etl_lab5.py -v
"""

import unicodedata

import pandas as pd


# =====================================================
# ILHAS SERVIDAS PELA MORABEZA
# =====================================================

ILHAS_VALIDAS = [
    "Santiago",
    "São Vicente",
    "Sal",
    "Boa Vista",
    "Fogo",
    "Santo Antão",
]


# Abreviaturas existentes nos dados
_ALIASES = {
    "stgo": "Santiago",
    "sv": "São Vicente",
    "svicente": "São Vicente",
    "boavista": "Boa Vista",
    "santao": "Santo Antão",
}


def _achatar(texto):
    """Normaliza texto para facilitar comparações.

    Exemplo:
        'S. Vicente ' -> 'svicente'

    Remove acentos, pontuação e espaços.
    """

    sem_acentos = (
        unicodedata.normalize("NFKD", texto)
        .encode("ascii", "ignore")
        .decode()
    )

    return "".join(
        ch for ch in sem_acentos.lower()
        if ch.isalnum()
    )


# Associar grafias normalizadas aos nomes oficiais
_CANON = {
    _achatar(ilha): ilha
    for ilha in ILHAS_VALIDAS
} | _ALIASES


# =====================================================
# 1. NORMALIZAR NOMES DAS ILHAS
# =====================================================

def normalizar_ilha(texto):
    """Converte diferentes grafias para o nome oficial.

    Exemplos:
        'SANTIAGO' -> 'Santiago'
        'Stgo' -> 'Santiago'
        'S. Vicente' -> 'São Vicente'
        ' sal' -> 'Sal'
        'Maio' -> None

    Valores vazios e inválidos devolvem None.
    """

    # Verificar se existe texto utilizável
    if not isinstance(texto, str) or not texto.strip():
        return None

    # Normalizar a grafia e procurar o nome oficial
    return _CANON.get(_achatar(texto))


# =====================================================
# 2. NORMALIZAR DATAS
# =====================================================

def normalizar_data(texto):
    """Converte texto para uma data pandas.

    Aceita:
        AAAA-MM-DD
        DD/MM/AAAA

    Datas inválidas devolvem pd.NaT.
    """

    if not isinstance(texto, str) or not texto.strip():
        return pd.NaT

    # Primeiro formato: 2025-03-01
    data = pd.to_datetime(
        texto,
        format="%Y-%m-%d",
        errors="coerce"
    )

    # Segundo formato: 01/03/2025
    if pd.isna(data):
        data = pd.to_datetime(
            texto,
            format="%d/%m/%Y",
            errors="coerce"
        )

    return data


# =====================================================
# 3. LIMPAR NÚMEROS — JÁ FORNECIDA NO LABORATÓRIO
# =====================================================

def limpar_numero(serie):
    """Extrai valores numéricos de uma coluna.

    Exemplos:
        '12 un' -> 12.0
        '7 cx' -> 7.0
        '1250 CVE' -> 1250.0
        None -> NaN
    """

    return (
        serie.astype("string")
        .str.extract(
            r"(\d+(?:[.,]\d+)?)",
            expand=False
        )
        .str.replace(",", ".", regex=False)
        .astype(float)
    )


# =====================================================
# 4. REMOVER VENDAS DUPLICADAS
# =====================================================

def remover_duplicados(df):
    """Remove venda_id repetidos, mantendo o primeiro.

    Não altera o DataFrame original.
    """

    return df.drop_duplicates(
        subset="venda_id",
        keep="first"
    ).copy()


# =====================================================
# 5. LIMPAR TODAS AS VENDAS
# =====================================================

def limpar_vendas(df):
    """Executa a limpeza completa das vendas.

    Etapas:
        1. Remover duplicados.
        2. Normalizar ilhas e datas.
        3. Limpar quantidades e preços.
        4. Remover registos incompletos.
        5. Converter quantidades e preços para inteiros.

    O DataFrame original permanece inalterado.
    """

    # Etapa 1: remover duplicados
    sem_duplicados = remover_duplicados(df)

    # Etapa 2: normalizar os dados
    normalizado = sem_duplicados.assign(
        ilha=sem_duplicados["ilha"].map(
            normalizar_ilha
        ),

        data=sem_duplicados["data"].map(
            normalizar_data
        ),

        quantidade=limpar_numero(
            sem_duplicados["quantidade"]
        ),

        preco_unitario=limpar_numero(
            sem_duplicados["preco_unitario"]
        ),
    )

    # Etapa 3: remover vendas incompletas
    limpo = normalizado.dropna(
        subset=[
            "ilha",
            "data",
            "quantidade",
            "preco_unitario",
        ]
    ).copy()

    # Etapa 4: converter valores para inteiros
    limpo = limpo.assign(
        quantidade=limpo["quantidade"].astype(int),
        preco_unitario=limpo["preco_unitario"].astype(int),
    )

    return limpo


# =====================================================
# TESTE MANUAL DO MÓDULO
# =====================================================

if __name__ == "__main__":
    print("Versão do pandas:", pd.__version__)
