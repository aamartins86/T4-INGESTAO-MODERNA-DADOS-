# Pipeline de Ingestão Moderna — `sample_mflix`

## Introdução

Este projeto foi desenvolvido como trabalho final da disciplina de Ingestão
Moderna de Dados da pós-graduação. Seu objetivo é demonstrar a ingestão de dados
do MongoDB Atlas para a camada Bronze de um lakehouse no Databricks, usando
Delta Lake.

A solução processa seis coleções do banco de exemplo `sample_mflix`. Os documentos
são extraídos em lotes, preservados em formato bruto e acompanhados por metadados
de ingestão. O fluxo também registra cada execução e encaminha documentos que não
puderem ser serializados para uma tabela de quarentena.

Este README explica, passo a passo, como preparar e executar o projeto no
Databricks, mesmo para quem ainda não conhece a plataforma.

## Fontes

- **Dados de origem:** conjunto de dados de exemplo `sample_mflix`, fornecido
  pelo MongoDB Atlas. A documentação descreve as coleções utilizadas no projeto:
  [MongoDB — Sample Mflix Dataset Collections](https://www.mongodb.com/docs/manual/sample-data/sample-mflix/).
- **Referência acadêmica:** repositório da disciplina consultado somente para
  leitura, como referência de estrutura e checklist de entrega:
  [T4 — Ingestão Moderna de Dados](https://github.com/leivio/T4-INGESTAO-MODERNA-DADOS-).
- **Código do projeto:** repositório GitHub utilizado para versionar esta
  implementação:
  [T4-INGESTAO-MODERNA-DADOS- — aamartins86](https://github.com/aamartins86/T4-INGESTAO-MODERNA-DADOS-).

## Como aplicar o projeto

Este passo a passo parte do princípio de que você nunca usou Git ou Databricks.
Ele publica e executa o projeto no Databricks; não é necessário instalar Python
ou executar o pipeline no computador pessoal.

### 1. Confira o que você precisa

Antes de começar, tenha:

- acesso ao workspace Databricks e permissão para criar ou usar um cluster;
- acesso de leitura ao repositório GitHub
  [`aamartins86/T4-INGESTAO-MODERNA-DADOS-`](https://github.com/aamartins86/T4-INGESTAO-MODERNA-DADOS-);
- uma URI de conexão do MongoDB Atlas para o banco `sample_mflix`;
- permissão de rede no Atlas para que o cluster Databricks alcance o MongoDB;
- acesso ao catálogo Unity Catalog `meucatalogo` e permissão para criar schemas
  e tabelas nele.

Se algum item estiver faltando, peça ao administrador/professor do workspace
antes de executar. Não publique a URI do MongoDB no GitHub nem a envie em um
notebook ou mensagem.

### 2. Sincronize o repositório no Databricks

1. Abra o workspace Databricks no navegador.
2. No menu lateral, abra **Workspace** e depois **Repos** (em algumas versões,
   **Git folders**).
3. Se o repositório ainda não estiver listado, escolha **Add Repo** ou **Create
   Git folder**, informe a URL acima e selecione a branch `main`. Se o Databricks
   pedir autenticação, siga a opção autorizada pela sua organização.
4. Se o repositório já existir, abra-o e use **Pull** ou **Sync** para baixar
   os commits mais recentes da branch `main`.
5. Expanda a pasta `desenvolvimento`. Você deve encontrar `config`, `src`,
   `notebooks` e `pyproject.toml` dentro dela. Abra os notebooks diretamente
   nessa cópia do repositório; não os mova para outra pasta do Workspace.

O notebook importa o pacote a partir de `desenvolvimento/src`. Por isso, manter
o notebook em `desenvolvimento/notebooks` e as pastas `src` e `config` ao lado
delas é importante. O catálogo `meucatalogo` e o Volume `meucatalogo.landing.files`
não são pastas de código Python.

### 3. Prepare o catálogo e os schemas

O arquivo `config/pipeline_config.yaml` já está configurado para o catálogo
`meucatalogo`. A execução cria as tabelas Bronze no schema `bronze` e a tabela de
quarentena no schema `quarantine`. A conta usada pelo cluster precisa poder usar
o catálogo e criar schemas/tabelas nesses locais. Se a organização não permitir
criação automática, peça ao administrador para preparar os schemas e conceder as
permissões necessárias.

O identificador `meucatalogo.landing.files` corresponde a um Volume do Unity
Catalog (catálogo `meucatalogo`, schema `landing`, volume `files`). A versão atual
do pipeline lê diretamente do MongoDB e grava tabelas gerenciadas em
`meucatalogo.bronze`; ela não grava os dados nesse Volume.

### 4. Inicie o compute e instale as dependências

1. No menu **Compute**, crie ou selecione um cluster autorizado para você.
2. Inicie o cluster e aguarde o estado **Running**.
3. Abra `desenvolvimento/pyproject.toml` para conferir as bibliotecas exigidas:
   `PyYAML`, `pymongo` e `databricks-sdk`. Instale-as no cluster em **Libraries**
   > **Install new** > **PyPI** (uma por vez), ou use um ambiente de notebook
   que já tenha essas dependências. O Spark e o Delta Lake são fornecidos pelo
   Databricks Runtime.
4. Anexe os notebooks a esse cluster usando o seletor de compute no topo do
   notebook.

### 5. Cadastre a URI do MongoDB como segredo

1. Na árvore do repositório, abra
   `desenvolvimento/notebooks/00_configurar_segredos.py`.
2. Anexe o notebook ao cluster e execute a célula. Quando solicitado, informe a
   URI de conexão do MongoDB Atlas. Ela deve apontar para `sample_mflix` ou
   permitir o acesso a esse banco.
3. O notebook cadastra o segredo com o escopo `sample-mflix` e a chave
   `mongodb-uri`, que são os nomes esperados pela configuração.
4. Se aparecer erro de permissão ao criar o escopo ou gravar o segredo, pare e
   peça ao administrador do Databricks para criar/conceder acesso ao Secret Scope.
   Não cole a URI no código para contornar esse erro.

### 6. Faça uma primeira execução pequena

1. Abra `desenvolvimento/notebooks/01_executar_ingestao.py` e confirme que está
   anexado ao cluster ativo.
2. Execute as células em ordem, de cima para baixo (ou use **Run all**).
3. No parâmetro `colecao`, mantenha `comments` para o primeiro teste. Essa
   coleção usa carga incremental; a primeira execução lê os documentos e as
   próximas usam a watermark registrada no controle.
4. Aguarde o fim da execução. O notebook mostra a tabela
   `meucatalogo.bronze.control_ingestion_log` com o status e as contagens.
   `SUCCESS` indica execução concluída; `PARTIAL` ou `FAILED` exige verificar a
   mensagem de erro nessa tabela e corrigir a causa antes de continuar.
5. Para conferir os dados, abra **Catalog** no Databricks e navegue até
   `meucatalogo` > `bronze` > `comments`. O documento original está na coluna
   `_raw_document`.

### 7. Execute as demais coleções

Depois que `comments` concluir com `SUCCESS`, execute novamente o notebook e
selecione uma coleção por vez. Para executar todas as coleções habilitadas,
selecione `todas`. A configuração atual também define `movies` como incremental;
`users`, `theaters`, `sessions` e `embedded_movies` são cargas completas.

Os logs ficam em `meucatalogo.bronze.control_ingestion_log`. Documentos que não
puderem ser serializados ficam em `meucatalogo.quarantine.invalid_documents`.
Salve capturas de tela/resultados sem credenciais em `docs/evidencias/`.

### Se o import `from ingestao import ...` falhar

Esse erro geralmente significa que o notebook foi aberto fora da cópia do Git ou
que o repositório não foi sincronizado. Volte à etapa 2, faça **Pull/Sync** e
abra o notebook pelo caminho
`desenvolvimento/notebooks/01_executar_ingestao.py`. Confirme que
`desenvolvimento/src/ingestao/__init__.py` existe na mesma árvore do repositório.

Nunca versione URI, usuário, senha ou token. Se uma credencial for exposta,
revogue-a no MongoDB Atlas e substitua o segredo no Databricks.

## Arquitetura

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
- **Segurança:** a URI do Atlas é obtida de um Databricks Secret Scope, e não é
  armazenada no código.

## Validação no Databricks

O núcleo de configuração, extração, carga Bronze, controle, watermark e
quarentena está implementado. O fluxo ainda precisa ser executado no workspace
do grupo para validar permissões, conectividade do Atlas, formato de notebook e
compatibilidade com a versão do Databricks Runtime. As evidências dessa execução
devem ser salvas em `docs/evidencias/`.
