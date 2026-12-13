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
2. **Preparar o MongoDB:** [abrir MongoDB Atlas](https://www.mongodb.com/cloud/atlas/register),
   carregar o conjunto `sample_mflix` e criar um usuário de banco.
3. **Copiar a URI — este é o endereço que o notebook pede:** no Atlas, abra
   **Connect > Drivers > Python** e copie a string que começa com
   `mongodb+srv://`. Exemplo de formato:
   `mongodb+srv://<usuario>:<senha>@<cluster>.mongodb.net/?retryWrites=true&w=majority`.
   Troque os marcadores pelos dados do seu cluster. **Não use `sample_mflix` como
   URI**: esse é o nome do banco, que já está definido no projeto.
4. **Adicionar o código:** no Databricks, abra **Workspace > Git folders > Add Git
   folder**, informe
   `https://github.com/aamartins86/T4-INGESTAO-MODERNA-DADOS-.git`, escolha a
   branch `main` e abra a pasta `desenvolvimento`.
5. **Preparar o catálogo e o Volume:** abra
   [`00_preparar_ambiente.py`](notebooks/00_preparar_ambiente.py), escolha
   **Serverless** e execute. Ele prepara `meucatalogo`, os schemas e
   `meucatalogo.landing.files`.
6. **Guardar a URI com segurança:** abra
   [`01_configurar_segredos.py`](notebooks/01_configurar_segredos.py), execute e
   cole a URI copiada no passo 3 no campo protegido.
7. **Executar a ingestão:** abra
   [`02_executar_ingestao.py`](notebooks/02_executar_ingestao.py), escolha
   `comments` no parâmetro `colecao` e execute as células. Depois do primeiro
   `SUCCESS`, selecione `todas` para processar as coleções restantes.

> **Antes de executar:** nos painéis **Environment** dos notebooks 01 e 02,
> instale as dependências `pymongo`, `PyYAML` e `databricks-sdk`.
> Nunca coloque a URI no código ou no GitHub.

<details>
<summary>Detalhes, resultados esperados e solução de problemas</summary>

### Preparação do workspace

A inscrição na Free Edition cria o workspace, compute Serverless e storage
padrão; não é necessário configurar AWS, Azure, Google Cloud ou criar um cluster
clássico. A edição tem limites de uso e é voltada a projetos de estudo. Consulte
as [limitações oficiais](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations).

O notebook 00 cria o catálogo `meucatalogo`, os schemas `bronze`, `quarantine` e
`landing`, e o Volume `files`. Se a criação do catálogo falhar por permissão, a
conta precisa receber o privilégio Unity Catalog para criar catálogos. O pipeline
grava tabelas Delta em `meucatalogo.bronze`; o Volume fica disponível em
`/Volumes/meucatalogo/landing/files` para arquivos, mas não recebe os documentos
da ingestão atual.

### MongoDB e URI

No Atlas, a implantação precisa ter o conjunto `sample_mflix` carregado e um
usuário de banco criado. A URI é copiada em **Connect > Drivers > Python**; não é
o nome do banco. O formato oficial da string é descrito na
[documentação do driver PyMongo](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/connect/connection-targets/).
Se a senha contiver caracteres especiais, use a senha codificada conforme a
orientação do Atlas.

O notebook 01 salva a URI no Secret Scope `sample-mflix`, chave `mongodb-uri`. A
mensagem de sucesso desse notebook confirma que o segredo foi armazenado; a
conexão com o Atlas só é verificada quando o notebook 02 inicia a ingestão.

**Limitação de rede:** a Free Edition restringe o acesso de saída à internet a
domínios confiáveis; pode bloquear a conexão ao MongoDB Atlas. Se ocorrer erro de
rede, não abra o Atlas para `0.0.0.0/0` para tentar contornar. Será necessário
usar um ambiente com conectividade permitida ou outra estratégia de acesso aos
dados.

### Como conferir o resultado

- `SUCCESS`: carga concluída; confira `meucatalogo.bronze.comments` e o log
  `meucatalogo.bronze.control_ingestion_log`.
- `PARTIAL` ou `FAILED`: leia `mensagem_erro` no log antes de tentar novamente.
- Documentos inválidos: consulte `meucatalogo.quarantine.invalid_documents`.
- Se `from ingestao import ...` falhar, confirme que abriu o notebook dentro de
  `desenvolvimento/notebooks` na Git folder e que `src/ingestao` e `config` estão
  presentes dentro de `desenvolvimento`.

Para evidências da entrega, salve capturas sem credenciais em `docs/evidencias/`.
Se uma URI for exposta, revogue a credencial no MongoDB Atlas e atualize o
segredo.

</details>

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
