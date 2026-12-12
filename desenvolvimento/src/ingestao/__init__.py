"""Pipeline genérico de ingestão do MongoDB para Delta Bronze."""

from .configuracao import (
    ConfiguracaoColecao,
    ConfiguracaoPipeline,
    ErroConfiguracao,
    carregar_configuracoes,
)
from .extracao import (
    DocumentoExtraido,
    DocumentoInvalido,
    ExtratorMongo,
    LoteExtracao,
    construir_filtro,
    serializar_documento,
)

__all__ = [
    "ConfiguracaoColecao",
    "ConfiguracaoPipeline",
    "ErroConfiguracao",
    "DocumentoExtraido",
    "DocumentoInvalido",
    "ExtratorMongo",
    "LoteExtracao",
    "carregar_configuracoes",
    "construir_filtro",
    "serializar_documento",
]
