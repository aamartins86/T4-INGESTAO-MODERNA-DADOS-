# Pipeline de Ingestão Moderna — `sample_mflix`

Projeto final da disciplina de Ingestão Moderna de Dados. A solução ingere as seis
coleções do MongoDB Atlas para a camada Bronze de um lakehouse em Delta Lake,
usando um único pipeline parametrizado.

> Status atual: **Fase 1 — fundação do projeto concluída**. A implementação da
> engine de ingestão é a próxima etapa.

## Arquitetura proposta

```mermaid
flowchart LR
    A[(MongoDB Atlas<br/>sample_mflix)] -->|cursor paginado<br/>full ou incremental| B[Pipeline PySpark]
    S[Databricks Secret Scope] -. URI protegida .-> B
    C[Configuração<br/>JSON + YAML] --> B
    B -->|documento bruto + metadados| D[(Delta Bronze)]
    B --> E[(control_ingestion_log)]
    B --> F[(quarentena)]
    E --> G[Reconciliação e<br/>observabilidade]
```

Detalhes e decisões: [`docs/ARQUITETURA.md`](docs/ARQUITETURA.md).

## Estrutura

```text
.
├── config/                 # parâmetros globais e por coleção
├── docs/                   # arquitetura, decisões e evidências
├── jobs/                   # pontos de entrada dos Jobs Databricks
├── notebooks/              # setup de secrets, execução e evidências
├── src/ingestion/          # extract, load, control e qualidade
├── tests/                  # testes unitários
├── CONTRIBUICOES.md
└── README.md
```

## Decisões iniciais

- **Plataforma:** Databricks, PySpark e Delta Lake.
- **Fidelidade Bronze:** cada documento é preservado integralmente em
  `_raw_document`, usando MongoDB Extended JSON; campos técnicos ficam em colunas
  separadas.
- **Incremental:** `comments.date` e `movies.lastupdated`; as demais coleções
  começam como carga full.
- **Idempotência:** escrita Delta somente para `_source_id` ainda não existente;
  o pipeline Bronze não atualiza nem exclui registros já materializados.
- **Schema drift:** o conteúdo bruto não depende de schema inferido. Documento
  inválido é enviado à quarentena com o motivo, nunca descartado silenciosamente.
- **Segurança:** a URI do Atlas é obtida exclusivamente de um Databricks Secret
  Scope criado pelo notebook dedicado.

## Etapas do projeto

O plano completo e os critérios de aceite estão em
[`docs/PLANO_PROJETO.md`](docs/PLANO_PROJETO.md).

## Configuração

1. Ajustar `config/pipeline_config.yaml` ao catálogo e storage do workspace.
2. Revisar os modos de carga em `config/collections.json`.
3. Importar e executar `notebooks/00_configurar_secrets.py` separadamente.
4. Nunca versionar URI, usuário, senha ou token.

## Referência de leitura

O repositório da disciplina foi consultado apenas como referência de estrutura e
checklist de entrega: <https://github.com/leivio/T4-INGESTAO-MODERNA-DADOS->.

## Limitações atuais

- O código da engine e os testes ainda serão implementados na Fase 2.
- As evidências dependem de um workspace Databricks e de um cluster Atlas
  acessíveis pelo grupo.
- A estratégia definitiva de orquestração será validada depois do primeiro
  processamento ponta a ponta.
