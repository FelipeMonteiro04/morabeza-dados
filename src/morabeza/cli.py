
"""Linha de comandos do projeto Morabeza (Sessão 4).

Exemplos:
    python -m morabeza.cli
    python -m morabeza.cli --ilha Sal
    python -m morabeza.cli --ilha Brava
    python -m morabeza.cli --config config.yaml
"""

import argparse
import logging
import sys

from morabeza.apoio import faturacao_por_ilha, ler_vendas
from morabeza.config import carregar_config


# Logger deste módulo
logger = logging.getLogger(__name__)


def criar_parser() -> argparse.ArgumentParser:
    """Cria os argumentos aceites pela linha de comandos."""

    parser = argparse.ArgumentParser(
        description="Resumo de vendas da Morabeza"
    )

    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Caminho do ficheiro de configuração YAML"
    )

    parser.add_argument(
        "--ilha",
        default=None,
        help="Nome da ilha para consultar a faturação"
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """Executa o resumo de vendas da Morabeza."""

    # Configurar os registos de informação e erros
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(name)s: %(message)s"
    )

    # Interpretar os argumentos do terminal
    args = criar_parser().parse_args(argv)

    # Carregar a configuração YAML
    config = carregar_config(args.config)

    # Consultar os valores definidos na configuração
    caminho = config["ficheiro_vendas"]
    moeda = config["moeda"]

    # Ler os dados do ficheiro CSV
    vendas = ler_vendas(caminho)

    # Registar a quantidade de vendas lidas
    logger.info(
        "Li %d vendas de %s",
        len(vendas),
        caminho
    )

    # Calcular a faturação agrupada por ilha
    por_ilha = faturacao_por_ilha(vendas)

    # Caso 1: nenhuma ilha foi indicada
    if args.ilha is None:

        total = sum(por_ilha.values())

        print(f"Faturação total: {total} {moeda}")

    # Caso 2: o utilizador indicou uma ilha
    else:

        # Validar se a ilha existe nos resultados
        if args.ilha not in por_ilha:

            logger.error(
                "Ilha desconhecida: %s",
                args.ilha
            )

            return 1

        # Apresentar a faturação da ilha solicitada
        valor = por_ilha[args.ilha]

        print(
            f"Faturação em {args.ilha}: {valor} {moeda}"
        )

    # Execução concluída com sucesso
    return 0


# Executar main apenas quando o módulo é executado diretamente
if __name__ == "__main__":
    sys.exit(main())
