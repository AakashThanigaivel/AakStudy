# Previous Interview - Practical

## 1. Why use RAG if keyword search in Excel already works?

Keyword search and RAG solve different problems:

- **Excel keyword search** finds rows or text containing the entered words. It works well when users know exact names, IDs, or phrases.
- **RAG (Retrieval-Augmented Generation)** retrieves relevant information from multiple or large knowledge sources, understands meaning, connects facts, and generates a natural-language answer with context and citations.

For example, an Excel search for `refund` returns every row containing that word, but RAG can answer:

> “Which customer was affected by the refund delay, what policy applies, and what action should be taken?”

RAG is useful when queries are:

- Semantic: `Which accounts are at risk?`
- Cross-document: `Compare this order with the supplier policy.`
- Conversational: `What changed since the previous response?`
- Long or vague: `Summarize issues affecting the European region.`
- Based on unstructured information such as PDFs, emails, policies, or notes.

If a workbook is small and the required result is always a predictable row or cell, formulas, filtering, PivotTables, or SQL-style table search may be simpler and more deterministic. RAG should not replace Excel calculations or database queries. A good architecture uses RAG/LLM orchestration around reliable deterministic retrieval.

For Excel specifically, the best solution is often **hybrid retrieval**:

1. Read the workbook structure and preserve headers, sheet names, data types, and dates.
2. Use exact filters or keyword search for IDs and names.
3. Use semantic search for text descriptions and policies.
4. Run SQL or Python calculations for totals, comparisons, and aggregations.
5. Have the LLM explain the retrieved facts and cite the relevant sheet and cells.

## 2. How do you build RAG for structured and unstructured data?

### General RAG flow

```text
Source documents/data
        |
        v
Ingestion and validation
        |
        v
Normalize + classify + chunk
        |
        v
Index: vector store + metadata store / SQL
        |
        v
User query + query routing
        |
        v
Hybrid retrieval
        |
        v
Prompt with retrieved context
        |
        v
Grounded answer + citations
```

### Unstructured RAG

Unstructured sources include PDFs, Word documents, emails, web pages, images, transcripts, and scanned files.

1. Extract text using a document parser or OCR.
2. Preserve metadata such as source, title, page, section, date, and permissions.
3. Split text into meaningful chunks, ideally by headings or paragraphs rather than fixed character counts.
4. Add overlap where context can be split between chunks.
5. Generate embeddings for chunk text.
6. Store embeddings in a vector database and original text in an accessible content store.
7. Retrieve with semantic search, preferably combined with metadata filters and keyword search.
8. Pass only the most relevant chunks to the language model.
9. Generate an answer with page/document citations.

### Structured RAG

Structured sources include Excel, CSV, SQL databases, JSON, APIs, and tables.

1. Discover the schema: table names, columns, relationships, keys, units, and data types.
2. Store or index metadata separately from the table values.
3. Use exact lookups, SQL, filters, joins, aggregations, or Python for numerical operations.
4. Convert the natural-language question into a constrained SQL query or a predefined query function.
5. Validate generated SQL before execution:
   - Allow only approved tables.
   - Use parameterized values.
   - Reject destructive statements.
   - Add limits and enforce the user's permissions.
6. Convert the query result into concise evidence.
7. Ask the LLM to explain the evidence rather than inventing missing values.

For Excel, generated SQL is not always appropriate because Excel is a workbook rather than a database. Sheet and column metadata can drive a safer query/filter plan, for example:

```python
# Conceptual example
plan = {
    "sheet": "Sales",
    "filters": {"Region": "Europe"},
    "operations": ["SUM(Revenue)", "COUNT(OrderID)"],
    "group_by": ["Product"],
}
```

The application executes the plan using pandas or a database engine, validates the result, and then uses the LLM only for interpretation and response formatting.

### Mixed structured and unstructured RAG

Use a router to classify the query:

- Financial calculation or row lookup: use SQL/spreadsheet tools.
- Policy or explanatory answer: search documents.
- Comparison across systems: retrieve both document and table evidence.
- Follow-up question: preserve conversation context and resolve references.

Example:

```text
Question: "Why did European sales decline, and what policy caused the discount?"

1. Query Sales data for European monthly revenue.
2. Retrieve the relevant pricing/policy document.
3. Retrieve supporting campaign or region documents.
4. Combine the table values and citations.
5. Ask the LLM to explain the relationship without changing any numbers.
```

### Production concerns

- Keep a distinction between embeddings and source-of-truth data.
- Include source IDs and access-control metadata in every retrieved item.
- Use chunk-level citations and return the original document/table location.
- Evaluate retrieval separately from answer generation.
- Measure answer relevance, grounding, latency, cost, and hallucination rate.
- Re-index changed documents and handle deleted or superseded documents.
- Do not send confidential data to an embedding or LLM provider unless approved.
- Keep deterministic calculations outside the LLM when exact numbers are required.

---

## 3. Evaluating RAG and LLM output

### How would you evaluate an LLM or RAG feature before releasing it?

Start with the intended user task and the cost of a wrong answer. Create a versioned evaluation set from representative, privacy-approved requests. Include normal cases, ambiguous questions, missing evidence, adversarial inputs, permission boundaries, and the important user/data slices. For RAG cases, store expected source/chunk IDs and answer facts, not only a reference paragraph.

Evaluate each layer separately:

1. **Application and safety:** authentication, authorization, PII handling, refusal rules, tool permissions, and structured-output/schema validation.
2. **Retrieval:** expected-source Recall@k, MRR/NDCG, context precision, freshness, duplicate rate, and ACL correctness.
3. **Generation:** correctness, completeness, groundedness, citation support, instruction following, and abstention when evidence is insufficient.
4. **Operations:** latency percentiles, errors, token use, and cost per successful task.
5. **Human review:** review representative answers and judge disagreements, especially for consequential use cases.

Compare against a known-good baseline. Keep the final test set untouched while tuning, and test changes by task and user cohort rather than relying only on an overall average.

### Which metrics would you use for general LLM output versus RAG output?

| Evaluation area | Useful checks |
| :--- | :--- |
| Classification/extraction | Accuracy, precision/recall/F1, exact match, schema validity |
| Summarization or open-ended responses | Rubric-based correctness, completeness, relevance, and human preference |
| RAG retrieval | Recall@k, MRR/NDCG, context precision, expected source coverage |
| RAG answer | Groundedness, answer correctness, citation support, appropriate abstention |
| Safety/robustness | Harmful-request handling, prompt-injection resistance, privacy leakage, out-of-scope behavior |
| Production health | Error rate, p95/p99 latency, index freshness, cost, user feedback |

Use deterministic checks where possible. An LLM-as-judge can scale rubric scoring, but calibrate it against human labels and do not treat it as the sole source of truth.

### How do you test whether temperature is causing inconsistent answers?

Replay the same sanitized request with the same model/version, prompt, retrieved context, and all other generation settings held fixed. First record the production settings, then compare repeated runs at those settings with a temperature-zero run (if supported). Keep `top_p`, output-token limits, and other sampling controls constant; otherwise you cannot attribute the change. If answers become more consistent but remain incorrect, temperature was not the root cause. Low temperature can reduce variation, but it does not repair bad evidence, stale indexes, weak instructions, or model capability gaps.

## 4. Production RAG or LLM failure after several days

### The system worked at launch but started failing days later. What do you check, step by step?

First preserve request traces and contain significant user impact; do not make several production changes at once. Then follow the request through the same pipeline used at launch:

1. **Scope the incident:** determine when it started, which users/tasks are affected, and whether the issue is answer quality, freshness, latency, errors, or cost. Compare affected and healthy cohorts.
2. **Reproduce and do a temperature check:** replay a sanitized failing request with the exact production model/version, prompt, retrieved context, and decoding settings. Run repeated trials, then a controlled temperature-zero test. If the answer is still wrong, move on; do not use temperature as a blanket fix.
3. **Diff the deployment:** compare the current release with the last known-good version: model/provider version, prompt/template, token limits, dependency versions, feature flags, routing, and generation parameters. Check for silent provider or model-version changes.
4. **Check source and index freshness:** inspect ingestion schedules, failed jobs, queue lag, source versions, deletions/tombstones, embedding/chunking versions, and index synchronization. Confirm that the expected document actually reached the serving index.
5. **Inspect retrieval:** compare query rewriting, tenant/ACL filters, candidate IDs and scores, top-k, and reranker output with a known-good trace. If the expected evidence is missing or ranked too low, fix retrieval or reindexing before editing the answer prompt.
6. **Inspect assembled context:** verify that relevant evidence was not truncated, duplicated, reordered incorrectly, or mixed with superseded/conflicting sources. Confirm that citations still point to the correct source spans.
7. **Isolate generation:** replay the exact same context through the current model and a known-good model. Check groundedness, omissions, unsupported claims, output schema, refusal behavior, and token truncation.
8. **Check production dependencies:** review API errors/rate limits, retries, timeouts, vector-store health, stale caches, cache keys/tenant isolation, and traffic or query-mix changes. A delayed failure can be caused by refresh jobs, cache expiry, load, or a changing source corpus.
9. **Fix the earliest failing layer:** repair ingestion/index freshness; tune filters, hybrid retrieval, or reranking; correct context/prompt or schema validation; adjust decoding only if sampling is the cause. Consider a model change only when the same-input evaluation shows a model limitation or regression.
10. **Validate and release safely:** add the incident case to the regression set, run the full relevant offline suite, shadow or canary the fix, compare quality/SLOs/cost, monitor by cohort, and keep rollback available.

### How do you decide between a prompt fix, retrieval fix, reindex, and model change?

| What the trace shows | Likely fix |
| :--- | :--- |
| Expected source is absent, stale, or deleted content still appears | Repair ingestion, incremental updates/deletes, or reindex the affected corpus |
| Evidence exists but is not retrieved near the top | Adjust query handling, filters, hybrid search, candidate count, or reranker; prove the change on retrieval metrics |
| Good evidence is retrieved but clipped or confusing | Fix context token budget, deduplication, source ordering, or conflicting-version handling |
| Good context reaches the model but the answer ignores it or violates format | Improve grounding instructions and structured-output validation; test temperature only for demonstrated sampling variance |
| Failure appears only with a new model/provider release | Pin or roll back the version, then compare candidate models on identical prompts and contexts |
| Same failures persist across prompts and decoding settings | Benchmark a model change on task quality, safety, latency, cost, and production constraints; fine-tune only if a stable behavior gap and suitable training data justify it |

Change one layer at a time when practical. A model change should not be used to hide a stale index or broken permission filter.

### What should you monitor so the issue is caught before users report it?

Track retrieval quality proxies and index lag alongside answer quality, citation support, abstention, user feedback, model/provider version, token usage, error rate, p95/p99 latency, and cost. Slice dashboards by task, tenant, source type, and release version. Use privacy-approved traces, alerts on freshness/SLO regressions, and sampled human review. Add confirmed failures to the evaluation set so each later prompt, index, or model change is tested against them.