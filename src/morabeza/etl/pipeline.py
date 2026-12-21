"""Laboratório 6 - Pipeline mensal da Morabeza."""

import argparse
import logging
import sqlite3
import sys
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from morabeza.etl.base_pipeline import contar, criar_tabelas, limpar

logger = logging.getLogger(__name__)

COLUNAS = [
    "venda_id",
    "data",
    "cliente_id",
    "produto_id",
    "quantidade",
    "preco_unitario",
]


# =====================================================
# 1. IDENTIFICAR FICHEIROS PENDENTES
# =====================================================

def ficheiros_pendentes(
    pasta: str,
    conn: sqlite3.Connection
) -> list[Path]:
    """Devolve os ficheiros ainda não processados."""

    feitos = {
        linha[0]
        for linha in conn.execute(
            "SELECT nome FROM ficheiros_processados"
        )
    }

    return sorted(
        caminho
        for caminho in Path(pasta).glob("vendas_*.csv")
        if caminho.name not in feitos
    )


# =====================================================
# 2. CARREGAR VENDAS - FUNÇÃO FORNECIDA
# =====================================================

def carregar_vendas(
    df: pd.DataFrame,
    conn: sqlite3.Connection
) -> int:
    """Carrega vendas sem duplicar identificadores."""

    linhas = list(
        df[COLUNAS]
        .astype(object)
        .itertuples(index=False, name=None)
    )

    conn.executemany(
        "INSERT OR REPLACE INTO vendas VALUES (?, ?, ?, ?, ?, ?)",
        linhas
    )

    return len(linhas)


# =====================================================
# 3. PROCESSAR UM FICHEIRO
# =====================================================

def processar_ficheiro(
    caminho: Path,
    conn: sqlite3.Connection
) -> int:
    """Lê, limpa, carrega e regista um ficheiro."""

    df = limpar(
        pd.read_csv(caminho, dtype=str)
    )

    with conn:
        n = carregar_vendas(df, conn)

        conn.execute(
            "INSERT INTO ficheiros_processados VALUES (?, ?, ?)",
            (
                caminho.name,
                n,
                datetime.now(timezone.utc).isoformat(
                    timespec="seconds"
                )
            )
        )

    return n


# =====================================================
# 4. EXECUTAR O PIPELINE
# =====================================================

def correr(pasta: str, caminho_bd: str) -> dict:
    """Processa os pendentes e isola ficheiros com erro."""

    relatorio = {
        "processados": [],
        "falhados": [],
        "linhas": 0,
    }

    with closing(sqlite3.connect(caminho_bd)) as conn:

        criar_tabelas(conn)

        for caminho in ficheiros_pendentes(pasta, conn):

            try:
                n = processar_ficheiro(caminho, conn)

            except (KeyError, ValueError) as erro:

                logger.error(
                    "Falhou %s: %r",
                    caminho.name,
                    erro
                )

                relatorio["falhados"].append(caminho.name)

                continue

            logger.info(
                "Carreguei %d vendas de %s",
                n,
                caminho.name
            )

            relatorio["processados"].append(caminho.name)

        relatorio["linhas"] = contar(conn, "vendas")

    return relatorio


# =====================================================
# 5. EXTENSÃO OPCIONAL
# =====================================================

def esquecer_ficheiro(
    nome: str,
    conn: sqlite3.Connection
) -> None:
    """Remove o registo para permitir novo processamento."""

    with conn:
        conn.execute(
            "DELETE FROM ficheiros_processados WHERE nome = ?",
            (nome,)
        )


# =====================================================
# 6. INTERFACE DE LINHA DE COMANDOS
# =====================================================

def main(argv: list[str] | None = None) -> int:

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(name)s: %(message)s"
    )

    parser = argparse.ArgumentParser(
        description="Pipeline de vendas mensais da Morabeza"
    )

    parser.add_argument("pasta")
    parser.add_argument("base_dados")

    parser.add_argument(
        "--reprocessar",
        metavar="NOME",
        help="Nome do ficheiro a reprocessar"
    )

    args = parser.parse_args(argv)

    if args.reprocessar:

        with closing(
            sqlite3.connect(args.base_dados)
        ) as conn:

            criar_tabelas(conn)

            esquecer_ficheiro(
                args.reprocessar,
                conn
            )

    relatorio = correr(
        args.pasta,
        args.base_dados
    )

    print(
        f"Processados: {len(relatorio['processados'])}  "
        f"Falhados: {len(relatorio['falhados'])}  "
        f"Vendas na base: {relatorio['linhas']}"
    )

    return 1 if relatorio["falhados"] else 0


if __name__ == "__main__":
    sys.exit(main())