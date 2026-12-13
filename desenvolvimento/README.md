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

Este roteiro começa com uma pessoa que ainda não tem conta Databricks nem
workspace. A inscrição na **Free Edition** cria o workspace automaticamente;
depois, os notebooks deste repositório preparam o catálogo, os schemas e o
Volume. Não é necessário contratar ou configurar AWS, Azure ou Google Cloud.

### 1. Crie sua conta e workspace Databricks

1. Acesse [Databricks Free Edition](https://login.databricks.com/signup).
2. Escolha inscrição por e-mail, Google ou Microsoft e conclua a confirmação
   solicitada.
3. Após a inscrição, o Databricks cria o workspace e o abre no navegador. Dê
   preferência à Free Edition, destinada a estudo e projetos pessoais sem custo.
4. Essa edição usa compute **Serverless** e tem cotas de uso. Não crie cluster
   clássico nem infraestrutura de nuvem: essa opção não está disponível na Free
   Edition. Consulte as [limitações da Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations).

### 2. Conecte o projeto do GitHub ao workspace

1. No Databricks, abra **Workspace** e escolha **Git folders** ou **Repos**.
2. Clique em **Add Git folder** (ou **Add Repo**), cole a URL
   `https://github.com/aamartins86/T4-INGESTAO-MODERNA-DADOS-.git` e selecione a
   branch `main`.
3. Se for solicitada autenticação do GitHub, autorize o acesso seguindo a tela
   do Databricks. O repositório é público, então basta acesso de leitura para
   baixar o código.
4. Abra a pasta `desenvolvimento` dentro do repositório. Nela devem aparecer
   `config`, `src`, `notebooks` e `pyproject.toml`.
5. Abra os notebooks pela pasta Git. Não copie apenas o notebook para outra
   pasta: o código Python e os arquivos de configuração precisam permanecer ao
   lado dele no repositório.

### 3. Crie o catálogo, schemas e Volume pelo notebook

1. Abra `desenvolvimento/notebooks/00_preparar_ambiente.py`.
2. No seletor de compute, escolha **Serverless** e execute as células em ordem.
   O primeiro uso pode levar alguns minutos enquanto o Databricks inicia o
   ambiente.
3. O notebook executa comandos SQL idempotentes para criar, se ainda não
   existirem:
   - catálogo `meucatalogo`;
   - schemas `meucatalogo.bronze`, `meucatalogo.quarantine` e
     `meucatalogo.landing`;
   - Volume gerenciado `meucatalogo.landing.files`, acessível pelo caminho
     `/Volumes/meucatalogo/landing/files`.
4. A saída do notebook deve listar os schemas e volumes. Se receber erro de
   permissão ao criar o catálogo, abra **Catalog** e veja se sua conta tem
   privilégio para criar catálogo no metastore; sem esse privilégio, nem o
   notebook nem outro código conseguem criá-lo. A criação dos schemas e volume
   também requer os privilégios Unity Catalog correspondentes.

O projeto grava as tabelas Delta Bronze em `meucatalogo.bronze` e o log de
execução em `meucatalogo.bronze.control_ingestion_log`. O Volume é preparado para
arquivos do projeto, mas a ingestão atual lê diretamente do MongoDB e não grava
os documentos nele.

### 4. Prepare o MongoDB Atlas

O Databricks e o MongoDB Atlas são serviços separados. Para executar a ingestão,
é necessário ter uma implantação MongoDB Atlas acessível, com o banco
`sample_mflix` carregado.

1. Entre no [MongoDB Atlas](https://www.mongodb.com/cloud/atlas/register) e crie
   uma conta, se ainda não tiver uma.
2. Crie um projeto e uma implantação gratuita compatível com sua conta.
3. Carregue o conjunto de dados de exemplo `sample_mflix` seguindo a
   [documentação oficial do MongoDB](https://www.mongodb.com/docs/atlas/import/load-sample-data/).
4. Em **Database Access**, crie um usuário de banco de dados e guarde a senha em
   local seguro.
5. Em **Network Access**, configure o acesso de rede conforme as regras do Atlas.
   Não use `0.0.0.0/0` como solução permanente: isso libera tentativas de conexão
   de qualquer endereço IP.

**Atenção à conectividade:** a Free Edition restringe o acesso de saída à
internet a uma lista limitada de domínios confiáveis. Por isso, ela pode bloquear
a conexão direta do Serverless com o host/porta do MongoDB Atlas. Teste a conexão
antes da carga. Se o notebook não alcançar o Atlas, não é um erro de criação do
Volume; será necessário usar um ambiente Databricks cuja rede permita o acesso ao
Atlas ou escolher outra estratégia de disponibilização dos dados. Não enfraqueça
a lista de IPs do Atlas para contornar uma restrição da plataforma.

### 5. Configure as dependências do notebook

A Free Edition não oferece instalação de bibliotecas em cluster clássico. Para
cada notebook que usa bibliotecas Python (`01_configurar_segredos.py` e
`02_executar_ingestao.py`):

1. Abra o notebook pelo editor da Git folder.
2. Selecione **Serverless** no menu de compute.
3. Abra o painel lateral **Environment** e adicione as dependências PyPI
   `pymongo`, `PyYAML` e `databricks-sdk`.
4. Aplique as mudanças do ambiente e aguarde a instalação. O notebook de
   preparação do catálogo não precisa dessas dependências extras.

O Spark e o Delta Lake já são oferecidos pelo Databricks. A dependência e versão
do Python especificadas pelo projeto estão em `desenvolvimento/pyproject.toml`.

### 6. Cadastre a URI como segredo

1. Abra `desenvolvimento/notebooks/01_configurar_segredos.py` e selecione
   **Serverless**.
2. No MongoDB Atlas, abra **Connect** > **Drivers** e copie a connection string
   para Python. Ela se parece com
   `mongodb+srv://<usuario>:<senha>@<cluster>.mongodb.net/?retryWrites=true&w=majority`.
   Substitua os marcadores pelo usuário, senha e endereço reais do seu cluster;
   não inclua os sinais `<` e `>`.
3. Execute o notebook e cole essa URI quando o campo protegido aparecer.
   **Não digite `sample_mflix` nesse campo:** `sample_mflix` é o nome do banco,
   não uma URL nem uma URI. O banco já está indicado separadamente em
   `config/pipeline_config.yaml`.
4. O notebook cria/usa o Secret Scope `sample-mflix` e grava a URI na chave
   `mongodb-uri`. O valor não deve ser escrito no código nem enviado ao GitHub.
5. Se a criação do scope ou do segredo falhar por permissão, pare e resolva o
   acesso a Secrets antes de executar a ingestão. Não coloque a URI diretamente
   no notebook para contornar o erro.

### 7. Execute primeiro uma coleção

1. Abra `desenvolvimento/notebooks/02_executar_ingestao.py` pelo repositório Git
   e selecione **Serverless**.
2. Execute as células em ordem (ou escolha **Run all**).
3. Mantenha o parâmetro `colecao` como `comments` para o primeiro teste.
4. A primeira carga `comments` lê os documentos disponíveis; execuções seguintes
   usam a watermark registrada no controle.
5. Ao terminar, confira o resultado mostrado pelo notebook e abra no **Catalog**
   a tabela `meucatalogo.bronze.control_ingestion_log`. `SUCCESS` indica sucesso;
   `PARTIAL` ou `FAILED` exige verificar `mensagem_erro` antes de continuar.
6. Confira os registros em `meucatalogo.bronze.comments`; o documento original
   está na coluna `_raw_document`.

### 8. Execute as outras coleções e guarde evidências

Depois de validar `comments`, execute uma coleção por vez ou escolha `todas` no
parâmetro `colecao`. `movies` também é incremental; `users`, `theaters`,
`sessions` e `embedded_movies` são cargas completas. Logs ficam em
`meucatalogo.bronze.control_ingestion_log`, e documentos inválidos ficam em
`meucatalogo.quarantine.invalid_documents`. Salve evidências sem credenciais em
`docs/evidencias/`.

### Se o import `from ingestao import ...` falhar

Confirme que abriu `02_executar_ingestao.py` dentro de
`desenvolvimento/notebooks` na Git folder, e que `desenvolvimento/src/ingestao`
e `desenvolvimento/config` existem na mesma pasta `desenvolvimento`. Se acabou de
atualizar o Git, use **Pull/Sync** e reabra o notebook. O catálogo e o Volume não
são diretórios de código Python.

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
