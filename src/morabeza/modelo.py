"""Lab 9: Modelo de abandono de clientes da Morabeza."""

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

# =====================================================
# CONSTANTES
# =====================================================

DATA_CORTE = "2025-04-01"
DATA_FIM = "2025-07-01"

NUMERICAS = [
    "dias_sem_comprar",
    "compras_90d",
    "valor_90d",
    "antiguidade"
]

CATEGORICAS = ["tipo"]

PASTA = "data/lab9"


# =====================================================
# FUNÇÕES FORNECIDAS PELO FORMADOR
# =====================================================

def ler_dados(pasta=PASTA):
    """Lê os dados de vendas e clientes."""

    vendas = pd.read_csv(
        f"{pasta}/vendas_s1_2025_limpas.csv",
        parse_dates=["data"]
    )

    clientes = pd.read_csv(
        f"{pasta}/clientes.csv"
    )

    return vendas, clientes


def compras_ultimos_90d(passado, corte):
    """Número de compras nos 90 dias antes do corte."""

    recentes = passado[
        passado["data"] >= corte - pd.Timedelta(days=90)
    ]

    return recentes.groupby("cliente_id").size()


def antiguidade(clientes, corte):
    """Dias desde o registo do cliente até ao corte."""

    return (
        corte - pd.to_datetime(clientes["data_registo"])
    ).dt.days


def preprocessador():
    """Padroniza as variáveis numéricas e codifica o tipo."""

    return ColumnTransformer([
        (
            "num",
            StandardScaler(),
            NUMERICAS
        ),
        (
            "cat",
            OneHotEncoder(handle_unknown="ignore"),
            CATEGORICAS
        )
    ])


# =====================================================
# 1. CRIAR VARIÁVEIS EXPLICATIVAS
# =====================================================

def variaveis(
    vendas,
    clientes,
    data_corte=DATA_CORTE
):
    """Cria as variáveis sem utilizar vendas futuras."""

    corte = pd.Timestamp(data_corte)

    passado = vendas.loc[
        vendas["data"] < corte
    ]

    base = clientes.set_index("cliente_id")

    x = pd.DataFrame(index=base.index)

    ultima = passado.groupby(
        "cliente_id"
    )["data"].max()

    x["dias_sem_comprar"] = (
        corte - ultima
    ).dt.days

    x["compras_90d"] = compras_ultimos_90d(
        passado,
        corte
    )

    recentes = passado.loc[
        passado["data"] >= corte - pd.Timedelta(days=90)
    ]

    recentes = recentes.assign(
        total=recentes["quantidade"] * recentes["preco_unitario"]
    )

    x["valor_90d"] = recentes.groupby(
        "cliente_id"
    )["total"].sum()

    x["antiguidade"] = antiguidade(
        base,
        corte
    )

    x["tipo"] = base["tipo"]

    x = x.fillna({
        "dias_sem_comprar": 180,
        "compras_90d": 0,
        "valor_90d": 0
    })

    return x[NUMERICAS + CATEGORICAS]


# =====================================================
# 2. CRIAR A VARIÁVEL ALVO
# =====================================================

def alvo(
    vendas,
    clientes,
    data_corte=DATA_CORTE,
    data_fim=DATA_FIM
):
    """Devolve 1 se o cliente não comprou e 0 se comprou."""

    corte = pd.Timestamp(data_corte)
    fim = pd.Timestamp(data_fim)

    futuro = vendas.loc[
        (vendas["data"] >= corte) &
        (vendas["data"] < fim)
    ]

    indice = clientes.set_index(
        "cliente_id"
    ).index

    return pd.Series(
        (~indice.isin(futuro["cliente_id"])).astype(int),
        index=indice,
        name="abandono"
    )


# =====================================================
# 3. DIVIDIR OS DADOS
# =====================================================

def dividir(x, y):
    """Divide os dados em treino e teste."""

    return train_test_split(
        x,
        y,
        test_size=0.25,
        stratify=y,
        random_state=42
    )


# =====================================================
# 4. CRIAR OS MODELOS
# =====================================================

def criar_modelos():
    """Cria três pipelines de classificação."""

    return {

        "logistica": Pipeline([
            ("prep", preprocessador()),
            (
                "modelo",
                LogisticRegression(
                    max_iter=1000,
                    class_weight="balanced"
                )
            )
        ]),

        "arvore": Pipeline([
            ("prep", preprocessador()),
            (
                "modelo",
                DecisionTreeClassifier(
                    max_depth=3,
                    random_state=42,
                    class_weight="balanced"
                )
            )
        ]),

        "floresta": Pipeline([
            ("prep", preprocessador()),
            (
                "modelo",
                RandomForestClassifier(
                    n_estimators=200,
                    min_samples_leaf=5,
                    random_state=42,
                    class_weight="balanced"
                )
            )
        ])
    }


# =====================================================
# 5. AVALIAR OS MODELOS
# =====================================================

def avaliar(modelo, x_teste, y_teste):
    """Calcula as cinco métricas de classificação."""

    previsoes = modelo.predict(x_teste)

    probabilidades = modelo.predict_proba(
        x_teste
    )[:, 1]

    return {

        "exatidao": round(
            accuracy_score(y_teste, previsoes),
            3
        ),

        "precisao": round(
            precision_score(
                y_teste,
                previsoes,
                zero_division=0
            ),
            3
        ),

        "sensibilidade": round(
            recall_score(
                y_teste,
                previsoes,
                zero_division=0
            ),
            3
        ),

        "f1": round(
            f1_score(
                y_teste,
                previsoes,
                zero_division=0
            ),
            3
        ),

        "auc": round(
            roc_auc_score(
                y_teste,
                probabilidades
            ),
            3
        )
    }


# =====================================================
# 6. VALIDAÇÃO CRUZADA
# =====================================================

def validacao_cruzada(modelo, x, y):
    """Calcula a AUC média em cinco partes."""

    scores = cross_val_score(
        modelo,
        x,
        y,
        cv=5,
        scoring="roc_auc"
    )

    return round(float(scores.mean()), 3)


# =====================================================
# 7. GUARDAR O MODELO
# =====================================================

def guardar(modelo, caminho):
    """Guarda o modelo treinado num ficheiro."""

    joblib.dump(modelo, caminho)


# =====================================================
# 8. CARREGAR O MODELO
# =====================================================

def carregar(caminho):
    """Carrega um modelo previamente guardado."""

    return joblib.load(caminho)