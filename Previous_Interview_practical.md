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