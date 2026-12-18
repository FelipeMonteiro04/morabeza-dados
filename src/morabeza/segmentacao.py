"""Laboratório 8 (Sessão 12): segmentação dos clientes da Morabeza."""

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# =====================================================
# CONSTANTES
# =====================================================

NUMERICAS = [
    "recencia",
    "frequencia",
    "valor",
    "ticket_medio"
]

CATEGORICAS = ["tipo"]

SEMENTE = 42


# =====================================================
# 1. CALCULAR RFM
# =====================================================

def calcular_rfm(
    vendas: pd.DataFrame,
    clientes: pd.DataFrame,
    data_ref: str = "2026-01-01"
) -> pd.DataFrame:
    """Calcula os indicadores RFM de cada cliente com compras."""

    vendas = vendas.assign(
        total=vendas["quantidade"] * vendas["preco_unitario"]
    )

    rfm = vendas.groupby("cliente_id").agg(
        ultima=("data", "max"),
        frequencia=("venda_id", "count"),
        valor=("total", "sum")
    )

    rfm["recencia"] = (
        pd.Timestamp(data_ref) - rfm["ultima"]
    ).dt.days

    rfm["ticket_medio"] = (
        rfm["valor"] / rfm["frequencia"]
    ).round(1)

    rfm = rfm.join(
        clientes.set_index("cliente_id")[["tipo"]]
    )

    return rfm[NUMERICAS + CATEGORICAS]


# =====================================================
# 2. CRIAR PRÉ-PROCESSADOR
# =====================================================

def criar_preprocessador() -> ColumnTransformer:
    """Padroniza as variáveis numéricas e codifica as categorias."""

    return ColumnTransformer([
        (
            "numericas",
            StandardScaler(),
            NUMERICAS
        ),
        (
            "categoricas",
            OneHotEncoder(handle_unknown="ignore"),
            CATEGORICAS
        )
    ])


# =====================================================
# 3. AVALIAR O NÚMERO DE CLUSTERS
# =====================================================

def avaliar_k(
    rfm: pd.DataFrame,
    ks=range(2, 9)
) -> pd.DataFrame:
    """Avalia diferentes valores de K pela inércia e silhueta."""

    preprocessador = criar_preprocessador()

    X = preprocessador.fit_transform(rfm)

    resultados = []

    for k in ks:

        modelo = KMeans(
            n_clusters=k,
            n_init=10,
            random_state=SEMENTE
        )

        modelo.fit(X)

        resultados.append({
            "k": k,
            "inercia": modelo.inertia_,
            "silhueta": silhouette_score(
                X,
                modelo.labels_
            )
        })

    return pd.DataFrame(resultados)


# =====================================================
# 4. SEGMENTAR CLIENTES
# =====================================================

def segmentar(
    rfm: pd.DataFrame,
    k: int
) -> pd.Series:
    """Atribui um segmento a cada cliente."""

    modelo = Pipeline([
        (
            "prep",
            criar_preprocessador()
        ),
        (
            "kmeans",
            KMeans(
                n_clusters=k,
                n_init=10,
                random_state=SEMENTE
            )
        )
    ])

    rotulos = modelo.fit_predict(rfm)

    return pd.Series(
        rotulos,
        index=rfm.index,
        name="segmento"
    )


# =====================================================
# 5. PERFIL DOS SEGMENTOS
# =====================================================

def perfil_segmentos(
    rfm: pd.DataFrame,
    segmentos: pd.Series
) -> pd.DataFrame:
    """Resume o perfil de cada segmento nas unidades originais."""

    dados = rfm.assign(
        segmento=segmentos,
        horeca=rfm["tipo"].eq("HORECA")
    )

    perfil = dados.groupby("segmento").agg(
        clientes=("tipo", "size"),
        recencia=("recencia", "mean"),
        frequencia=("frequencia", "mean"),
        valor=("valor", "mean"),
        ticket_medio=("ticket_medio", "mean"),
        pct_horeca=("horeca", "mean")
    )

    perfil["pct_horeca"] *= 100

    return perfil.round(1)


# =====================================================
# 6. EXTENSÃO — PCA
# =====================================================

def pca_2d(
    rfm: pd.DataFrame
) -> tuple[pd.DataFrame, list[float]]:
    """Reduz os dados pré-processados a duas componentes."""

    X = criar_preprocessador().fit_transform(rfm)

    pca = PCA(
        n_components=2,
        random_state=SEMENTE
    )

    coordenadas = pca.fit_transform(X)

    coords = pd.DataFrame(
        coordenadas,
        index=rfm.index,
        columns=["pc1", "pc2"]
    )

    variancia = (
        pca.explained_variance_ratio_
        .round(3)
        .tolist()
    )

    return coords, variancia


# =====================================================
# 7. EXTENSÃO — GRÁFICO DOS SEGMENTOS
# =====================================================

def grafico_segmentos(
    coords: pd.DataFrame,
    segmentos: pd.Series,
    caminho: str
) -> None:
    """Gera e guarda um gráfico dos segmentos em PNG."""

    import matplotlib

    matplotlib.use("Agg")

    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 6))

    for segmento in sorted(segmentos.unique()):

        grupo = coords.loc[
            segmentos.eq(segmento)
        ]

        ax.scatter(
            grupo["pc1"],
            grupo["pc2"],
            label=f"Segmento {segmento}",
            alpha=0.7,
            s=28
        )

    ax.set_title("Segmentação de clientes da Morabeza")

    ax.set_xlabel("Componente principal 1")
    ax.set_ylabel("Componente principal 2")

    ax.legend()

    ax.grid(alpha=0.2)

    fig.tight_layout()

    fig.savefig(caminho, dpi=150)

    plt.close(fig)
