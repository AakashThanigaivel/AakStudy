# Previous Interview - Theory

## 1. Interpreter vs. compiler in Python

### Simple answer

- **Compiler:** Converts the complete program before running it.
- **Interpreter:** Reads and runs the program one instruction at a time.

### How Python works

Python is called an interpreted language because the Python interpreter runs your code.

But Python also does a small compilation step first:

```text
.py file -> Python bytecode -> Python interpreter executes it
```

Example:

```python
print("Hello")
```

Python converts this code into bytecode and then executes the bytecode.
---

## 2. Training LLMs: different techniques

### Q1. What are the stages of training an LLM?

**Answer:** Training happens in stages, each with a different goal:

1. **Pretraining:** self-supervised next-token prediction on trillions of tokens. It builds general language and world knowledge. It is the most expensive stage.
2. **Continued (domain-adaptive) pretraining:** further pretraining on domain text such as clinical or legal corpora, so the model learns the vocabulary and style.
3. **Supervised fine-tuning (SFT) / instruction tuning:** train on (instruction, response) pairs so the model follows instructions.
4. **Preference alignment:** RLHF, DPO, or RLAIF, so outputs match human preferences for helpfulness and safety.
5. **Evaluation and deployment:** benchmarks, red-teaming, quantization, and serving.

### Q2. What are the main fine-tuning techniques?

| Technique | What it does | When to use |
| :--- | :--- | :--- |
| **Full fine-tuning** | Updates all weights | Large budget, large data, maximum quality |
| **LoRA** | Freezes the base model and trains small low-rank adapter matrices (`W + BA`) | Default choice, cheap, adapters are swappable |
| **QLoRA** | LoRA on a 4-bit quantized base model | Fine-tune 7B–70B models on a single GPU |
| **Adapters / prefix / prompt tuning** | Train small extra modules or soft prompts | Very few trainable parameters |
| **SFT** | Supervised training on instruction/response pairs | Teach format, tone, task behavior |
| **RLHF (PPO)** | Train a reward model from human rankings, then optimize the policy against it | Alignment with human preference, but complex and unstable |
| **DPO** | Optimizes directly on preferred vs rejected pairs, with no reward model or RL loop | Simpler, more stable alternative to RLHF |
| **Distillation** | A small student learns from a large teacher's outputs | Cheaper, faster serving |

### Q3. LoRA vs QLoRA vs full fine-tuning?

**Answer:** Full fine-tuning needs memory for weights, gradients, and optimizer states, so it is the most costly. LoRA trains roughly 0.1–1% of the parameters, so memory and storage drop sharply, with quality close to full fine-tuning for most tasks. QLoRA adds 4-bit quantization (NF4) of the frozen base, which lets large models fit on a single GPU with a small quality cost.

### Q4. When do you choose RAG, prompt engineering, or fine-tuning?

**Answer:**
- **Prompt engineering:** first attempt, no training, cheapest.
- **RAG:** the model needs fresh, private, or large knowledge, and you need citations. Knowledge lives in the index, so it is easy to update.
- **Fine-tuning:** you need to change behavior, format, tone, or a specialised skill. It is poor at adding facts reliably.
- They combine well: fine-tune for behavior and use RAG for knowledge.

### Q5. How do you prepare data for fine-tuning?

**Answer:** Collect domain data, remove duplicates and PII, fix labels, convert it to instruction/response format, and split into train, validation, and test sets. Keep a small high-quality set rather than a large noisy one. Add hard negatives and edge cases, and keep the test set untouched to avoid leakage.

### Q6. How do you evaluate a fine-tuned model and avoid catastrophic forgetting?

**Answer:** Compare against the base model on a task-specific test set, general benchmarks, and human or LLM-as-judge review. To limit forgetting, use LoRA, a low learning rate, few epochs, and mix some general data into the training set. Watch for overfitting through validation loss.

### Q7. What is the difference between pretraining and fine-tuning?

**Answer:** Pretraining learns general knowledge from huge unlabeled data and takes weeks on large GPU clusters. Fine-tuning adapts that model to a task using a small labeled dataset, in hours or days.

### Q8. Distributed training techniques?

**Answer:** Data parallelism (each GPU holds a copy and sees different batches), tensor/model parallelism (split layers across GPUs), pipeline parallelism (split layers into stages), and ZeRO/FSDP (shard optimizer state, gradients, and weights). Mixed precision (bf16) and gradient checkpointing reduce memory further.

---

## 3. Healthcare documents: which LLM to use?

### Q1. Local open-source, cloud, or GPT models for healthcare documents?

**Answer:** The deciding factor is **PHI/PII and compliance** (HIPAA, GDPR), followed by accuracy, cost, and latency. There is no single answer. I would decide with the matrix below.

| Option | Pros | Cons | Use when |
| :--- | :--- | :--- | :--- |
| **Local / self-hosted open source** (Llama, Mistral, Qwen, Meditron, BioMistral) | Data never leaves the environment, full control, can be fine-tuned, predictable cost at scale | Needs GPU infrastructure and MLOps, usually weaker than frontier models, you own safety and updates | Strict data residency, PHI cannot leave the network, high volume |
| **Cloud-hosted managed** (Azure OpenAI, AWS Bedrock, Vertex AI) | Frontier quality, signed BAA, private networking, no data retention or training on your data, scales easily | Per-token cost, vendor dependency, data still leaves your boundary | PHI is allowed under a BAA and quality matters most |
| **Public GPT/consumer API** | Easiest to start | No BAA by default, compliance risk | Only for de-identified or synthetic data |

### Q2. What would you recommend?

**Answer:** A tiered approach:
1. Run a **de-identification** step first (remove names, IDs, dates) using a tool such as Microsoft Presidio or a clinical NER model.
2. Use a **self-hosted open-source model** for tasks on raw PHI, such as extraction, summarization, and coding. A small fine-tuned model is often enough for narrow tasks.
3. Use a **cloud model under a BAA** (Azure OpenAI or Bedrock) for complex reasoning, on de-identified or approved data.
4. Back it with **RAG** over approved documents so answers are grounded and cited.
5. Make the decision from a **benchmark on your own documents** (accuracy, hallucination rate, cost, latency), not from reputation.

### Q3. What controls are needed for healthcare?

**Answer:** Encryption in transit and at rest, role-based access, audit logs, no data retention, PII redaction, private networking (VPC/private endpoints), human-in-the-loop review for clinical decisions, hallucination guardrails with citations, and regular evaluation by clinicians. The model should assist, not make final clinical decisions.

### Q4. How do you handle scanned healthcare documents?

**Answer:** Layout-aware OCR (Docling, PaddleOCR, Azure Document Intelligence) preserves tables such as lab results. Then chunk by section, tag metadata (patient-safe ID, document type, date), and index for hybrid retrieval. See the RAG Architecture tab.

---

## 4. Technical and non-technical issues in a project

> Use the STAR format: **Situation, Task, Action, Result**. Adapt these examples to your own project.

### Q1. Describe a technical issue you faced and how you solved it.

**Answer (example):**
- **Situation:** In a Graph RAG project, the answers were missing facts that existed in the documents, and multi-hop questions failed.
- **Task:** Improve retrieval quality and reliability.
- **Action:** I traced it to three causes. Fixed-size chunking split tables and sections, pure vector search missed exact keywords such as codes, and the graph had duplicate entities. I switched to structure-aware chunking, added hybrid search (dense + BM25 with RRF) with a cross-encoder reranker, and added entity resolution before writing to Neo4j.
- **Result:** Retrieval quality improved on our evaluation set, fewer hallucinations, and the answers could cite pages.

Other common technical issues to be ready for:

| Issue | Typical fix |
| :--- | :--- |
| Hallucinations | Better retrieval, grounding prompt, citations, "say I don't know" rule |
| High latency | Caching, smaller or quantized model, async calls, lower top-k, streaming |
| High cost | Smaller model routing, prompt trimming, caching, batching |
| Poor OCR on tables | Layout-aware parser, table to Markdown |
| Context too long | Better chunking, reranking, compression/summarization |
| Evaluation gaps | Golden dataset, RAGAS-style metrics, LLM-as-judge plus human review |
| Rate limits, timeouts | Retries with backoff, queues, fallbacks |

### Q2. Describe a non-technical issue and how you handled it.

**Answer (example):**
- **Situation:** Requirements were vague and stakeholders expected the AI to be 100% accurate.
- **Task:** Align expectations and deliver on time.
- **Action:** I ran a short discovery with the business users, defined measurable success metrics (accuracy on a golden set, response time), showed early demos, and was open about limitations and the human-review step. I shared weekly progress and risks.
- **Result:** Scope became clear, trust increased, and the pilot was accepted.

Other common non-technical issues:

| Issue | How to handle it |
| :--- | :--- |
| Changing or unclear requirements | Write them down, confirm with stakeholders, prioritise, deliver in small iterations |
| Unrealistic expectations | Demo early, share metrics, explain limits |
| Tight deadlines | Cut scope with the stakeholder, deliver an MVP first, flag risks early |
| Team conflict or misalignment | Talk directly, focus on the problem rather than the person, agree on owners |
| Data access delays, security approvals | Start early, escalate with a clear impact statement, use sample data meanwhile |
| Knowledge gaps | Pair work, documentation, knowledge-sharing sessions |

### Q3. What did you learn?

**Answer:** Define success metrics early, build evaluation first, communicate risks early, and keep the architecture simple until the data proves it needs more.

---

## 5. Databricks: agent creation and ETL pipelines

### Q1. What is Databricks?

**Answer:** A unified data and AI platform built on Apache Spark and the lakehouse architecture. It combines data engineering (ETL), analytics (SQL), ML, and GenAI on one platform, with **Delta Lake** for storage and **Unity Catalog** for governance.

### Q2. How do you build an ETL pipeline in Databricks?

**Answer:** Use the **medallion architecture**:

```text
Sources (files, databases, APIs, streams)
  -> Bronze: raw data ingested as-is (Auto Loader)
  -> Silver: cleaned, deduplicated, validated, typed
  -> Gold: business-level aggregates and feature tables
  -> BI, ML, and RAG/agents
```

Key tools:
- **Auto Loader:** incrementally ingests new files from cloud storage (`cloudFiles`), with schema inference and evolution.
- **Delta Lake:** ACID transactions, schema enforcement, time travel, upserts with `MERGE`.
- **Delta Live Tables / Lakeflow Declarative Pipelines:** declare the transformations, and the platform handles dependencies, orchestration, retries, and data quality expectations.
- **Workflows (Jobs):** schedule and orchestrate notebooks, pipelines, and tasks with retries and alerts.
- **Unity Catalog:** access control, lineage, and auditing.

Example with Delta Live Tables:

```python
import dlt
from pyspark.sql.functions import col

@dlt.table(comment="Raw events")
def bronze_events():
    return (spark.readStream.format("cloudFiles")
            .option("cloudFiles.format", "json")
            .load("/Volumes/main/raw/events/"))

@dlt.table(comment="Cleaned events")
@dlt.expect_or_drop("valid_id", "event_id IS NOT NULL")
def silver_events():
    return (dlt.read_stream("bronze_events")
            .dropDuplicates(["event_id"])
            .withColumn("event_ts", col("event_ts").cast("timestamp")))

@dlt.table(comment="Daily event counts")
def gold_daily_counts():
    return (dlt.read("silver_events")
            .groupBy(col("event_ts").cast("date").alias("day"))
            .count())
```

### Q3. Batch vs streaming in Databricks?

**Answer:** Batch processes bounded data on a schedule. Structured Streaming processes data incrementally as it arrives. With `trigger(availableNow=True)` the same code can run incrementally in a batch-like, cost-efficient way.

### Q4. How do you make ETL reliable and fast?

**Answer:** Idempotent writes (`MERGE`), data quality expectations, schema enforcement, checkpoints, retries and alerts, partitioning or liquid clustering, `OPTIMIZE` and `VACUUM` for small-file management, right-sized or autoscaling clusters (or serverless), and monitoring through job metrics and lineage.

### Q5. How do you create an agent in Databricks?

**Answer:** Databricks provides **Mosaic AI Agent Framework** for building, evaluating, and deploying agents.

Steps:
1. **Prepare data:** run the ETL pipeline, chunk and embed documents, and store them in Delta tables governed by Unity Catalog.
2. **Create a retrieval index:** use **Mosaic AI Vector Search** (Delta Sync index) as the retriever.
3. **Choose a model:** Foundation Model APIs (for example Llama or other hosted models), external models, or your own fine-tuned model via Model Serving.
4. **Define tools:** register **Unity Catalog functions** (SQL or Python) and the vector search retriever as tools the agent can call.
5. **Build the agent:** use LangChain/LangGraph or plain Python, wrapped in the MLflow `ResponsesAgent`/`ChatAgent` interface, and log it with **MLflow** (tracing enabled).
6. **Evaluate:** use **Mosaic AI Agent Evaluation** with a golden dataset and LLM judges (groundedness, relevance, safety), plus the **Review App** for human feedback.
7. **Deploy:** register the model in Unity Catalog and deploy it with `agents.deploy()` to a **Model Serving** endpoint (REST API, autoscaling, inference tables for logging).
8. **Monitor and iterate:** MLflow traces, inference tables, and feedback to improve prompts, retrieval, and tools.

Example (simplified):

```python
import mlflow
from databricks import agents

mlflow.langchain.autolog()  # enable tracing

# 'agent' is a LangChain/LangGraph agent with a vector search retriever
# and Unity Catalog functions as tools
logged = mlflow.pyfunc.log_model(
    name="agent",
    python_model="agent.py",
    registered_model_name="main.ai.support_agent",
)

agents.deploy("main.ai.support_agent", logged.registered_model_version)
```

### Q6. How do the ETL pipeline and the agent connect?

**Answer:** The ETL pipeline is the data foundation of the agent. Bronze to silver to gold produces clean, governed documents. A parsing and chunking step writes them to a Delta table, Vector Search indexes the table and keeps it in sync, and the agent retrieves from it. If the ETL job is late or wrong, the agent answers from stale or wrong data, so pipeline quality directly drives answer quality.

### Q7. Which governance and security features matter?

**Answer:** Unity Catalog for permissions, lineage, and audit. Row and column-level security, secrets scopes for keys, private networking, and inference tables for audit of agent requests and responses.

---

## 6. Extended answers: LLM training techniques

### Q1. Explain the RLHF pipeline step by step.

**Answer:**
1. **SFT model:** start from an instruction-tuned model.
2. **Reward model:** for each prompt, sample several answers, have humans rank them, and train a model to predict the preference score.
3. **Policy optimization:** use PPO to improve the LLM against the reward model, with a **KL penalty** against the SFT model so it does not drift or exploit the reward.

Drawbacks: it needs four models in memory (policy, reference, reward, value), is unstable, and is open to reward hacking. This is why **DPO** is popular: it uses the loss `-log σ(β[log πθ(y_w|x)/πref(y_w|x) − log πθ(y_l|x)/πref(y_l|x)])` directly on chosen (y_w) and rejected (y_l) pairs, with no reward model and no RL loop. Newer variants include **GRPO** (group-relative rewards, no value model, used for reasoning models with verifiable rewards), **ORPO**, and **KTO**.

### Q2. How does LoRA work, and which hyperparameters matter?

**Answer:** For a frozen weight `W (d×k)`, LoRA learns `ΔW = B·A` where `B (d×r)` and `A (r×k)` with a small rank `r` (for example 8–64). The output is `Wx + (α/r)·BAx`. `B` starts at zero so training begins from the base model. Key settings:
- **r:** rank, which sets capacity.
- **alpha:** scaling, often 2×r.
- **target modules:** usually attention projections (`q,k,v,o`), and better results come from also adding the MLP layers.
- **dropout and learning rate:** about 1e-4 to 2e-4 is typical.

Adapters can be merged into the base weights for zero extra inference latency, or kept separate to serve many tasks from one base model.

### Q3. How does QLoRA save memory?

**Answer:** It combines three ideas: **4-bit NF4 quantization** of the frozen base weights, **double quantization** of the quantization constants, and **paged optimizers** to absorb memory spikes. Gradients flow through the dequantized weights into the LoRA adapters only, which stay in 16-bit.

### Q4. Practical fine-tuning workflow with code

```python
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from trl import SFTTrainer, SFTConfig
import torch

bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                         bnb_4bit_compute_dtype=torch.bfloat16,
                         bnb_4bit_use_double_quant=True)
model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3.1-8B", quantization_config=bnb)
model = prepare_model_for_kbit_training(model)

lora = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, task_type="CAUSAL_LM",
                  target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                                  "gate_proj", "up_proj", "down_proj"])
model = get_peft_model(model, lora)

trainer = SFTTrainer(model=model, train_dataset=train_ds, eval_dataset=val_ds,
                     args=SFTConfig(output_dir="out", num_train_epochs=2,
                                    learning_rate=2e-4, per_device_train_batch_size=4,
                                    gradient_accumulation_steps=4, bf16=True))
trainer.train()
```

### Q5. Why might a fine-tune go wrong, and how do you debug it?

**Answer:**

| Symptom | Likely cause | Fix |
| :--- | :--- | :--- |
| Validation loss rises while train loss falls | Overfitting | Fewer epochs, more data, lower learning rate, larger dropout |
| Model forgets general skills | Catastrophic forgetting | LoRA, lower learning rate, mix in general data |
| Output ignores the format | Template mismatch | Use the model's exact chat template and the same one at inference |
| Repetition or gibberish | Learning rate too high or bad data | Lower LR, clean data |
| No improvement | Data quality or wrong tool | Check labels, try RAG or prompting instead |

### Q6. How do you measure whether training worked?

**Answer:** Use a held-out task set with task metrics (exact match, F1, ROUGE for summaries), LLM-as-judge with a rubric, human review for a sample, general benchmarks (MMLU and similar) to detect regressions, safety and hallucination tests, and A/B comparison against the base model plus prompt or RAG baselines.

### Q7. Other techniques worth naming

**Answer:** **Quantization** (INT8/INT4 for serving), **distillation**, **model merging** (SLERP, TIES), **synthetic data generation** with a stronger model (check licensing), **curriculum learning**, **continued pretraining** for domain vocabulary, and **long-context extension** (RoPE scaling).

---

## 7. Extended answers: healthcare LLM selection

### Q1. Give a structured decision framework.

**Answer:** Ask five questions in order:
1. **Does the data contain PHI?** If yes and it cannot leave the boundary, use self-hosted. If a BAA-covered cloud is allowed, managed cloud works.
2. **What is the task?** Extraction, classification, and coding are fine on small models. Complex multi-step reasoning and long-document summaries favour frontier models.
3. **What is the volume and latency?** High volume with steady load favours self-hosting. Spiky or low volume favours pay-per-token.
4. **What is the team capacity?** Self-hosting needs GPUs, MLOps, patching, and monitoring.
5. **What is the risk level?** Clinical decision support needs human review, an audit trail, and possibly regulatory review (FDA software-as-medical-device rules in some cases).

### Q2. Compare candidate models.

| Model type | Examples | Notes |
| :--- | :--- | :--- |
| General open-source | Llama 3.x, Mistral, Qwen | Strong baselines, can be fine-tuned, license varies |
| Medical open-source | Meditron, BioMistral, ClinicalCamel | Domain-tuned, but evaluate carefully because many lag newer general models |
| Encoder models | BioBERT, ClinicalBERT, PubMedBERT | Excellent for NER, classification, and embeddings, cheap |
| Managed cloud | Azure OpenAI (GPT), AWS Bedrock (Claude, Llama), Vertex AI (Gemini, MedLM) | Frontier quality, BAA available, private endpoints |

### Q3. Cost comparison approach

**Answer:** Self-hosted cost is mostly fixed (GPU hours, plus engineers) and drops per request at high utilization. Cloud cost is per token: `requests × (input + output tokens) × price`. Compute the break-even point with your expected volume, and include engineering time and idle GPU cost. Routing most simple calls to a small model and only hard cases to a large one cuts cost on either option.

### Q4. De-identification and privacy in practice

**Answer:** Apply HIPAA Safe Harbor identifiers (18 types: names, dates, addresses, MRN, phone, and so on) with NER plus regex. Replace with placeholders, keep the mapping table in a secure store, and re-identify only at the output stage if allowed. Also apply minimum-necessary access, encryption, audit logs, retention limits, and an agreement that the vendor does not train on your data.

### Q5. Reducing hallucination in clinical settings

**Answer:** Ground answers in retrieved source documents (RAG) and force citations with page numbers. Use "answer only from context, otherwise say not found". Use structured output with schema validation. Add a verification pass (a second check that every claim is supported by a cited passage). Route low-confidence answers to a clinician. Measure faithfulness continuously on a clinician-reviewed golden set.

### Q6. How would you answer the interview question directly?

**Answer (short script):** "It depends mainly on data sensitivity. For raw PHI I would default to a self-hosted open-source model inside our network, fine-tuned for the narrow tasks, because the data never leaves. For harder reasoning I would use a cloud model under a BAA on de-identified or approved data. I would not pick by reputation: I would build a golden set from our own documents, benchmark two or three candidates on accuracy, hallucination, latency, and cost, then choose. Everything is grounded with RAG, cited, and reviewed by a human for clinical use."

---

## 8. Extended answers: technical and non-technical project issues

### Q1. More technical STAR examples

**Example A: Latency**
- **Situation:** The RAG assistant took 12 seconds per answer.
- **Task:** Bring it under 4 seconds.
- **Action:** Profiled each stage. Reranking and the LLM call dominated. I reduced the reranker input from 30 to 10 candidates, cached embeddings and frequent queries, streamed the response, ran graph and vector retrieval in parallel, and moved extraction to an offline step.
- **Result:** Median latency fell to a few seconds and perceived latency improved further through streaming.

**Example B: Data quality**
- **Situation:** Extracted entities were inconsistent ("IBM" and "International Business Machines" as separate nodes).
- **Task:** Make graph answers trustworthy.
- **Action:** Added entity resolution (normalization, alias tables, embedding-similarity merge with a review threshold) before writing to Neo4j.
- **Result:** Fewer duplicate nodes and better multi-hop answers.

**Example C: Production failures**
- **Situation:** Intermittent LLM API timeouts and rate limits.
- **Action:** Added retries with exponential backoff and jitter, request queues, timeouts, a fallback model, and alerting on error rate.
- **Result:** Failures became rare and invisible to users.

### Q2. More non-technical STAR examples

**Example A: Scope creep**
- **Situation:** New feature requests arrived every week.
- **Action:** Kept a prioritized backlog, estimated each request, showed the trade-off in timeline, and agreed a change-control step with the product owner.
- **Result:** The release shipped on schedule with the agreed scope.

**Example B: Stakeholder disagreement**
- **Situation:** Business wanted the best-quality model, and security wanted no external APIs.
- **Action:** Presented a comparison with data, proposed a hybrid design (self-hosted for sensitive data, cloud for de-identified data), and got sign-off from both.
- **Result:** Both constraints were met.

**Example C: Dependency on another team**
- **Situation:** Data access was delayed for weeks.
- **Action:** Escalated with a clear impact statement and dates, and in the meantime built against sample and synthetic data so work continued.
- **Result:** Access was unblocked and little time was lost.

### Q3. How do you structure the answer in the interview?

**Answer:** Keep it to about two minutes. Say the situation in one or two sentences, spend most of the time on your **own actions** and why you chose them, and finish with a **measurable result** and what you learned. Use "I" for your own contribution and "we" for the team. Mention at least one trade-off.

### Q4. Common follow-ups

| Question | Strong answer |
| :--- | :--- |
| What would you do differently? | Build evaluation earlier, involve users sooner, and set up monitoring before launch |
| How did you handle disagreement? | Use data and a small experiment to decide, then commit |
| How do you prioritize? | Impact against effort and risk, agreed with stakeholders |
| How did you handle a missed deadline? | Flag it early, show options (cut scope or add time), and communicate clearly |

---

## 9. Extended answers: Databricks agents and ETL

### Q1. Explain the medallion architecture in more detail.

**Answer:**

| Layer | Content | Typical operations |
| :--- | :--- | :--- |
| **Bronze** | Raw, append-only copy of the source, with ingestion metadata (`_ingest_ts`, `_source_file`) | Auto Loader, minimal parsing, keep history for replay |
| **Silver** | Cleaned, conformed, deduplicated, joined data | Type casting, null handling, `MERGE` upserts, data quality rules, SCD handling |
| **Gold** | Business-ready, aggregated, or feature tables | Aggregations, star schemas, serving to BI, ML, and vector indexing |

The reason for layers is replayability (rebuild silver and gold from bronze), clear ownership, and incremental quality improvement.

### Q2. Show an incremental upsert with Delta `MERGE` (CDC).

```python
from delta.tables import DeltaTable

updates = spark.read.table("main.silver.customers_changes")
target = DeltaTable.forName(spark, "main.silver.customers")

(target.alias("t")
   .merge(updates.alias("s"), "t.customer_id = s.customer_id")
   .whenMatchedUpdateAll(condition="s.updated_at > t.updated_at")
   .whenNotMatchedInsertAll()
   .execute())
```

For change feeds, DLT also provides `dlt.apply_changes()` (or `create_auto_cdc_flow` in newer releases) to handle inserts, updates, deletes, and out-of-order data.

### Q3. Auto Loader details

**Answer:** Auto Loader uses file-notification or directory-listing modes to discover new files, stores progress in a checkpoint (exactly-once), infers schema, and handles schema evolution with a `_rescued_data` column for unexpected fields.

```python
df = (spark.readStream.format("cloudFiles")
      .option("cloudFiles.format", "csv")
      .option("cloudFiles.schemaLocation", "/Volumes/main/meta/schema/orders")
      .load("/Volumes/main/raw/orders/"))

(df.writeStream
   .option("checkpointLocation", "/Volumes/main/meta/chk/orders")
   .trigger(availableNow=True)
   .toTable("main.bronze.orders"))
```

### Q4. Orchestration and operations

**Answer:** Use **Workflows (Jobs)** with task dependencies, retries, timeouts, schedules or file-arrival triggers, parameters, and failure alerts. Deploy as code with **Databricks Asset Bundles** and CI/CD (dev, staging, prod workspaces). Use job clusters or serverless for cost control, and monitor with system tables, event logs, and lineage.

### Q5. Data quality

**Answer:** DLT expectations (`expect`, `expect_or_drop`, `expect_or_fail`) with metrics in the event log, Delta constraints (`NOT NULL`, `CHECK`), quarantine tables for bad records, and freshness monitoring. Choose between dropping, quarantining, and failing based on how critical the rule is.

### Q6. Preparing documents for an agent (ETL to RAG)

**Answer:**
1. Ingest PDFs into a Unity Catalog **Volume** (bronze).
2. Parse with a layout-aware parser (for example `ai_parse_document` or an open-source parser) into text plus metadata (silver).
3. Chunk (structure-aware with overlap) and write to a Delta table with a primary key, `chunk_id`, and **Change Data Feed enabled**.
4. Create a **Vector Search** Delta Sync index on the chunk table (managed embeddings, or self-managed embeddings from a Model Serving endpoint).
5. The index updates automatically as the table changes.

```python
from databricks.vector_search.client import VectorSearchClient

vsc = VectorSearchClient()
vsc.create_delta_sync_index(
    endpoint_name="rag_endpoint",
    index_name="main.ai.docs_index",
    source_table_name="main.gold.doc_chunks",
    pipeline_type="TRIGGERED",
    primary_key="chunk_id",
    embedding_source_column="text",
    embedding_model_endpoint_name="databricks-gte-large-en",
)
```

### Q7. Agent patterns and components

**Answer:**
- **Single-agent with tools:** an LLM that decides when to call retrieval, SQL, or UC functions. Good default.
- **Multi-agent / supervisor:** a supervisor routes to specialist agents (for example **Genie** for text-to-SQL on tables, and a RAG agent for documents).
- **Tools:** Unity Catalog functions, Vector Search retriever, MCP servers, and external APIs.
- **State and memory:** LangGraph checkpoints, or Lakebase/Delta tables for conversation history.
- **Tracing:** MLflow Tracing records every LLM call, tool call, and retrieval step for debugging.

Simplified tool definition as a UC function:

```sql
CREATE OR REPLACE FUNCTION main.ai.get_order_status(order_id STRING)
RETURNS STRING
COMMENT 'Returns the status of an order by id'
RETURN SELECT status FROM main.gold.orders WHERE id = order_id;
```

### Q8. Evaluating and monitoring an agent

**Answer:** Build an **evaluation dataset** of questions with expected facts. Run **MLflow evaluation** with built-in judges (groundedness, relevance, correctness, safety, retrieval precision) and custom guideline judges. Collect stakeholder feedback through the **Review App**. After deployment, enable **inference tables** and production monitoring to track quality, latency, token cost, and errors, then feed failures back into the evaluation set.

### Q9. Security and governance for agents

**Answer:** Unity Catalog permissions on tables, functions, models, and indexes. Run tools **on behalf of the end user** (OBO authentication) so row and column security is respected, or use service principals with least privilege. Store secrets in secret scopes, use AI Gateway for rate limits, guardrails, PII filters, and usage tracking, and keep audit logs.

### Q10. Likely interview questions with crisp answers

| Question | Crisp answer |
| :--- | :--- |
| Delta Lake vs Parquet? | Delta adds an ACID transaction log, schema enforcement, time travel, and `MERGE` on top of Parquet files |
| DLT vs plain Spark jobs? | DLT is declarative: it handles dependencies, retries, quality expectations, and lineage, so you write less orchestration code |
| How do you avoid reprocessing data? | Checkpoints with Auto Loader or streaming, plus idempotent `MERGE` writes |
| How do you handle schema changes? | Auto Loader schema evolution with `_rescued_data`, Delta `mergeSchema`, and contracts or alerts for breaking changes |
| How do you control cost? | Job clusters or serverless, autoscaling, auto-termination, `availableNow` triggers, `OPTIMIZE`, and right-sizing |
| How do you pick a foundation model on Databricks? | Benchmark candidates from Foundation Model APIs on your evaluation set for quality, latency, and cost |
| How do you reduce agent hallucination? | Better retrieval, grounding instructions, citations, evaluation judges, and human review |
