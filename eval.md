# Project Evaluation Guide

Use these answers in an interview. Keep the explanation focused on the metrics and methods you can explain clearly.

## Project 1: Photon AI / PHTN.ai Multi-Agent Platform

### How did you evaluate it?

I evaluated the platform at three levels:

1. **Workflow correctness:** the super-agent selected the correct agents and produced the expected workflow.
2. **Agent and tool correctness:** each sub-agent returned valid structured output and used only authorized tools.
3. **Production reliability:** the complete workflow succeeded without policy violations, excessive latency, or unnecessary cost.

The main success criterion was whether the system completed the user's request safely and correctly, not merely whether the model produced fluent text.

### Evaluation set

I used representative requests covering:

- Normal and complex workflows
- Existing and missing information
- Parallel and sequential agent execution
- Ambiguous requests
- Timeout and service-failure cases
- Allowed and denied tool access
- Requests from different organizations and roles

Each test case defined the expected agent sequence, required tool calls, intermediate fields, and final outcome.

### Metrics

| Area | Metric |
| :--- | :--- |
| Workflow routing | Agent-selection accuracy, workflow accuracy, correct routing rate |
| Task completion | End-to-end success rate and human-accepted result rate |
| Structured output | Schema-valid output rate |
| Tool execution | Authorized tool-call accuracy, argument correctness, duplicate-call rate |
| RAG, if used | Retrieval recall, retrieval precision, grounding, and source support |
| Security | Unauthorized agent/tool-call rate and tenant-isolation pass rate |
| Reliability | Workflow success, tool or agent error rate, retry success, timeout rate |
| Latency | P50/P95/P99 end-to-end and per-agent or per-tool latency |
| Cost | Tokens and cost per request, organization, and successful workflow |
| Operations | Trace completeness, error detection time, and alert quality |

Human review covered the final answer, tool arguments, policy decisions, and whether the workflow made unnecessary steps or calls.

### Validation

I compared each change against the previous approved version using fixed test data and the same model, tool, and configuration versions. I tested slow tools and unavailable tools, verified retry and maximum-step limits, and tested RBAC for valid access and denial. Shadow or canary deployment monitored the same metrics before full rollout.

### TechOps, FinOps, and AIOps

- **TechOps:** availability, success and error rates, latency, tracing, and infrastructure failures
- **FinOps:** token usage, tool cost, model cost, and cost per workflow
- **AIOps:** unsupported answers, hallucination indicators, policy violations, guardrail triggers, and human agreement

### 60-second interview answer

> “I evaluated the platform by creating golden requests for routing, tool use, final output, RBAC, and failure handling. I measured workflow success, agent-routing accuracy, structured-output validity, authorized tool calls, end-to-end latency, error rate, cost, and policy violations. I compared changes against a fixed baseline and used TechOps, FinOps, and AIOps dashboards to monitor technical health, spend, and AI quality.”

---

## Project 2: Graph RAG for Financial Documents

### How did you evaluate it?

I evaluated retrieval and answer quality separately:

- **Retrieval evaluation:** did the system find the correct document, chunk, entity, relationship, and financial period?
- **Answer evaluation:** did the final response use the retrieved evidence correctly and provide accurate citations?

For answer correctness, I verified financial figures, periods, entities, units, and currency against the source documents.

### Evaluation set

I used a human-reviewed golden set containing:

- The natural-language question
- Query type
- Expected document and section IDs
- Expected page or table location
- Expected financial facts
- Relevant entities and relationships
- Cases where the system should abstain or request clarification

The golden set was grouped by document type and question type so aggregate scores did not hide weaknesses in specific scenarios.

### Metrics

| Stage | Metric |
| :--- | :--- |
| Vector retrieval | Recall@k, Precision@k, MRR, NDCG |
| Graph retrieval | Relevant-node recall, relevant-path precision, relationship accuracy |
| Hybrid retrieval | Comparison of vector-only, graph-only, and combined retrieval |
| Entity and relationship extraction | Precision, recall, F1, entity-resolution accuracy |
| Answer correctness | Agreement with the source, especially for values and fiscal periods |
| Groundedness | Percentage of claims supported by retrieved evidence |
| Citation quality | Correct document, section, table, and page citation |
| Abstention | Correct abstention for missing or conflicting evidence |
| Latency | P50/P95/P99 latency for retrieval, traversal, reranking, and generation |
| Consistency | Graph/vector freshness and duplicate or stale evidence |

Ragas or another automated RAG evaluator was used as a diagnostic, with human review for financial figures and citations.

### Controlled comparisons

I compared vector-only retrieval, graph-only retrieval, hybrid retrieval, and hybrid retrieval with reranking on the same golden set. I also compared chunking strategies, traversal depth, candidate limits, and reranker settings.

### Failure analysis

For every incorrect answer, I traced the earliest failing stage:

1. Document ingestion or OCR
2. Chunking or metadata
3. Entity or relationship extraction
4. Entity resolution
5. Vector retrieval
6. Graph traversal
7. Ranking or reranking
8. Context assembly
9. Financial calculation
10. Answer generation or citation

This prevented unnecessary changes to the model or prompt when the real problem was ingestion, retrieval, or ranking.

### 60-second interview answer

> “I evaluated retrieval and answer quality separately using a human-reviewed set of financial questions, with expected document IDs, sections, figures, periods, and citations. I measured retrieval recall and ranking, graph-path correctness, answer accuracy, groundedness, citation quality, and abstention. I compared vector-only, graph-only, and hybrid retrieval, then traced failures to ingestion, extraction, retrieval, graph traversal, reranking, or generation.”

---

## Project 3: Know Your Supplier (KYS) Agentic Automation

### How did you evaluate it?

I evaluated the workflow at component level and end-to-end level:

1. Supplier database matching
2. Business-risk retrieval and interpretation
3. Negative-news relevance and entity matching
4. Missing-information detection
5. Outreach and approval handling
6. Final risk score and decision consistency
7. End-to-end processing time

The supplied project result was approximately:

- 255 minutes per supplier before automation
- 31 minutes per supplier after automation
- 224 minutes saved
- 87.8% reduction

When discussing the time reduction, I identified active processing time separately from elapsed time and approval or requestor waiting time.

### Evaluation set

I used labeled test cases for:

- Existing and new suppliers
- Matching and non-matching records
- Missing mandatory fields
- Country, industry, and delivery-reputation cases
- Positive, neutral, and adverse news
- Low, medium, and high-risk suppliers
- External-service failures
- Retry, duplicate-request, and approval cases

Sensitive decisions were compared with approved human decisions or historical outcomes.

### Metrics

| Area | Metric |
| :--- | :--- |
| Database matching | Precision, recall, F1, false-match rate |
| Risk retrieval | Retrieval recall, precision, and source support |
| Negative news | Entity-matching accuracy and relevance precision/recall |
| Missing information | Field-detection precision/recall |
| Outreach | Email completeness, approval pass rate, duplicate-email rate |
| Final assessment | Agreement with approved decisions and weighted-score reproducibility |
| Human oversight | Human override rate and escalation completeness |
| Workflow reliability | End-to-end success, node failures, retry success |
| Latency | P50/P95/P99 active, approval, external-service, and end-to-end time |
| Operations | Cost per supplier and external API or model usage |

### Validation and safeguards

- Medium-risk or approval-required cases were routed to authorized human review.
- Missing critical evidence produced escalation instead of a confident score.
- Retries used bounded limits and preserved completed workflow state.
- Retry logic prevented duplicate emails and duplicate database records.
- Source evidence and references remained attached to the assessment.
- Database, adverse-news, risk, outreach, and final-decision stages were tested separately.

### 60-second interview answer

> “I evaluated the workflow at both component and end-to-end levels. I measured database-match accuracy, risk retrieval and source support, adverse-news relevance, missing-information detection, outreach correctness, final-decision consistency, human override rate, workflow reliability, and latency. The baseline and automated results were approximately 255 and 31 minutes per supplier, providing about 224 minutes saved and an 87.8% reduction.”
