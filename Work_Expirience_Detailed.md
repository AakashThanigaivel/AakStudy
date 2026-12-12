# Work Experience - Interview Study Guide

## Overall Profile

- **Role:** AI Engineer
- **Company:** Photon
- **Total experience:** 6 years
- **Relevant recent experience:** Last 1.5 years
- **Primary language:** Python
- **Cloud and platform:** Azure, GCP, and Kubernetes
- **Team/scale:** Use only if asked in an interview; current notes do not contain this detail.

Use the following format when summarizing yourself:

> “I am an AI Engineer with 6 years of experience, including recent work for the last 1.5 years on enterprise AI systems. I have worked on multi-agent orchestration and Graph RAG systems for financial-document use cases. My work has included Python development, system design, agent workflow creation, Neo4j-based knowledge graphs, vector retrieval, Azure/GCP deployments, and Kubernetes.”

Do not claim a specific department, team size, number of users, or quantitative result unless you verify it.

---

# Project 1: Photon AI - Multi-Agent Orchestration System

## Short Resume Summary

> Built a custom enterprise multi-agent orchestration platform using LangGraph. A supervisor agent creates workflows dynamically by selecting and coordinating relevant sub-agents and MCP tools. The platform uses organization-level role-based access control and tracks execution through dedicated TechOps, FinOps, and AIOps operational teams.

## What the Project Does

The system translates a user's business request into an executable workflow:

1. The user submits a request.
2. The super-agent understands the request and available agents.
3. It creates a workflow from the registered sub-agents.
4. Sub-agents use tools and MCP connections to complete tasks.
5. Agent outputs are combined into a final response or action.
6. RBAC checks organization and user permissions.
7. Workflow execution, tool calls, failures, latency, and cost are monitored.

```text
User
  |
  v
Authenticated request
  |
  v
RBAC and organization policy
  |
  v
Super-agent
  |
  +--> Planner / workflow creator
  |
  +--> Sub-agent 1
  |      |
  |      +--> MCP / API / Python tool
  |
  +--> Sub-agent 2
  |      |
  |      +--> MCP / API / Python tool
  |
  v
LangGraph state and execution logs
  |
  v
Final response
```

## Super-Agent

The super-agent is the orchestration and control component.

Based on the project description, it should be explained as:

- It receives the user's intent.
- It determines which registered agents are relevant.
- It creates an ordered workflow.
- It passes only the information and tools each sub-agent is allowed to use.
- It combines sub-agent results.
- It can retry or change execution based on workflow state.

The exact implementation of planning, routing, retries, and workflow generation was not recorded. Before using these details in an interview, verify what the system actually does.

## Sub-Agents and MCP

Sub-agents perform the specialized work. MCP is used as a standard tool interface for exposing resources and actions outside the agent.

For a simple interview answer:

> “Each sub-agent is responsible for a specific capability. It does not directly control the complete process. It receives a task, calls the tools available to it through MCP or application APIs, validates the result, and returns structured output to the orchestrator.”

Python and APIs were used. Do not invent specific Python frameworks, MCP server names, or API vendors unless you remember them.

## LangGraph

The system was custom-built on LangGraph.

Use this explanation:

> “LangGraph is used to represent the workflow as a stateful graph. Nodes perform planning or agent/tool execution, and edges determine the next step. Shared state carries the original request, intermediate results, workflow status, and final output.”

In LangGraph, you should be able to discuss:

- Nodes
- Edges
- Conditional routing
- State
- Checkpointing
- Reducers
- Tool nodes
- Interrupts or human approval
- Retry and loop prevention
- Parallel and sequential execution

Only describe features you know were implemented.

## Dynamic Workflow Creation

When an organization registers agents, the super-agent can select them to create a workflow.

Example:

```text
Available agents:
- Market research agent
- Data analysis agent
- Report generation agent
- Approval agent
```

A user request such as “Analyze this information and prepare a report” could create:

```text
Data analysis -> Report generation -> Approval
```

A more complex request could run some agents in parallel and merge their results.

## RBAC

The project description says the platform has organization-level RBAC.

A safe explanation is:

> “Access control limits which agents and tools a user or organization can access. The orchestrator is not allowed to call a tool merely because it is available in the registry. It must also pass the application's authorization checks.”

Do not claim role names, token implementation, policy engine, row-level rules, or tenant model if these are not confirmed.

## State and Observability

LangGraph is used for workflow and execution state.

The project has three dedicated operational areas:

- **TechOps:** technical availability and system reliability
- **FinOps:** cost, usage, and budget-related monitoring
- **AIOps:** agent behavior, model/tool failures, performance, and operational intelligence

A strong answer can say:

> “Execution must be logged at workflow, agent, and tool levels. This makes it possible to inspect why a workflow chose a particular agent, where it failed, how long it took, and what resources or model calls were used.”

Before an interview, prepare an example log containing:

- Request ID
- Organization ID
- User or service identity
- Workflow ID
- Agent name
- Tool name
- Start and end time
- Status
- Error code
- Token usage
- Cost
- Trace or correlation ID

## Typical Questions

### Why use a super-agent?

> A super-agent separates workflow planning from specialized execution. It allows one request to use the right group of domain-specific agents without hardcoding every possible sequence.

### What is the difference between agents and tools?

> An agent decides and reasons about a task. A tool performs a deterministic action, such as calling an API or running Python code. MCP can expose those tools to sub-agents through a standard interface.

### How are workflows prevented from becoming infinite loops?

> Use maximum steps, execution timeouts, visited-agent checks, state validation, termination conditions, and human approval for risky steps.

### How do you avoid tools using excessive privileges?

> Apply RBAC outside the model, use the least-privilege principle, validate tool arguments, approve risky actions, and use audited service identities.

### How do you handle failures?

> A sub-agent should return a structured success or failure result. The orchestrator can retry transient failures, use fallback tools or agents, stop safely, or return an actionable error.

### How do you combine outputs?

> A workflow should pass typed intermediate results into a shared state schema. The final agent or orchestrator validates and combines these results rather than assuming raw text is reliable.

### How does MCP help?

> MCP gives agents a standardized way to discover and call tools and data sources. It can reduce direct integration code, although authentication, authorization, schemas, and monitoring are still required.

### What is TechOps, FinOps, and AIOps in this system?

> TechOps monitors technical health and infrastructure. FinOps tracks spend and resource efficiency. AIOps monitors AI behavior, including agent selection, tool failures, latency, quality, and cost. They complement rather than replace each other.

## STAR Example

**Situation:** Organizations use multiple AI capabilities but need a controlled way to combine them.

**Task:** Build an orchestration layer that creates and executes workflows while respecting user and organization access.

**Action:** Use a LangGraph-based super-agent to plan workflows, registered sub-agents to perform specialized tasks, MCP/tools for execution, shared state for intermediate results, and operational logging.

**Result:** The platform can connect agents and dynamically create workflows. Add a real measured result here only if available.

---

# PHTN.ai Platform Overview (Enterprise Agentic AI Platform)

> **Summary:** An end-to-end agent management platform covering the full agent lifecycle: onboarding, orchestration, deployment, governance, and monitoring. It is schema-driven and no-code, with **Databricks as the control plane** (managed from the platform) and **Snowflake as the data plane** (storing agent logs and related data).

```text
No-code design page (schema)
  -> Superagent + sub-agents (+ MCP servers, RAG)
  -> Generic multi-agent orchestration
  -> Deploy to Kubernetes (Azure) or to Databricks
       -> OPA sidecar (policy and guardrails)
       -> Agent gateway / LLM gateway (APISIX)
  -> OpenTelemetry -> Logstash -> Elasticsearch -> Kibana
       -> TechOps / FinOps / AIOps dashboards
  Control plane: Databricks   |   Data plane: Snowflake
```

## 1. Agent Creation and Framework

1. **Enterprise agentic AI platform:** built to manage the complete lifecycle of AI agents in one place.
2. **Superagent and sub-agent framework:** fully schema-driven, with a dedicated design page so agents can be created with no code.
3. **Generic orchestration:** agents created on the platform can be combined into multi-agent orchestrations, so many use cases can be built from the same building blocks without custom code.
4. **MCP and RAG:** MCP servers can be registered, and RAG can be integrated for any agent that needs it.

## 2. Deployment, Security, and Identity

5. **Login:** Okta-authenticated access to the platform.
6. **Secrets and authentication:** supported methods are OAuth, API key, JWT, and others. Each is set up as an **identity federation (IDF)** entry. For example, for OAuth it holds the token endpoint, client ID, and client secret. An IDF is linked to a **vault**: secret values go to the vault (for example Azure Key Vault) and the remaining basic details are stored in the database. Vault details are registered under **Access Control**, in the same section as IDF.
7. **Deployment:** superagents and sub-agents deploy to Kubernetes clusters and namespaces on Azure.

## 3. Governance and Gateway

8. **OPA policies:** hosted on the platform and run as a **sidecar with every deployment of every agent**, for policy and guardrail enforcement.
9. **AI Gateway (APISIX):** two gateways, associated separately.
   - **Agent gateway:** agents are attached to it.
   - **LLM gateway:** models are attached to it.

## 4. Observability (Three Pillars)

10. Every agent and superagent run is monitored through three dashboards, fed by **OpenTelemetry** (spans, traces, and metrics) shipped to an **ELK stack**: Logstash normalizes and enriches the data before indexing, and Kibana surfaces it in the dashboards.

| Pillar | What it shows |
| :--- | :--- |
| **TechOps** | Technical and operational data: traces, logs, latency, request counts, tool calls, error rates |
| **FinOps** | Financial data: token usage, cost per request, spend by agent |
| **AIOps** | AI quality and compliance: LLM-as-a-judge scores, policy violations, hallucination, toxicity, guardrail triggers |

## 5. Control Plane and Data Plane

11. **Databricks is the control plane:** Databricks agents, models, and policies can be controlled from the platform. **Snowflake is the data plane:** agent logs and related data can be stored in Snowflake.

## 6. External Platform Integration

12. **Onboarding external agents:** Databricks and Snowflake agents can be pulled into the platform and used in orchestrations like any native agent.
13. **Continuous sync:** the platform stays in sync with registered external platforms. Any change made in Databricks is tracked in PHTN.ai, so agents, models, and policies can be fully controlled from the platform.
14. **Deploying native agents to Databricks:**
    - **Via CLI:** download the agent code from the platform. It is a schema-driven template that runs entirely on the schema produced by the no-code design.
    - **Directly from the platform:** deploy to Databricks without leaving the UI.

## Interview Questions on the Platform

### How would you describe the platform in one line?

An end-to-end, no-code, schema-driven agent management platform that covers onboarding, orchestration, deployment, governance, and monitoring, with Databricks as the control plane and Snowflake as the data plane.

### Why is it schema-driven?

The agent design page produces a schema, and the runtime and the downloadable deployment template both run entirely from that schema. This means agents are created without custom code, and the same definition deploys consistently to Kubernetes or Databricks.

### How are secrets handled?

Through identity federation entries (OAuth, API key, JWT). Secret values live only in the vault (for example Azure Key Vault); the database keeps only the non-secret details. The vault is registered under Access Control.

### How are guardrails enforced?

OPA policies run as a sidecar with every agent deployment, so policy checks happen next to the agent at runtime. The gateways add a second layer: the agent gateway for agents and the LLM gateway for models, both on APISIX.

### Why two gateways?

They control different traffic: the agent gateway governs access to agents, and the LLM gateway governs access to models (routing, limits, and usage). They are attached and managed separately.

### How does observability work?

Agents emit OpenTelemetry spans, traces, and metrics, which go to ELK (Logstash normalizes and enriches, Elasticsearch indexes, Kibana shows dashboards). Three dashboards cover TechOps (reliability), FinOps (cost), and AIOps (quality and compliance).

### What does control plane vs data plane mean here?

Databricks is the control plane: agents, models, and policies are managed and controlled from the platform. Snowflake is the data plane: agent logs and related data are stored there.

### How do you integrate external agents?

Databricks and Snowflake agents are onboarded into the platform and used in orchestrations like native agents. Continuous sync tracks changes made in Databricks, so everything stays controllable from PHTN.ai.

### How do you deploy a native agent to Databricks?

Either through the CLI, by downloading the schema-driven agent code template from the platform, or directly from the platform UI without leaving it.

---

# Project 2: Secret - Graph RAG for Financial Documents

## Short Resume Summary

> Worked on a Graph RAG system for financial documents using Neo4j and vector retrieval with FAISS. Documents are represented and queried with graph relationships so retrieval can use connected information rather than isolated text chunks. The project uses document ingestion from S3 and a custom DSS client tool.

Do not say “level adjusted” is implemented without an exact definition. Ask or recall:

- Was it parent-to-child document hierarchy?
- Were documents normalized at an entity or reporting level?
- Did it mean consolidated versus subsidiary financial values?
- Did it mean document sections at different detail levels?
- Did it mean permissions at document levels?

## Problem

Financial users often need answers that combine:

- Multiple reports
- Related companies or entities
- Fiscal periods
- Sections
- Figures
- Cross-references
- Supporting definitions or policies

A normal vector-only RAG system may find semantically similar text but miss linked evidence. A graph helps preserve relationships between documents and entities.

## What Graph RAG Means

Graph RAG combines:

1. A graph of entities and relationships.
2. Vector search for semantic text retrieval.
3. Graph traversal for connected evidence.
4. An LLM to produce the grounded answer.

```text
Financial documents
        |
        v
S3 / DSS ingestion
        |
        v
Parsing and extraction
        |
        v
Neo4j graph + FAISS/Neo4j vectors
        |
        v
Question
        |
        v
Entity extraction + vector search + graph traversal
        |
        v
Relevant evidence and citations
        |
        v
Grounded response
```

## Confirmed Technology

- **Python:** primary implementation language
- **Neo4j:** graph database
- **FAISS:** vector retrieval
- **S3:** document source
- **DSS:** custom client tool used for document access or processing
- **Deployment:** Azure and GCP
- **Orchestration:** Kubernetes
- **Vector implementation:** FAISS and Neo4j vector capability were both mentioned

The exact parser, embedding model, chunk size, graph node types, relationship types, and evaluation process were not supplied.

## Recommended Libraries and Model Baseline for Missing Stages

The project notes confirm Python, S3, a custom DSS client, Neo4j, and FAISS. They do **not** confirm the parser/OCR, chunking library, embedding model, reranker, entity-extraction model, or evaluation framework below. Treat this as a defensible implementation recommendation, not a claim about what the project already used. Benchmark on representative financial documents before selecting a production configuration.

| Pipeline stage | Recommended starting point | What it does / why it fits |
| :--- | :--- | :--- |
| Digital PDF parsing and layout | **Docling** | Extracts document structure, reading order, and tables from digital PDFs so headings, page references, and financial tables are not flattened into untraceable text. |
| Scanned PDF/image OCR | **PaddleOCR with PP-StructureV3** | Open-source OCR and document-structure tools for text, layout, and tables. Run it on scanned/image pages; use OCR confidence checks and compare extracted financial values with the source because OCR can misread digits and signs. |
| Chunking | **Structure-aware Python chunker**, optionally using **LlamaIndex `HierarchicalNodeParser` / `SentenceSplitter`** | Split by document section and preserve table rows as separate, traceable units. Hierarchical nodes support precise child-chunk retrieval with parent-section context. Store `document_id`, `chunk_id`, page, section, company, fiscal period, version, and permissions with each chunk. |
| Embeddings | **BAAI/bge-m3** via **FlagEmbedding** as a multilingual dense/sparse baseline; **BAAI/bge-large-en-v1.5** is a strong English-only alternative | Converts chunks and queries into vectors for semantic search. Keep the model and vector dimension fixed within an index version; evaluate on actual financial questions before committing. |
| Vector retrieval | **FAISS** (already confirmed) | Local/application vector similarity search. Use exact search as a baseline, then benchmark ANN indexes such as HNSW or IVF for the corpus and latency target. Store a stable mapping from FAISS IDs to chunk metadata and source text. |
| Exact-term retrieval | **BM25**, using `rank_bm25` for a simple prototype or OpenSearch for a managed/distributed service | Recovers exact company names, account codes, report IDs, and financial terms that dense retrieval can miss. Combine with vector results only after evaluating hybrid ranking. |
| Reranking | **BAAI/bge-reranker-v2-m3** as a cross-encoder, run with **FlagEmbedding** or a compatible CrossEncoder wrapper | Scores each query and retrieved passage together, improving ordering of a small candidate set. Retrieve broadly, rerank narrowly, and measure the latency/quality trade-off; do not run it across the full corpus. |
| Entity and relationship extraction | Schema-constrained LLM output validated with **Pydantic**; **GLiNER** is an optional open-source entity-mention extractor | Structured output and validation help keep entities/edges within an agreed ontology. GLiNER can find entity mentions, but it does not by itself establish that a relationship is true. Preserve source spans and confidence for every extracted fact. |
| Entity resolution | Canonical IDs and alias tables, with **RapidFuzz** as a candidate string-matching helper | Helps find spelling and alias variations before graph writes. Similarity scores should propose matches, not silently merge entities; use thresholds and review ambiguous matches. |
| RAG evaluation | A versioned, human-reviewed golden set plus **Ragas** for supporting RAG metrics | Tests retrieval/context and answer quality. Use automated scores as diagnostics, verify them against human labels, and include exact financial-value and citation checks. |
| Answer-generation model | No generation model was confirmed. Choose an approved hosted or self-hosted instruction model by testing answer correctness, groundedness, citation support, privacy, latency, and cost on the same golden set. | There is no universally best LLM for this workload; the winning model is the one that meets the use-case and deployment constraints on measured data. |

For English-only data and an existing BGE baseline, keep `bge-large-en-v1.5` and a compatible BGE reranker for a controlled comparison. For multilingual documents, start with the BGE-M3 embedding/reranking family. Changing an embedding model requires a compatible, versioned vector index and re-embedding its contents.

**Interview-safe wording:** “The confirmed implementation used Python, S3/DSS, Neo4j, and FAISS. The notes do not identify the OCR, chunker, embedding, or reranker. For a new or improved version, I would benchmark Docling for digital PDF structure, PaddleOCR PP-StructureV3 for scanned pages, structure-aware chunks, BGE-M3 embeddings, and a BGE cross-encoder reranker against a reviewed financial-question set.”

## Suggested Graph Model

Use the following only as a design example unless these exact types exist:

```text
(:Document)
(:Section)
(:Company)
(:FiscalPeriod)
(:FinancialMetric)
(:Claim)
(:Source)
```

Possible relationships:

```text
(Document)-[:CONTAINS]->(Section)
(Section)-[:REFERENCES]->(Section)
(Document)-[:BELONGS_TO]->(Company)
(Document)-[:REPORTS_FOR]->(FiscalPeriod)
(Section)-[:MENTIONS]->(FinancialMetric)
(FinancialMetric)-[:HAS_VALUE_AT]->(FiscalPeriod)
```

Do not claim these names or properties as implemented. They are a useful way to explain graph modeling.

## Level Adjustment

The project name and short description mention level adjustment, but no implementation detail was provided.

Possible meanings:

- Traversing a document hierarchy from summary to detail.
- Moving between consolidated and subsidiary levels.
- Adjusting retrieval depth for top-level, section-level, or line-item-level information.
- Applying organization/document authorization levels.

When asked, answer with the known fact that linked documents use level-adjusted retrieval, but ask for the exact meaning if the interviewer asks for details. Never invent the level algorithm.

You can ask to clarify in the same sentence:

> “We handled the relationships according to document level. I would need to verify whether you mean the hierarchy logic or the final implementation details.”

A stronger answer is prepared once you recall:

- whether each level is stored in Neo4j
- whether graph traversal depth differs by level
- how a parent, child, or peer document is selected
- whether values are aggregated or adjusted
- whether level determines permissions

## Vector Search with FAISS

FAISS may be used to find document chunks that are textually or semantically close to a query.

Typical flow:

1. Extract text.
2. Split text into structure-aware, traceable chunks.
3. Generate embeddings with one versioned embedding model (BGE-M3 is a recommended multilingual baseline; it was not confirmed as the project's model).
4. Store vectors in FAISS or retrieve through FAISS indexes.
5. Search for the query embedding.
6. Use metadata such as document ID, level, date, or organization to filter results.
7. Combine vector results with Neo4j evidence.
8. Optionally rerank a small candidate set with a cross-encoder such as `BAAI/bge-reranker-v2-m3`, then return grounded context with source citations.

If both FAISS and Neo4j vectors are used, distinguish their roles:

- FAISS: local or application vector index
- Neo4j vector: storing or querying vectors near graph entities

Do not claim a hybrid implementation until confirmed.

## Ingestion

The confirmed source is S3 and a custom DSS client tool.

Possible flow:

```text
Document arrives in S3
  |
  v
DSS client retrieves or stages the document
  |
  v
Document parser / OCR
  |
  v
Text, tables, sections, and metadata extraction
  |
  v
Entity and relationship extraction
  |
  v
Neo4j graph update
  |
  v
Embedding generation
  |
  v
FAISS/Neo4j vector index update
```

The exact parser, OCR engine, chunking library, embedding model, and extraction model were not supplied. The recommended options and their purpose are listed above; do not describe them as implemented unless verified.

## Graph Retrieval Example

Example natural-language question:

> “How did the company's revenue change from the previous year, and which section supports it?”

A safe conceptual flow is:

1. Detect the company and time period.
2. Search vector indexes for relevant revenue text.
3. Find matching document and section nodes in Neo4j.
4. Traverse relationships for prior-year data and cross-references.
5. Rank evidence.
6. Return retrieved values with document, section, and page-level citations.

This example must be adapted to the actual graph model.

## Difference Between Graph RAG and Vector RAG

| Vector RAG | Graph RAG |
|---|---|
| Finds text with similar meaning | Finds text plus linked entities and relationships |
| Works well for broad semantic search | Works well for multi-hop and hierarchical questions |
| May miss relationship context | Preserves references and document structure |
| Simple to implement | More complex to extract and maintain |

For exact financial calculations, the graph should not be the only source. SQL, structured tables, or validated calculation functions should perform aggregation.

## Evaluation

No evaluation metrics were supplied. Before interviews, prepare numbers for:

- Retrieval precision
- Retrieval recall
- Answer correctness
- Grounding/citation accuracy
- Average and P95 latency
- Number of documents
- Number of graph nodes and relationships
- Monthly or daily query volume
- Supported concurrent users

For a new evaluation plan, use a small reviewed golden set containing the query, expected source/chunk IDs, expected financial facts, and citation locations. Measure retrieval recall/ranking separately from answer correctness, groundedness, citation support, and abstention. **Ragas** can provide automated RAG diagnostics; validate judge-based results with human review, especially for financial figures.

If no metrics exist, say:

> “We used functional and human review rather than production-scale benchmark metrics.”

Do not say an accuracy percentage you cannot verify.

## Security

Financial documents require:

- Tenant and organization isolation
- Role-based access
- Document-level authorization
- Encryption in transit and at rest
- Audit logs
- Secret management
- Safe extraction and LLM prompts
- Protection against prompt injection
- Data retention and deletion policies

Only discuss controls that were actually implemented.

---

# Common Graph RAG Interview Questions

## Why did you use Graph RAG?

> Vector search found relevant text, but financial questions often require connected entities, documents, periods, and references. Neo4j preserved those relationships and allowed retrieval beyond isolated text chunks.

## What is the graph schema?

Answer only after checking the real Neo4j schema. A placeholder answer:

> “The exact entity and relationship names need to be verified, but the graph represented financial documents and their connected information. Retrieval used document, section, entity, and relationship context.”

## How did you extract relationships?

> “I would explain the actual parser and LLM extraction flow. The document ingestion pipeline classified content, extracted relevant entities and relationships, and wrote them into Neo4j.”

Do not claim a specific LLM or prompt implementation without confirmation.

## How did you chunk documents?

The actual chunking method was not supplied, so do not claim one was used. A recommended answer for a new implementation is:

> “I would parse the PDF into layout-aware sections, then make section-aware chunks and keep financial tables intact with page and source metadata. I would use a hierarchy-aware splitter such as LlamaIndex `HierarchicalNodeParser` when child-level search needs parent-section context, and benchmark chunk sizes against real questions.”

Useful approaches to mention:

- fixed chunks
- section-aware chunks
- table-aware chunks
- paragraph chunks
- page-level chunks
- overlap

Do not claim a method unless it is verified.

## What would you use for reranking?

The project notes do not confirm a reranker. For a recommended implementation, retrieve candidates from FAISS first, then use a cross-encoder such as **`BAAI/bge-reranker-v2-m3`** to score each query-passage pair and reorder only that small candidate set. This can improve precision for financial questions but adds inference latency. Keep the source IDs and scores for debugging, and compare retrieval recall, answer quality, and latency with and without reranking.

## How did you combine FAISS and Neo4j?

A strong general explanation:

> “FAISS was used for semantic candidate retrieval. Neo4j was used to identify the corresponding nodes and traverse relationships for supporting and linked evidence. Retrieved evidence was ranked, deduplicated, and provided to the LLM with source references.”

## How did you prevent hallucinations?

- Retrieve evidence before generation
- Include source metadata
- Use structured prompts
- Require citations
- Reject unsupported values
- Use deterministic calculations for numbers
- Validate generated entities and relationships
- Show uncertainty when evidence is missing

## How did you update the graph?

You should explain:

- document unique ID
- ingestion status
- duplicate handling
- delete or replacement behavior
- versioning
- transaction updates
- re-indexing
- graph and vector consistency

Do not claim implementation details until verified.

## How did you scale retrieval?

Discuss only confirmed components:

- S3 for document storage
- Neo4j for graph storage
- FAISS for vector search
- Kubernetes for deployment
- Azure/GCP infrastructure

Then explain the typical scaling techniques:

- indexed graph properties
- indexed vector search
- metadata filtering
- caching
- batch ingestion
- asynchronous processing
- horizontal service scaling
- approximate nearest-neighbor FAISS indexes (HNSW or IVF) when exact vector search no longer meets measured latency/capacity goals

For the missing model/library details, refer to **Recommended Libraries and Model Baseline for Missing Stages**. Separate confirmed tools from proposed improvements when answering.

## Practical question: Graph RAG tested well, but production is slow and inaccurate. How do you evaluate and fix it?

**Answer:** I would treat quality and latency as one production incident, establish a known-good comparison, and trace representative requests through the full pipeline before changing components. I would not assume the graph or the LLM is automatically the cause.

1. **Scope and baseline:** identify when the regression started, affected tenants and question types, and whether it is consistent or load-dependent. Compare production with the last known-good test run: code, prompt, model/provider version, graph and vector index versions, source-data snapshot, configuration, and query mix. Use privacy-approved traces and a fixed, representative evaluation set.
2. **Measure end-to-end and per-stage latency:** record p50/p95/p99 and errors for queueing, query/entity resolution, vector search, graph traversal, reranking, context assembly, and each model call. Capture candidate counts, traversal depth, context/token sizes, retries, and cache hits. This distinguishes slow retrieval from model time, contention, cold starts, or retries.
3. **Separate retrieval from answer quality:** for each evaluation question, check expected-source Recall@k and ranking (MRR/NDCG), then assess answer correctness, groundedness, citation support, and abstention when evidence is missing. For financial questions, verify values and periods against source evidence or deterministic calculations. Review results by question type, tenant, document type, and release rather than relying on one aggregate score.
4. **Find the earliest failing stage:** check source freshness, failed ingestion, deletes and superseded documents, extraction/entity-resolution errors, metadata and access filters, and graph/vector consistency. Inspect retrieved IDs and scores, graph paths, reranker output, and the final context for missing, irrelevant, conflicting, duplicated, or truncated evidence. If retrieval is sound, replay the identical context through the production model to isolate generation.
5. **Fix only the demonstrated bottleneck:** repair stale or malformed data and reindex when needed; improve entity resolution, filters, hybrid retrieval, or ranking when relevant evidence is missed; bound graph traversal depth/fan-out and candidate counts, add appropriate indexes, and inspect query plans when graph work dominates latency. Parallelize independent retrieval paths where safe, rerank only a limited candidate set, and reduce unnecessary context or model calls. Consider caching only with correct document-version and tenant/permission scoping. Change the model or prompt only if the same-input evaluation shows a generation problem.
6. **Validate and release safely:** add confirmed production failures to the versioned regression set. Compare the fix against the baseline for retrieval and answer metrics, p95/p99 latency, errors, and cost. Shadow or canary the change, monitor by cohort, retain rollback, and expand only when quality and service targets hold.

| Evidence from traces/evaluation | Next investigation |
| :--- | :--- |
| Expected evidence is missing, stale, or filtered out | Ingestion, index freshness, entity resolution, metadata/ACL filters, and graph/vector consistency |
| Evidence exists but ranks poorly or graph traversal returns noisy paths | Candidate generation, hybrid retrieval, ranking, traversal depth/fan-out, and deduplication |
| Correct evidence is retrieved but omitted, clipped, or contradicted in context | Context assembly, token budget, source ordering, and document/version conflicts |
| Correct context reaches the model but answers remain unsupported or wrong | Prompt/model behavior, output validation, abstention, and deterministic handling of financial values |
| Quality is acceptable but p95/p99 is high | Per-stage timings, graph query plans/indexes, candidate volume, reranker/model time, retries, queueing, and concurrency |

**Concise interview version:** “I’d first compare production with a known-good run and trace latency and evidence at every stage. I’d evaluate retrieval separately from answer correctness and citations, then fix the earliest failing layer—freshness or entity linking, retrieval or graph traversal, context assembly, or generation. I’d optimize the measured latency bottleneck, add the failure cases to regression tests, and canary the fix against quality, p95/p99, error, and cost guardrails.”

## How did you handle interlinked documents?

> “Interlinked documents are represented through graph relationships instead of being treated as independent chunks. Traversal retrieves references and supporting content related to the requested entity or document.”

Follow with a concrete but noninvented example once you define “level.”

---

# Project 3: Agentic AI - Know Your Supplier (KYS) Automation

## Short Resume Summary

> Built an Agentic AI-based Know Your Supplier automation workflow for a large banking network in France. Used LangGraph to coordinate five specialized agents for supplier database validation, business-risk assessment, adverse-media investigation, missing-information outreach, and final risk recommendation. The workflow reduced processing time from approximately 255 minutes to 31 minutes per supplier, nearly an 88% improvement.

## Business Problem

The supplier onboarding assessment was handled manually. The process included:

- checking whether the supplier already existed in an internal database
- evaluating country, industry, and delivery-reputation risks
- reviewing adverse news about the company and major stakeholders
- requesting missing mandatory information
- producing a final supplier-risk assessment

The manual process took approximately 255 minutes per supplier.

## Solution Summary

The solution was a stateful LangGraph workflow with five specialized agents:

1. **Database Validation Agent**
2. **Business Risk Assessment Agent**
3. **Negative News Investigation Agent**
4. **Outreach Agent**
5. **Final Assessment Agent**

The overall result was approximately 31 minutes per supplier, about 224 minutes saved and an 87.8% reduction in processing time.

```text
Supplier Request
      |
      v
Database Validation Agent
PostgreSQL via MCP
      |
      v
Business Risk Assessment Agent
French internal risk repository + RAG
      |
      v
Negative News Investigation Agent
D&B + Tavily
      |
      v
Information Completeness Check
      |
      +--> Missing information --> Outreach --> Approval --> Requestor response
      |                                  |
      |                                  v
      |                         Resume from relevant agent
      |
      +--> Information complete
                |
                v
        Final Weighted Risk Assessment
                |
                v
Proceed | Senior-management approval | Do not engage
```

## Agent Responsibilities

### 1. Database Validation Agent

Received supplier information and checked the internal PostgreSQL database to determine whether the supplier or company already existed.

PostgreSQL was accessed through MCP, allowing database operations to be exposed as standardized tools instead of embedding database logic directly in an LLM prompt.

### 2. Business Risk Assessment Agent

Assessed three risk dimensions:

- **Country risk:** risk associated with the supplier's country
- **Industry risk:** risk associated with the supplier's business sector
- **Delivery reputation:** reliability in delivering products or services

An internal French risk-score repository was used with vector retrieval and RAG. Relevant context was retrieved and passed to the LLM for structured interpretation.

### 3. Negative News Investigation Agent

Investigated potential reputational risks involving the company and major stakeholders.

- Dun & Bradstreet was used to retrieve company ownership and shareholder information.
- Tavily was used to search adverse media.
- The LLM evaluated whether the retrieved results were relevant to the same company or stakeholder and produced supporting context.

Adverse-news results should be treated as evidence candidates until entity matching and relevance are verified.

### 4. Outreach Agent

Checked for missing mandatory supplier information.

When fields were missing, it:

1. identified the missing fields
2. generated a contextual email
3. submitted the email to an approval workflow
4. sent it to the original requestor after approval
5. resumed the graph from the relevant stage after the missing information was received

### 5. Final Assessment Agent

Consolidated the outputs from earlier agents and produced a supplier-risk assessment.

The final design used a weighted-average score based on the three business-risk dimensions. The supplied discussion mentioned a final score out of 4 and these thresholds:

| Final score | Decision |
| :--- | :--- |
| Above 3 | No major concerns; proceed through normal onboarding |
| Between 2 and 3 | Requires senior-management approval |
| Below 2 | Recommendation not to engage |

The 30/30/40 weights shown in earlier interview notes are illustrative examples only. The exact weights and whether higher scores mean better or worse risk must be confirmed before using them.

## LangGraph Architecture

LangGraph represented the supplier assessment as a stateful graph:

- **State:** supplier information and outputs from completed agents
- **Nodes:** specialized agents and routing or validation functions
- **Edges:** execution paths between nodes
- **Conditional edges:** route work based on missing information or assessment outcome
- **Human approval:** medium-risk or approval-required decisions can pause for an authorized reviewer
- **Resumption:** missing-information responses update state and resume relevant processing rather than restarting all completed work

Do not claim that LangGraph checkpointing or interrupts were implemented unless their exact implementation is confirmed. Those concepts can still be discussed as design options or implementation possibilities.

## Why LangGraph

> “The KYS process had several specialized stages, conditional paths, state, and approval checkpoints. LangGraph was suitable because it modeled each responsibility as a node and controlled execution with stateful nodes, edges, and conditional routing.”

LangGraph was also useful for keeping database, risk, adverse-media, outreach, and final-decision responsibilities modular and easier to maintain or debug.

## Why Multiple Agents

> “Each agent had a different responsibility and toolset. Database validation required PostgreSQL and MCP, business-risk assessment required an internal retrieval repository, adverse-media investigation required D&B and Tavily, outreach required email and approval workflow integration, and the final agent consolidated outputs under predefined rules.”

## RAG in the Project

The business-risk repository contained internal French country and industry risk information.

A safe explanation is:

> “For business-risk assessment, we retrieved relevant internal risk information for the supplier's country and industry and passed that context to the LLM. The retrieved evidence supported the risk interpretation instead of relying only on pretrained model knowledge.”

Before an interview, confirm:

- which vector database was used
- which embedding model was used
- chunking and metadata strategy
- retrieval and reranking behavior
- whether source citations or document IDs were retained

## Processing-Time Improvement

The supplied figures show:

- **255 minutes:** manual or baseline processing time
- **31 minutes:** automated processing time
- **224 minutes:** time saved
- **87.8%:** reduction

Prepare to explain whether 31 minutes is active processing time or elapsed end-to-end time, and whether requestor response time was included or excluded. If that information is unavailable, describe the figures as supplied estimates and do not add unsupported benchmarks.

## Risk Scoring

The weighted-score formula can be explained generally:

\[
S = W_cC + W_iI + W_dD
\]

Where `C`, `I`, and `D` are the country, industry, and delivery scores, and the weights should add up to 1.

A 30/30/40 example can demonstrate the idea, but it must not be presented as the implemented formula:

\[
S = (3.5 \times 0.3) + (3.0 \times 0.3) + (4.0 \times 0.4) = 3.55
\]

Confirm that a higher score always means lower risk or better suitability. Negative-media findings may require separate escalation rules rather than being absorbed silently into an ordinary average.

## Human-in-the-Loop

Medium-risk suppliers were routed to a senior-management approval path.

> “The system generated the assessment and recommendation automatically, but decisions in the medium-risk range required authorized human review. This kept an AI system from making the final sensitive onboarding decision by itself.”

Confirm whether human approval was implemented for outreach email approval, medium-risk supplier decisions, or both.

## Hallucination and Reliability Controls

Safe defensive measures discussed in the project should be described as requirements or implemented controls only after verification:

- Ground LLM responses in retrieved risk information and external evidence
- Separate evidence retrieval from deterministic final scoring
- Preserve source URLs or reference IDs
- Validate entity matching for adverse news
- Use structured agent outputs
- Escalate missing critical evidence
- Require human review for material or medium-risk decisions
- Retry transient external-service failures
- Preserve completed agent outputs and workflow state

## Technical Follow-Up Answers

### MCP

> “MCP, or Model Context Protocol, provides a standardized interface for agents to use external tools and data sources. In this project, MCP exposed PostgreSQL operations to the database-validation agent.”

### Preventing duplicate tool calls

> “Database validation identified an existing supplier first, and the workflow should use idempotency keys or stable supplier/request IDs for external actions. Retries should not send duplicate outreach emails or recreate duplicate records.”

### Handling Tavily results

> “Search results are evidence candidates, not confirmed findings. The system or reviewer should verify company identity, stakeholder identity, source relevance, and whether the result is an allegation, investigation, or confirmed event.”

### Handling agent failures

> “Failures should be handled at the node or integration level. Transient failures can use bounded retries, while completed outputs should be preserved. Critical missing evidence should produce an incomplete or escalated state, not a clean risk assessment.”

### Securing MCP database access

> “Database access should use scoped credentials, least privilege, read-only access where practical, input validation, restricted queries, authentication, and audit logs.”

## Typical Interview Questions

### What is the role of LangGraph?

> “LangGraph represented the supplier process as stateful nodes and conditional edges. It controlled execution, passed shared state between agents, routed missing-information and approval paths, and allowed processing to resume from a relevant node.”

### What happens if information is missing?

> “The workflow identifies missing mandatory fields, the outreach agent drafts an email, and the email goes through approval. After the requestor responds, workflow state is updated and execution resumes from the relevant processing node instead of rerunning the entire process.”

### How do you prevent hallucinations?

> “The system separates retrieval from final scoring. Risk evidence comes from the internal repository and external sources, agent outputs are structured, sources are preserved, and a defined score formula produces the final result rather than allowing the LLM to freely invent a score.”

### How would you evaluate the system?

> “I would use separate datasets for database matching, risk retrieval, entity resolution, adverse-news relevance, missing-information detection, email quality, and final-decision consistency. Metrics would include retrieval recall and precision, entity-matching accuracy, source support, decision consistency, human override rate, average and P95 latency, and approval outcomes.”

### How would you scale the system?

> “I would use stateless or queue-based workflow workers, persistent workflow state, rate limits for external APIs, retries and circuit breakers, caching where appropriate, indexed database queries, and monitoring for agent, tool, approval, and end-to-end latency.”

## STAR Example

**Situation:** A banking supplier-assessment process required multiple manual checks and took approximately 255 minutes per supplier.

**Task:** Automate the workflow while maintaining reliable evidence retrieval and human oversight for sensitive decisions.

**Action:** Built a LangGraph workflow with five specialized agents, MCP-based PostgreSQL access, RAG for internal French risk information, D&B and Tavily integrations, conditional missing-information routing, approval checkpoints, and a structured weighted final assessment.

**Result:** Reduced the supplied processing estimate from approximately 255 minutes to 31 minutes per supplier, representing nearly an 88% improvement and about 224 minutes saved per supplier.

## Confirm Before the Interview

- [ ] Vector database, embedding model, reranker, and RAG implementation
- [ ] Exact names and versions of the multiple LLMs
- [ ] Whether LangGraph checkpointing or interrupts were used
- [ ] Exact weighted-score formula and actual weights
- [ ] Whether higher scores mean lower or higher risk
- [ ] Exact threshold behavior and final decision rules
- [ ] Whether 31 minutes is active processing or elapsed time
- [ ] Whether requestor-response waiting time is included
- [ ] Whether information missing triggers email approval for every supplier
- [ ] Whether resume behavior restarts a node or restores persisted workflow state
- [ ] Whether independent work was actually parallelized
- [ ] Measured result basis: internal benchmark, pilot, or project estimate

---

# Detailed Architecture Checklist

Before an interview, fill in each item only with information you can defend:

## Multi-Agent Project

- [ ] Exact project name
- [ ] User request and business value
- [ ] Agent names
- [ ] Super-agent responsibilities
- [ ] Sub-agent responsibilities
- [ ] Available tools
- [ ] MCP server names
- [ ] Exact LangGraph implementation
- [ ] State fields
- [ ] Workflow examples
- [ ] Error handling
- [ ] RBAC roles and rules
- [ ] Authentication method
- [ ] Logs and metrics
- [ ] Deployment method
- [ ] Quantified result

## Graph RAG Project

- [ ] Exact product name
- [ ] Financial document formats
- [ ] Document ingestion frequency
- [ ] Parser/OCR method
- [ ] Exact Neo4j node types
- [ ] Exact Neo4j relationship types
- [ ] Meaning of level adjustment
- [ ] Hierarchy or adjustment algorithm
- [ ] Entity extraction method
- [ ] Embedding model
- [ ] Chunking method
- [ ] Vector store architecture
- [ ] Retrieval algorithm
- [ ] Cypher or graph traversal logic
- [ ] Reranking method
- [ ] Exact evaluation metrics
- [ ] Known failures and improvements
- [ ] Quantified impact

---

# Strong 60-Second Project Introduction

> “Over the last 1.5 years, I have worked on enterprise AI systems, including Photon AI and Graph RAG for financial documents. Photon AI is a custom LangGraph-based multi-agent platform where a super-agent creates workflows using registered sub-agents, MCP tools, Python services, and APIs. It includes organization-level access control and operational monitoring across TechOps, FinOps, and AIOps.
>
> I also worked on a Graph RAG system for financial documents using S3, a custom DSS client, Neo4j, and FAISS-style vector retrieval. The system combines graph traversal with relevant vector results to answer questions over interlinked financial documents.
>
> Most recently, I worked on an Agentic AI-based Know Your Supplier automation system for a banking network in France. It used LangGraph to coordinate five specialized agents for database validation, business risk assessment, adverse-media investigation, outreach, and final risk assessment. The process was reduced from approximately 255 minutes to 31 minutes per supplier, an almost 88% improvement.”