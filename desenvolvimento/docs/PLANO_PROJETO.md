# Plano de execução do projeto

Este plano transforma os requisitos R1–R8 em entregas pequenas e verificáveis.

## Fase 1 — Fundação e decisões arquiteturais

**Status:** concluída.

- Criar a estrutura de entrega esperada.
- Externalizar parâmetros globais e das seis coleções.
- Definir a estratégia Bronze, incremental, idempotência e schema drift.
- Separar a criação de secrets em notebook próprio.
- Proteger credenciais com `.gitignore` e arquivo de exemplo sem segredo real.

**Aceite:** nenhuma credencial no projeto e todas as coleções presentes no mesmo
arquivo de configuração.

## Fase 2 — Núcleo genérico de ingestão

**Status:** próxima.

- Implementar modelos e validação das configurações.
- Implementar `MongoExtractor` com conexão reutilizada, cursor em lotes, retry e
  filtro de watermark.
- Serializar cada BSON como Extended JSON sem perder tipos da origem.
- Implementar `BronzeLoader` Delta com colunas R4 e proteção idempotente.
- Tratar coleção vazia sem falha.
- Criar um único job que percorre as coleções habilitadas.

**Requisitos cobertos:** R1, R2, R3, R4, R6 e R7.

**Aceite:** o mesmo código processa qualquer coleção somente mudando a
configuração; não há `collect()`, `toPandas()` ou `list(cursor)`.

## Fase 3 — Controle, watermark e qualidade

- Criar `control_ingestion_log` com todos os campos de R5.
- Ler a última watermark bem-sucedida antes de uma carga incremental.
- Gravar a watermark somente após a conclusão válida da execução.
- Implementar reconciliação origem × lote gravado, chave nula, duplicidade e
  limiar de divergência.
- Registrar `SUCCESS`, `FAILED` ou `PARTIAL`, inclusive mensagem de erro.
- Persistir documentos inválidos na quarentena.

**Requisitos cobertos:** R3, R5, R7 e R8.

**Aceite:** falhas deixam log auditável e não avançam a watermark.

## Fase 4 — Testes automatizados

- Testar configuração inválida e coleção desabilitada.
- Testar construção dos filtros full/incremental.
- Testar serialização de ObjectId, datas, arrays, documentos aninhados e
  embeddings.
- Testar deduplicação, geração de metadados e cálculo da watermark.
- Testar regras de status da reconciliação.

**Aceite:** testes unitários não dependem de Atlas nem de um cluster Databricks.

## Fase 5 — Execução no Databricks e evidências

- Executar a carga inicial das seis coleções.
- Executar incremental sem novidades.
- Inserir 1–3 comentários controlados com data posterior à watermark.
- Executar incremental com novidades.
- Consultar tabelas Bronze e `control_ingestion_log`.
- Salvar as três evidências obrigatórias em `docs/evidencias/`.

**Aceite:** contagens e status comprovam idempotência e avanço correto da
watermark.

## Fase 6 — Documentação e entrega

- Completar guia de execução e troubleshooting.
- Atualizar diagrama com os nomes finais dos componentes.
- Documentar quatro ou mais técnicas de eficiência e seus trade-offs.
- Preencher limitações e registro de contribuições.
- Auditar histórico Git em busca de credenciais.
- Preparar apresentação técnica de 15 minutos e checklist do PR.

**Aceite:** todos os itens da rubrica têm código, documento ou evidência apontada
no README.

## Bônus recomendado

Prioridade após os 100 pontos obrigatórios:

1. Testes automatizados (+3), porque também reduzem risco da entrega.
2. Orquestração via Databricks Workflow (+4).
3. Observabilidade sobre `control_ingestion_log` (+3).
4. Silver de `movies` (+4), se houver tempo.

Total planejado: **14 pontos bônus**, sem introduzir CDC antes de estabilizar a
carga batch.
