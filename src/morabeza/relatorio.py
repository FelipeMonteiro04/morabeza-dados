"""Lab 10 - Relatório mensal da Morabeza."""

import sys

import pandas as pd

from morabeza import kit

COLUNAS = [
    "venda_id",
    "data",
    "cliente_id",
    "produto_id",
    "ilha",
    "quantidade",
    "preco_unitario",
]

DATA_CORTE = "2025-08-01"


class DadosInvalidos(Exception):
    """Os dados não servem para fazer o relatório."""


# =====================================================
# 1. VERIFICAR DADOS
# =====================================================

def verificar(vendas):
    """Verifica se existem vendas e as colunas necessárias."""

    if len(vendas) == 0:
        raise DadosInvalidos(
            "Não existem vendas para o relatório"
        )

    faltam = [
        coluna
        for coluna in COLUNAS
        if coluna not in vendas.columns
    ]

    if faltam:
        raise DadosInvalidos(
            "Colunas em falta: " + ", ".join(faltam)
        )


# =====================================================
# 2. CALCULAR INDICADORES
# =====================================================

def indicadores(vendas, clientes):
    """Calcula os indicadores financeiros do relatório."""

    dados = vendas.assign(
        valor=vendas["quantidade"] * vendas["preco_unitario"]
    )

    faturacao = int(dados["valor"].sum())

    por_ilha = (
        dados.groupby("ilha")["valor"]
        .sum()
        .sort_values(ascending=False)
    )

    com_tipo = dados.merge(
        clientes[["cliente_id", "tipo"]],
        on="cliente_id"
    )

    pct_tipo = (
        com_tipo.groupby("tipo")["valor"].sum()
        / faturacao * 100
    ).round(1)

    pct_tipo = pct_tipo.sort_values(ascending=False)

    return {
        "n_vendas": len(vendas),
        "faturacao": faturacao,
        "por_ilha": por_ilha.to_dict(),
        "pct_tipo": pct_tipo.to_dict(),
    }


# =====================================================
# 3. CLIENTES COM MAIOR RISCO
# =====================================================

def top_risco(risco, n=10):
    """Seleciona os clientes com maior risco de abandono."""

    return (
        risco.sort_values(
            "prob_abandono",
            ascending=False
        )
        .head(n)
        .reset_index(drop=True)
    )


# =====================================================
# 4. ESCREVER RELATÓRIO MARKDOWN
# =====================================================

def escrever_relatorio(ind, top, caminho):
    """Escreve o relatório e devolve o caminho."""

    def cve(v):
        return f"{v:,}".replace(",", " ") + " CVE"

    linhas = [
        "# Morabeza · Relatório de julho de 2025",
        "",
        f"- Vendas: **{ind['n_vendas']}**",
        f"- Faturação: **{cve(ind['faturacao'])}**",
        "",
        "## Faturação por ilha",
        "",
        "| Ilha | Faturação |",
        "|---|---:|",
    ]

    linhas += [
        f"| {i} | {cve(v)} |"
        for i, v in ind["por_ilha"].items()
    ]

    linhas += [
        "",
        "## Peso de cada tipo de cliente",
        "",
        "| Tipo | % |",
        "|---|---:|",
    ]

    linhas += [
        f"| {t} | {p} % |"
        for t, p in ind["pct_tipo"].items()
    ]

    linhas += [
        "",
        "## 10 clientes com maior risco de abandono",
        "",
        "| Cliente | Nome | Tipo | Ilha | Dias sem comprar | Probabilidade |",
        "|---|---|---|---|---:|---:|",
    ]

    linhas += [
        f"| {r.cliente_id} | {r.nome} | {r.tipo} | "
        f"{r.ilha} | {r.dias_sem_comprar} | "
        f"{r.prob_abandono:.2f} |"
        for r in top.itertuples()
    ]

    with open(caminho, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas) + "\n")

    return caminho


# =====================================================
# 5. PIPELINE COMPLETO
# =====================================================

def gerar(
    caminho_vendas,
    caminho_saida="relatorio_julho_2025.md"
):
    """Executa o pipeline completo."""

    vendas = kit.limpar_vendas(
        kit.ler_vendas_brutas(caminho_vendas)
    )

    verificar(vendas)

    clientes = kit.ler_clientes()

    ind = indicadores(vendas, clientes)

    historico = kit.limpar_vendas(
        kit.ler_vendas_brutas(
            f"{kit.PASTA_HISTORICO}/vendas_s1_2025.csv"
        )
    )

    modelo = kit.treinar_modelo_abandono()

    risco = kit.prever_risco(
        modelo,
        pd.concat([historico, vendas]),
        clientes,
        DATA_CORTE
    )

    top = top_risco(risco)

    escrever_relatorio(ind, top, caminho_saida)

    return ind, top


# =====================================================
# 6. INTERFACE DE LINHA DE COMANDOS
# =====================================================

def main(argv=None):
    """Executa o relatório e trata os erros."""

    argv = sys.argv[1:] if argv is None else argv

    if not argv:
        print(
            "Uso: python -m morabeza.relatorio "
            "<ficheiro_de_vendas.csv> [saida.md]"
        )
        return 2

    caminho = argv[0]

    saida = (
        argv[1]
        if len(argv) > 1
        else "relatorio_julho_2025.md"
    )

    try:
        gerar(caminho, saida)

    except DadosInvalidos as erro:
        print(f"ERRO: {erro}")
        return 1

    except FileNotFoundError:
        print(f"ERRO: ficheiro não encontrado: {caminho}")
        return 2

    print(f"Relatório escrito em {saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())