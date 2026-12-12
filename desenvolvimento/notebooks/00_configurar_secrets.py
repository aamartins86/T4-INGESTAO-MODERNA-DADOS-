# Databricks notebook source
# MAGIC %md
# MAGIC # Configuração isolada de secrets
# MAGIC
# MAGIC Execute este notebook manualmente uma única vez. A URI será solicitada
# MAGIC em um campo protegido e não ficará gravada no código.

# COMMAND ----------

from getpass import getpass
from databricks.sdk import WorkspaceClient

SCOPE = "sample-mflix"
KEY = "mongodb-uri"

workspace = WorkspaceClient()
scopes = {item.name for item in workspace.secrets.list_scopes()}

if SCOPE not in scopes:
    workspace.secrets.create_scope(scope=SCOPE)

workspace.secrets.put_secret(
    scope=SCOPE,
    key=KEY,
    string_value=getpass("MongoDB URI: "),
)

print(f"Secret '{KEY}' configurado no scope '{SCOPE}'.")
