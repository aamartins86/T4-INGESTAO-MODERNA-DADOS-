# Databricks notebook source
# MAGIC %md
# MAGIC # Configuração de segredos
# MAGIC
# MAGIC Cole a URI de conexão copiada em MongoDB Atlas > Connect > Drivers.
# MAGIC `sample_mflix` é o nome do banco, não é a URI. O valor é solicitado em
# MAGIC campo protegido e não fica gravado no código ou no histórico do Git.

# COMMAND ----------

from getpass import getpass

from databricks.sdk import WorkspaceClient

ESCOPO = "sample-mflix"
CHAVE = "mongodb-uri"
uri_mongodb = getpass("Cole a URI de conexão do MongoDB Atlas: ").strip()

if not uri_mongodb.startswith(("mongodb+srv://", "mongodb://")):
    raise ValueError(
        "Valor inválido: informe a URI mongodb+srv:// ou mongodb:// copiada "
        "do MongoDB Atlas. `sample_mflix` é apenas o nome do banco de dados."
    )

cliente = WorkspaceClient()
escopos_existentes = {item.name for item in cliente.secrets.list_scopes()}

if ESCOPO not in escopos_existentes:
    cliente.secrets.create_scope(scope=ESCOPO)

cliente.secrets.put_secret(
    scope=ESCOPO,
    key=CHAVE,
    string_value=uri_mongodb,
)

print(f"Segredo '{CHAVE}' configurado no escopo '{ESCOPO}'.")
