# Databricks notebook source
# MAGIC %md
# MAGIC # Configuração de segredos
# MAGIC
# MAGIC Execute este notebook uma única vez. A URI é solicitada em um campo
# MAGIC protegido e não fica gravada no código ou no histórico do Git.

# COMMAND ----------

from getpass import getpass

from databricks.sdk import WorkspaceClient

ESCOPO = "sample-mflix"
CHAVE = "mongodb-uri"

cliente = WorkspaceClient()
escopos_existentes = {item.name for item in cliente.secrets.list_scopes()}

if ESCOPO not in escopos_existentes:
    cliente.secrets.create_scope(scope=ESCOPO)

cliente.secrets.put_secret(
    scope=ESCOPO,
    key=CHAVE,
    string_value=getpass("MongoDB URI: "),
)

print(f"Segredo '{CHAVE}' configurado no escopo '{ESCOPO}'.")
