"""Leitura da configuração do projeto (Sessão 3)."""
from pathlib import Path

import yaml

CHAVES_OBRIGATORIAS = ("ficheiro_vendas", "moeda")


class ConfigInvalida(Exception):
    """O ficheiro de configuração não existe ou falta-lhe alguma chave obrigatória."""



def carregar_config(caminho: str) -> dict:
    """Lê e valida o ficheiro de configuração YAML."""

    if not Path(caminho).is_file():
        raise ConfigInvalida("Ficheiro de configuração inexistente")

    with open(caminho, encoding="utf-8") as ficheiro:
        config = yaml.safe_load(ficheiro)

    if not isinstance(config, dict):
        raise ConfigInvalida("Configuração inválida")

    em_falta = [
        chave for chave in CHAVES_OBRIGATORIAS
        if chave not in config
    ]

    if em_falta:
        raise ConfigInvalida(
            f"Chaves em falta: {', '.join(em_falta)}"
        )

    return config

