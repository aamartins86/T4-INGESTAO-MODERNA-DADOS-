"""Pipeline genérico de ingestão do MongoDB para Delta Bronze."""

from .configuracao import (
    ConfiguracaoColecao,
    ConfiguracaoPipeline,
    ErroConfiguracao,
    carregar_configuracoes,
)

__all__ = [
    "ConfiguracaoColecao",
    "ConfiguracaoPipeline",
    "ErroConfiguracao",
    "carregar_configuracoes",
]
