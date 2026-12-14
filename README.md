# Ingestão Moderna de Dados — `sample_mflix`

Projeto acadêmico de ingestão do MongoDB `sample_mflix` para o Databricks,
com arquivos brutos no Volume Landing e tabelas Delta na camada Bronze.

Para criar o workspace, configurar os segredos, publicar os Jobs e executar a
carga, siga o [passo a passo completo em `desenvolvimento/README.md`](desenvolvimento/README.md).

## Coleções, cargas e destinos

| Coleção | Tabela Delta Bronze | Tipo de carga | Caminho no Volume Landing |
|---|---|---|---|
| `movies` | `meucatalogo.bronze.movies` | Incremental por `lastupdated` | `/Volumes/meucatalogo/landing/files/sample_mflix/movies/` |
| `comments` | `meucatalogo.bronze.comments` | Incremental por `date` | `/Volumes/meucatalogo/landing/files/sample_mflix/comments/` |
| `users` | `meucatalogo.bronze.users` | Completa | `/Volumes/meucatalogo/landing/files/sample_mflix/users/` |
| `theaters` | `meucatalogo.bronze.theaters` | Completa | `/Volumes/meucatalogo/landing/files/sample_mflix/theaters/` |
| `sessions` | `meucatalogo.bronze.sessions` | Completa | `/Volumes/meucatalogo/landing/files/sample_mflix/sessions/` |
| `embedded_movies` | `meucatalogo.bronze.embedded_movies` | Completa | `/Volumes/meucatalogo/landing/files/sample_mflix/embedded_movies/` |

Os arquivos JSONL são gravados por lote e organizados por ano, mês e dia dentro
do diretório de cada coleção. Na primeira execução, uma coleção incremental pode
ser lida por completo caso ainda não exista histórico no Volume.

