# Databricks notebook source
# MAGIC %md
# MAGIC # Executar ingestão MongoDB para Bronze
# MAGIC
# MAGIC Selecione uma coleção para validar o fluxo ou `todas` para executar a carga
# MAGIC configurada. A URI é lida do Databricks Secret Scope.

# COMMAND ----------

from pathlib import Path
import sys

from pyspark.sql import functions as F

try:
    dbutils.widgets.get("colecao")
except Exception:
    dbutils.widgets.dropdown(
        "colecao",
        "comments",
        [
            "comments",
            "movies",
            "users",
            "theaters",
            "sessions",
            "embedded_movies",
            "todas",
        ],
        "Coleção",
    )

caminho_notebook = Path(
    dbutils.notebook.entry_point.getDbutils()
    .notebook()
    .getContext()
    .notebookPath()
    .get()
)
diretorio_projeto = caminho_notebook.parent.parent
sys.path.insert(0, str(diretorio_projeto / "src"))

from ingestao import carregar_configuracoes, executar_ingestao

configuracao = carregar_configuracoes(diretorio_projeto / "config")
uri_mongodb = dbutils.secrets.get(
    scope=configuracao.segredos.escopo,
    key=configuracao.segredos.chave_uri_mongodb,
)

identificador_execucao, resultados = executar_ingestao(
    spark=spark,
    configuracao=configuracao,
    uri_mongodb=uri_mongodb,
    colecao_especifica=dbutils.widgets.get("colecao"),
)

print(f"Execução: {identificador_execucao}")
display(spark.table(configuracao.controle.tabela).where(
    F.col("_ingestion_id") == identificador_execucao
))

if any(resultado.status == "FAILED" for resultado in resultados):
    raise RuntimeError(
        "Uma ou mais coleções falharam. Consulte a tabela de controle exibida acima."
    )
