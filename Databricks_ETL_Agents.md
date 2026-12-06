# Databricks, ETL & AI Agents

Interview questions and practical answers on Databricks data engineering, ETL/ELT pipelines, and building reliable AI agents on the lakehouse.

## 1. Databricks and lakehouse fundamentals

### Q1. What is Databricks, and what does the lakehouse architecture provide?

**Answer:** Databricks is a data and AI platform built around Apache Spark. A lakehouse combines the flexibility and low-cost storage of a data lake with data-management capabilities commonly associated with warehouses. Delta Lake adds a transaction log for ACID transactions, schema enforcement and evolution, time travel, and reliable updates such as `MERGE`. Databricks brings engineering, SQL analytics, machine learning, and AI workloads onto governed data.

### Q2. How do Delta Lake, Apache Parquet, and Unity Catalog relate?

**Answer:** Parquet is a columnar file format. Delta Lake stores Parquet data files plus a transaction log that records table changes and enables consistent reads and writes. Unity Catalog is the governance layer for discovering and controlling access to tables, volumes, functions, models, and other data assets; it also supports lineage and auditing.

### Q3. What is the medallion architecture?

**Answer:** It organizes data into progressively refined layers:

| Layer | Purpose | Typical work |
| :--- | :--- | :--- |
| **Bronze** | Preserve source data and ingestion history | Append raw records, retain source and ingestion metadata, allow replay |
| **Silver** | Create clean, conformed data | Parse and type fields, deduplicate, validate, handle CDC and late data |
| **Gold** | Serve business-ready data | Create aggregates, dimensional models, features, and curated datasets |

Separating these layers makes quality boundaries clear and allows downstream tables to be rebuilt from retained source data.

## 2. ETL and pipeline design

### Q4. How would you design a production ETL pipeline in Databricks?

**Answer:** Start by agreeing on source contracts, freshness and quality objectives, and the consumers. Ingest incrementally into Bronze, preserving source metadata and an auditable raw copy. Transform into Silver with explicit types, deduplication, validation, and late-arriving or changed-record handling. Publish consumer-oriented Gold tables. Use Delta tables for reliable writes, Unity Catalog for ownership and permissions, and Workflows or Lakeflow Declarative Pipelines for dependencies, schedules, retries, and alerts. Add checkpoints where streaming is used, make writes idempotent, and monitor freshness, volume, failures, and cost.

```text
Files / databases / APIs / events
    -> Bronze: incremental, replayable source records
    -> Silver: validated, deduplicated, conformed records
    -> Gold: business models, analytics, features, or agent-ready content
    -> BI / ML / applications / AI agents
```

### Q5. What is Auto Loader, and when would you use it?

**Answer:** Auto Loader incrementally discovers and ingests new files from cloud storage using the `cloudFiles` source. It tracks progress with checkpoints and supports schema inference and evolution. It is useful for file-arrival pipelines where files continuously land in object storage. Keep schema and checkpoint locations durable, decide how unexpected fields are handled (for example, capture them in rescued data), and monitor ingestion lag.

### Q6. How do you handle inserts, updates, and deletes from a source system?

**Answer:** Use the source's change data capture (CDC) feed when available. Deduplicate changes by business key and sequence or update timestamp, then apply them to the target with Delta `MERGE` or a managed CDC flow. Define how deletes and out-of-order events are represented, retain enough history for replay, and make the operation safe to rerun.

```python
from delta.tables import DeltaTable

changes = spark.read.table("main.silver.customer_changes")
target = DeltaTable.forName(spark, "main.silver.customers")

(target.alias("t")
    .merge(changes.alias("s"), "t.customer_id = s.customer_id")
    .whenMatchedUpdateAll(condition="s.updated_at > t.updated_at")
    .whenNotMatchedInsertAll()
    .execute())
```

### Q7. How do you make a pipeline idempotent?

**Answer:** A rerun should produce the same correct target state without duplicate or partially applied records. Use stable keys, deterministic transformations, checkpoints for incremental sources, deduplication, and merge/upsert semantics rather than blind appends for mutable data. Record batch or source offsets when appropriate, and test retries and backfills explicitly.

### Q8. How do you handle schema evolution and bad records?

**Answer:** Treat the schema as a contract. Allow compatible additive changes deliberately, capture unexpected fields for investigation, and alert or stop on breaking changes rather than silently corrupting data. Apply validation at the Silver boundary. Quarantine recoverable bad records with their reason and source metadata; fail the pipeline for violations that would make downstream results unsafe.

### Q9. How do you implement data quality checks?

**Answer:** Validate required fields, types, key uniqueness, referential integrity, acceptable ranges, and freshness. Express checks as pipeline expectations or table constraints where appropriate, and publish metrics such as accepted, rejected, and quarantined counts. Choose whether a rule warns, drops/quarantines, or fails based on business impact. Keep quality results visible to operators and data consumers.

### Q10. Batch versus streaming: how do you choose?

**Answer:** Batch is a good fit when data can be processed on a schedule and latency requirements permit it. Structured Streaming processes data incrementally and is appropriate when consumers need lower latency or continuous updates. Account for late events, state, checkpointing, recovery, and operating cost. For file workloads that should process new data incrementally but then stop, an available-now trigger can combine incremental processing with scheduled execution.

### Q11. How would you orchestrate and operate pipeline jobs?

**Answer:** Split work into observable tasks with explicit dependencies, parameters, timeouts, retries, and failure notifications. Use Workflows/Jobs or declarative pipelines for orchestration, and deploy configuration as code through Databricks Asset Bundles or the team's deployment standard. Separate development, test, and production environments; use workload-appropriate compute; and monitor run duration, freshness, failures, data volume, and spend.

### Q12. How do you improve Spark or Delta pipeline performance?

**Answer:** First inspect the query plan, Spark UI, input sizes, and skew rather than guessing. Reduce unnecessary scans and shuffles, filter early, select only needed columns, and avoid collecting large datasets to the driver. Address skew and small files, use an appropriate table layout (including liquid clustering where it fits), and compact files when justified. Right-size compute and compare cost and latency after each change. Partition only when access patterns and data volume support it.

### Q13. How do you manage late-arriving data, replay, and backfills?

**Answer:** Preserve source identifiers and event/ingestion timestamps, and define the accepted lateness window. Use event-time watermarks for bounded streaming state when appropriate, and merge corrections by stable keys and version information. Keep raw data and checkpoints under a documented retention policy. For backfills, use a controlled date/key range and idempotent writes so replay does not duplicate or overwrite newer records.

## 3. Preparing ETL data for AI agents

### Q14. How does an ETL pipeline support a retrieval-augmented generation (RAG) agent?

**Answer:** ETL prepares trusted, current, permission-aware content for retrieval. Ingest documents to governed storage, parse text and metadata, normalize and deduplicate, split into meaningful chunks, and write stable chunk records to a Delta table. Create or update a Vector Search index from that table. The agent retrieves relevant chunks at query time and uses them as grounded context. Monitor indexing lag and content freshness, and retain source identifiers so answers can cite and trace back to documents.

### Q15. What should an agent-ready chunk table contain?

**Answer:** At minimum: a stable `chunk_id`, source/document identifier, chunk text, useful metadata (such as title, URI, page, owner, or effective date), and update/version timestamps. Keep access-control metadata aligned with the source system. Enable the table/index synchronization approach required by the chosen Vector Search configuration, and ensure updates or deletes remove stale content from retrieval.

### Q16. How do you keep an agent's retrieval index fresh?

**Answer:** Make the chunk table the governed source of truth and configure a Delta Sync Vector Search index to track its changes, using the supported synchronization mode for the required freshness. Monitor source-to-index lag and failed updates. Test inserts, changed documents, deletions, and permission changes end to end; a successful ETL run alone does not prove that the agent's index is current.

## 4. Creating and deploying agents on Databricks

### Q17. How would you create an AI agent using Databricks?

**Answer:** Begin with a narrow use case, allowed actions, and a measurable quality target. A typical lifecycle is:

1. **Prepare governed data:** use the ETL pipeline to create clean Delta tables, document chunks, or other agent context under Unity Catalog.
2. **Choose the model and serving route:** select an available foundation or external model endpoint based on quality, latency, cost, and data-handling constraints.
3. **Build the agent:** define instructions, structured inputs/outputs, retrieval, and only the tools required for the task. Use a single agent first; introduce orchestration only when evaluations show it is needed.
4. **Package and trace:** implement the supported agent interface for the deployment target, log/register the model with MLflow, and enable tracing for model, retrieval, and tool calls.
5. **Evaluate before release:** run a representative evaluation set for correctness, groundedness, relevance, safety, and tool behavior; add human review for uncertain or consequential actions.
6. **Deploy and govern:** register the model in Unity Catalog and deploy it to a Model Serving endpoint using the applicable Databricks agent deployment workflow.
7. **Monitor and improve:** track quality, latency, errors, token use, and user feedback; turn production failures into new evaluation cases.

The exact SDK entry points can vary by Databricks Runtime and agent framework, so verify them against the target workspace's current documentation instead of relying on a copied deployment snippet.

### Q18. What are the core components of a production agent?

**Answer:** A model, clear instructions, typed input/output, retrieval or other context sources, a small set of narrowly scoped tools, and controls around each tool. Add state only when the use case needs it. In Databricks, Unity Catalog can govern the data and functions, Vector Search can provide retrieval, Model Serving can host the endpoint, and MLflow can support model tracking, evaluation, and tracing.

### Q19. How do you expose tools to a Databricks agent safely?

**Answer:** Keep tools task-specific, validate their arguments, enforce authorization in the tool itself, and return only the minimum required data. Unity Catalog functions can expose governed SQL or Python operations; other tools may connect to approved services through controlled interfaces. Use least privilege, managed identities or the appropriate end-user authorization model, secret management for credentials, and audit logs. Require confirmation or human approval before consequential or irreversible actions.

### Q20. When would you use a multi-agent design?

**Answer:** Use multiple agents only when distinct responsibilities or policies justify the extra coordination. For example, a supervisor might route a request to a document-retrieval specialist or a structured-data/SQL specialist, then combine validated results. Define explicit task boundaries, shared input/output schemas, timeouts, and failure behavior. Limit which tools each specialist can use. Compare against a simpler single-agent baseline because multi-agent systems add latency, cost, and more failure paths.

### Q21. How do you evaluate an agent before deployment?

**Answer:** Build a versioned test set from real user intents, expected facts or actions, hard negatives, and permission-sensitive cases. Measure retrieval quality, groundedness, factual correctness, citation quality, task completion, safety, latency, and cost. Use deterministic checks where possible and judge-based evaluation only with reviewed criteria. Run regression tests when prompts, models, indexes, or tools change, and include human review for high-impact decisions.

### Q22. How do you monitor and debug an agent in production?

**Answer:** Trace the full request path: model calls, retrieved records, tool arguments/results, errors, and timing. Track endpoint availability, latency percentiles, token cost, retrieval/index freshness, tool failure rates, and user feedback. Redact or restrict sensitive traces according to policy. Use failed traces to distinguish data-quality, retrieval, prompt, model, and tool issues; then add representative failures to the evaluation suite.

### Q23. How do you secure agent data and actions?

**Answer:** Apply least privilege to models, tables, functions, indexes, and endpoints. Ensure retrieval and tool execution respect the requesting user's permissions or use a narrowly scoped service identity with explicit authorization checks. Protect credentials with approved secret management, use private connectivity where required, and audit access and actions. Add input/output safeguards, rate limits, PII handling, and human approval for risky operations.

### Q24. An agent gives stale or incorrect answers. How do you investigate?

**Answer:** Trace the answer back through its evidence: confirm the source record is current, inspect the Bronze-to-Silver/Gold transformations and quality results, check the chunk text and metadata, verify Vector Search synchronization and retrieval results, then inspect the prompt, model response, and tool output. Compare the observed trace against a known-good evaluation case. Fix the earliest broken stage and add a regression test so the same failure is caught next time.

## 5. Rapid-fire Databricks interview questions

| Question | Strong short answer |
| :--- | :--- |
| Delta Lake vs Parquet? | Parquet is a file format; Delta adds a transaction log and reliable table operations such as ACID writes, schema controls, time travel, and `MERGE`. |
| Why keep a Bronze layer? | It preserves source history for audit, replay, and rebuilding downstream layers. |
| How do you avoid duplicate ingestion? | Track source progress with checkpoints and use stable keys plus idempotent writes. |
| What is Unity Catalog for? | Central governance, permissions, discovery, lineage, and auditing for data and AI assets. |
| What is the main agent quality dependency? | Current, well-formed, permission-aware source data and retrieval, measured with representative evaluations. |
| How do you reduce agent hallucinations? | Improve evidence retrieval, require grounded answers/citations, evaluate failures, and route uncertain cases to review. |
| What is the first choice for agent architecture? | A constrained single agent with a small toolset; add agents only when measured needs justify orchestration. |
| How do you control pipeline and agent cost? | Measure usage, right-size compute/models, process incrementally, cache safely where suitable, and set budgets/limits. |
