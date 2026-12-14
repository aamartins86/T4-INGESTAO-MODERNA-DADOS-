# Pipeline de Ingestão Moderna — `sample_mflix`

## Introdução

Este projeto foi desenvolvido como trabalho final da disciplina de Ingestão
Moderna de Dados da pós-graduação. Seu objetivo é demonstrar a ingestão do banco
MongoDB disponibilizado para a disciplina na camada Bronze de um lakehouse no
Databricks, usando Delta Lake.

A solução processa seis coleções do banco de exemplo `sample_mflix`. Os documentos
são extraídos em lotes, preservados em formato bruto e acompanhados por metadados
de ingestão. O fluxo também registra cada execução e encaminha documentos que não
puderem ser serializados para uma tabela de quarentena.

Este README explica, passo a passo, como preparar e executar o projeto no
Databricks, mesmo para quem ainda não conhece a plataforma.

## Fontes

- **Dados de origem:** banco `sample_mflix` disponibilizado pelo professor. A
  documentação do conjunto de dados descreve as coleções utilizadas no projeto:
  [MongoDB — Sample Mflix Dataset Collections](https://www.mongodb.com/docs/manual/sample-data/sample-mflix/).
- **Plataforma:** instruções oficiais de [inscrição na Databricks Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition)
  e suas [limitações](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations).
- **Armazenamento:** documentação oficial para [criar e gerenciar Volumes do Unity Catalog](https://docs.databricks.com/aws/en/volumes/utility-commands).
- **Referência acadêmica:** repositório da disciplina consultado somente para
  leitura, como referência de estrutura e checklist de entrega:
  [T4 — Ingestão Moderna de Dados](https://github.com/leivio/T4-INGESTAO-MODERNA-DADOS-).
- **Código do projeto:** repositório GitHub utilizado para versionar esta
  implementação:
  [T4-INGESTAO-MODERNA-DADOS- — aamartins86](https://github.com/aamartins86/T4-INGESTAO-MODERNA-DADOS-).

## Como aplicar o projeto

Do zero à primeira carga: siga esta sequência. A Free Edition cria o workspace
na inscrição; os notebooks preparam o ambiente de dados.

1. **Criar o Databricks:** [abrir inscrição gratuita](https://login.databricks.com/signup).
   Depois de confirmar a conta, o workspace abre automaticamente.
2. **Usar o MongoDB do professor:** não crie conta, cluster ou banco MongoDB.
   O projeto conecta ao banco `sample_mflix` disponibilizado para a disciplina.
   A URI está no campo `string_value` do exemplo
   [`code-samples/create-secret.py`](../code-samples/create-secret.py); o leitor
   [`code-samples/mongo_reader.py`](../code-samples/mongo_reader.py) seleciona o
   banco `sample_mflix`. Não execute `create-secret.py` no Databricks: ele grava
   uma credencial escrita diretamente no código. Copie a URI apenas para o
   campo protegido do passo 5, sem colocá-la em outro arquivo.
3. **Adicionar o código:** no Databricks, abra **Workspace > Git folders > Add Git
   folder**, informe
   `https://github.com/aamartins86/T4-INGESTAO-MODERNA-DADOS-.git`, escolha a
   branch `main` e abra a pasta `desenvolvimento`.
4. **Preparar o catálogo e o Volume:** abra
   [`00_preparar_ambiente.py`](notebooks/00_preparar_ambiente.py), escolha
   **Serverless** e execute. Ele prepara `meucatalogo`, os schemas e
   `meucatalogo.landing.files`.
5. **Preparar dependências e guardar a conexão:** nos painéis **Environment**
   dos notebooks 01 e 02, adicione `pymongo`, `PyYAML` e `databricks-sdk` e
   clique em **Apply**. Como alternativa, execute esta célula em cada notebook:

   ```python
   %pip install pymongo PyYAML databricks-sdk
   ```

   Depois da instalação, execute em outra célula:

   ```python
   dbutils.library.restartPython()
   ```

   O módulo `bson` vem junto com `pymongo`; não instale um pacote `bson`
   separado. A opção **Environment** é preferível porque o Databricks guarda em
   cache as dependências aplicadas. Depois abra
   [`01_configurar_segredos.py`](notebooks/01_configurar_segredos.py), execute e
   cole a URI de conexão fornecida pelo professor no campo protegido. Não a
   coloque no README, no notebook ou em outro arquivo enviado ao GitHub. O
   projeto aceita URI começando com `mongodb://` ou `mongodb+srv://`. Esse passo
   solicita a URI apenas se o segredo ainda não existir; nas próximas execuções,
   o notebook detecta o segredo e não pede novamente.
6. **Executar a ingestão:** abra
   [`02_executar_ingestao.py`](notebooks/02_executar_ingestao.py), selecione
   `todas` no parâmetro `colecao` e execute. O fluxo grava arquivos JSONL brutos
   no Volume Landing e também cria/atualiza uma tabela Delta por coleção na
   Bronze. Os arquivos ficam organizados por coleção e dia da ingestão em
   `meucatalogo.landing.files/sample_mflix/<coleção>/AAAA/AAAA-MM/AAAA-MM-DD/`.
   `movies` e `comments` são incrementais por watermark; as demais coleções têm
   carga completa. Se já houver watermark de execuções anteriores mas ainda não
   existir histórico daquela coleção no Volume, a primeira execução após esta
   atualização faz o backfill para preencher a Landing. Para conferir os
   arquivos, abra o Volume `files` no Catalog.

> **Nunca coloque a URI no código ou no GitHub.**

<details>
<summary>Detalhes, resultados esperados e solução de problemas</summary>

### Preparação do workspace

A inscrição na Free Edition cria o workspace, compute Serverless e storage
padrão; não é necessário configurar AWS, Azure, Google Cloud ou criar um cluster
clássico. A edição tem limites de uso e é voltada a projetos de estudo. Consulte
as [limitações oficiais](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations).

O notebook 00 cria o catálogo `meucatalogo`, os schemas `bronze`, `quarantine` e
`landing`, e o Volume `files`. A execução do notebook 02 grava arquivos JSONL
brutos por lote no Volume `meucatalogo.landing.files`, organizados em pastas
diárias. As tabelas Delta ficam em `meucatalogo.bronze.<coleção>`. Se a criação
do catálogo falhar por permissão, a conta precisa receber o privilégio Unity
Catalog para criar catálogos.

### MongoDB e URI

A origem é o MongoDB já disponibilizado para a disciplina; o projeto não cria
outro banco. O notebook 01 procura o segredo no Secret Scope `conn-db`, chave
`cnn-mongodb-sampleflix`, os mesmos nomes usados no exemplo do professor. Se o
segredo já estiver cadastrado, o notebook não pede a URI. Caso ainda não exista,
solicita a URI uma única vez e a salva nesse local. A conexão com o Mongo só é
verificada quando o notebook 02 inicia a ingestão. O exemplo do professor
`code-samples/create-secret.py` contém uma credencial diretamente no código;
por isso, não o execute nem copie essa credencial para arquivos versionados.

**Limitação de rede:** a Free Edition restringe o acesso de saída à internet a
domínios confiáveis; pode bloquear a conexão ao servidor MongoDB fornecido pelo
professor. Se a conexão falhar por rede, será necessário usar um ambiente com
conectividade autorizada pelo responsável pela origem.

### Como conferir o resultado

- `SUCCESS`: carga concluída; confira as tabelas de cada coleção em
  `meucatalogo.bronze` e o log `meucatalogo.bronze.control_ingestion_log`.
- Arquivos brutos: confira o Volume `meucatalogo.landing.files`, na pasta
  `sample_mflix/<coleção>/<ano>/<ano-mês>/<ano-mês-dia>/`.
- `PARTIAL` ou `FAILED`: leia `mensagem_erro` no log antes de tentar novamente.
- Documentos inválidos: consulte `meucatalogo.quarantine.invalid_documents`.
- Se `from ingestao import ...` falhar, clique em **Switch to associated Git
  folder** e abra o notebook dentro de `desenvolvimento/notebooks` na Git Folder.
  O pacote `src/ingestao` e a pasta `config` precisam estar dentro de
  `desenvolvimento`.

Para evidências da entrega, salve capturas sem credenciais em `docs/evidencias/`.
Se uma URI for exposta, avise o responsável pelo banco para revogar ou trocar a
credencial e atualize o segredo no Databricks.

</details>

## Arquitetura

```mermaid
flowchart LR
    A[(MongoDB do professor<br/>sample_mflix)] -->|cursor paginado<br/>full ou incremental| B[Pipeline PySpark]
    S[Databricks Secret Scope] -. URI protegida .-> B
    C[Configuração<br/>JSON + YAML] --> B
    B -->|documento bruto + metadados| D[(Delta Bronze)]
    B --> E[(control_ingestion_log)]
    B --> F[(quarentena)]
    E --> G[Reconciliação e<br/>observabilidade]
```

Detalhes das decisões técnicas: [`docs/ARQUITETURA.md`](docs/ARQUITETURA.md).

### Estrutura do projeto

```text
desenvolvimento/
├── config/                 # parâmetros globais e por coleção
├── docs/                   # arquitetura, decisões e evidências
├── jobs/                   # pontos de entrada dos Jobs Databricks
├── notebooks/              # configuração de segredos e execução
├── src/ingestao/           # extração, carga, controle e qualidade
├── tests/                  # testes automatizados
├── CONTRIBUICOES.md
└── README.md
```

### Decisões do projeto

- **Plataforma:** Databricks, PySpark e Delta Lake.
- **Fidelidade Bronze:** cada documento é preservado integralmente em
  `_raw_document`, usando MongoDB Extended JSON; campos técnicos ficam em colunas
  separadas.
- **Incremental:** `comments.date` e `movies.lastupdated`; as demais coleções
  começam como carga completa.
- **Idempotência:** escrita Delta somente para `_source_id` ainda não existente;
  a Bronze não atualiza nem exclui registros já materializados.
- **Variação de schema:** o conteúdo bruto não depende de schema inferido.
  Documento inválido é enviado à quarentena com o motivo, nunca descartado em
  silêncio.
- **Segurança:** a URI do MongoDB é obtida de um Databricks Secret Scope, e não é
  armazenada no código.

## Validação no Databricks

O núcleo de configuração, extração, carga Bronze, controle, watermark e
quarentena está implementado. O fluxo ainda precisa ser executado no workspace
do grupo para validar permissões, conectividade com o MongoDB do professor, formato de notebook e
compatibilidade com a versão do Databricks Runtime. As evidências dessa execução
devem ser salvas em `docs/evidencias/`.
