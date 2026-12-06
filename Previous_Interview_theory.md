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

## 5. Databricks, ETL, and AI agents

Databricks and ETL interview questions, including agent creation and deployment, are now in the dedicated [Databricks, ETL & AI Agents guide](./Databricks_ETL_Agents.md).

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

## Databricks, ETL, and agent follow-up questions

The extended Databricks, ETL, and agent questions have been consolidated in the dedicated [Databricks, ETL & AI Agents guide](./Databricks_ETL_Agents.md).

---

## 9. Scaling RAG and Graph RAG to millions of records

### Q1. How would you scale a normal RAG system to millions of documents?

**Answer:** First translate document count into chunk count, vector storage, ingestion/update rate, query concurrency, tenant boundaries, and freshness and latency targets. Keep source documents and normalized chunks in durable storage, and decouple parsing, batched embedding, and index writes with queues and backpressure. Use incremental upserts and deletes, hybrid search, metadata/ACL filters, and a distributed or managed search index sized from load tests. At query time, retrieve a bounded candidate set, rerank only the best candidates, and cache only results that remain authorized and fresh. Partition or shard only where workload isolation or measured capacity needs justify it. Monitor ingestion lag, retrieval quality, p95/p99 latency, availability, and cost.

### Q2. How would you reindex millions of RAG chunks without downtime?

**Answer:** Keep the serving index separate from the source of truth and assign each index a version that records its parser, chunking, and embedding-model configuration. Incremental source changes can be upserted, but a chunking or embedding-model change generally requires rebuilding affected vectors; do not mix incompatible embedding spaces. Build the new index in parallel from a consistent snapshot, capture and replay changes that arrive during the backfill, and validate coverage, deletes, ACL filters, retrieval quality, latency, and cost. Then atomically switch the alias or routing configuration, monitor, and retain the prior index for rollback before retiring it.

### Q3. How would you scale Graph RAG to millions of documents and relationships?

**Answer:** Scale the ingestion stages independently: batch document parsing and extraction, queue expensive model calls, resolve entities against canonical IDs, and bulk-upsert graph records idempotently. Track chunks, entities, edges, and update rates because document count alone does not determine graph size. Keep graph facts linked to source spans and ACL metadata, and use stable IDs for deduplication. At query time, route simple lookups to lexical/vector RAG; for relationship questions, use indexed seed entities and bounded traversals, then rank and cap the subgraph and return its source evidence. Precompute or incrementally refresh expensive community summaries. Only partition or shard after benchmarks show a need, since cross-shard entity resolution and traversal add complexity.

### Q4. How would you reindex Graph RAG after changing its ontology or extraction model?

**Answer:** Treat the graph, chunk/vector index, and community summaries as one versioned release. For small source changes, incrementally upsert affected nodes and edges, apply tombstones for removals, and refresh impacted summaries. For a breaking ontology or extractor change, build a replacement graph and its dependent indexes from a consistent snapshot while the current version serves queries; replay source changes to catch up. Compare node/edge coverage, provenance, ACL behavior, representative multi-hop retrieval, and freshness, then switch reads atomically to the new build. Keep the old build available for rollback and never combine edges or summaries from incompatible versions.

---

## 10. Evaluating LLM and RAG systems

### Q1. How do you build an evaluation plan for a general LLM application?

**Answer:** Define the task and failure cost first, then create a versioned test set that represents real users, edge cases, and disallowed requests. Use task-appropriate checks: exact match or accuracy for classification/extraction, schema validity for structured output, and rubric-based human review for summaries or open-ended answers. Also test factuality, instruction following, safety, privacy, robustness, latency, and cost. Compare every prompt, model, or decoding change with the same held-out set and a known-good baseline; do not select a model from a few hand-picked examples.

### Q2. How do you evaluate RAG without hiding retrieval failures behind a good-sounding answer?

**Answer:** Evaluate retrieval and generation separately. For retrieval, check whether the expected source appears in the top-k results using Recall@k, MRR/NDCG, context precision, and metadata/ACL correctness. For generation, check answer correctness and completeness against evidence, groundedness, citation support, appropriate abstention when evidence is missing, and safety. Keep queries, expected source IDs/passages, and expected answer facts in the evaluation set. Inspect retrieved passages directly when scores regress; an LLM judge cannot tell you reliably whether the index returned the right source unless you assess retrieval explicitly.

### Q3. How do you use an LLM-as-a-judge reliably?

**Answer:** Give the judge a narrow, explicit rubric and the evidence it needs, and score one dimension at a time (for example, groundedness separately from style). Use blind pairwise comparisons for model or prompt candidates where possible. Calibrate judge scores against human-labeled examples, measure agreement, review disagreements, and retain human review for high-impact cases. Treat judge output as a measurement signal rather than ground truth, and do not let the same model generate and exclusively certify its own answers.

### Q4. An LLM answer becomes inconsistent. Is temperature the first thing you change?

**Answer:** Temperature is a useful low-cost diagnostic for output variability, not a general accuracy control. Re-run the same prompt, model/version, retrieved context, and parameters with temperature set to zero (if supported), holding other decoding settings fixed; repeat the test to see whether results stabilize. If the answer is still wrong at temperature zero, investigate input/context, prompt, model capability, or data quality rather than repeatedly lowering temperature. Record the original settings and compare the change on the evaluation set before changing production defaults.

### Q5. How do you troubleshoot an LLM or RAG system that starts failing after several days in production?

**Answer:** I would preserve traces and follow the request path, changing one variable at a time:

1. **Scope and contain:** identify affected users, queries, model/prompt/index versions, and severity. Pause a rollout or roll back to the last known-good version if the impact is material.
2. **Reproduce the failure:** use the same sanitized request, context, model version, and parameters. Run a small repeatability check at temperature zero to distinguish sampling variance from a consistent defect.
3. **Check deployment changes:** compare model/provider versions, prompts, system messages, token limits, decoding parameters, dependencies, and feature flags with the last known-good release.
4. **Inspect the RAG retrieval stage:** verify query rewriting, filters and permissions, returned chunk IDs/scores, source freshness, index lag, and deletions. Compare retrieved evidence with the expected sources.
5. **Inspect context assembly:** check truncation, ordering, duplicates, conflicting versions, citation metadata, and whether relevant passages were actually sent to the model.
6. **Inspect generation:** with the exact same context, assess grounding, completeness, formatting, refusal behavior, and whether output tokens or schema validation are failing.
7. **Check operations:** review API errors, rate limits, timeouts, retries, cache age/keying, vector-store health, ingestion backlog, and latency/cost changes. Failures after days may reflect stale data, a scheduled refresh, traffic mix, or dependency/model updates rather than a prompt defect.
8. **Fix the earliest broken stage:** repair ingestion or reindex stale/missing content; adjust retrieval/filtering or reranking if evidence is wrong; revise context/prompt/output validation if evidence is right but the answer is wrong. Change temperature only when variability is the demonstrated cause.
9. **Escalate to a model change only with evidence:** compare candidates on the same task-specific set and exact production context, including quality, safety, latency, cost, and operational constraints. If a provider model regressed, route or roll back to a known-good version where possible.
10. **Release safely:** add the failure as a regression case, run offline and shadow/canary evaluations, verify guardrails and SLOs, monitor after rollout, and preserve a rollback path.

### Q6. When should you change the prompt, retrieval system, or model?

**Answer:**

| Evidence from the trace | Likely layer | First response |
| :--- | :--- | :--- |
| Expected document is absent or stale | Ingestion/index | Fix source sync, chunking, metadata, or reindex; verify deletes and freshness |
| Relevant text exists but ranks too low | Retrieval | Check query normalization, filters, hybrid search, top-k, and reranker |
| Correct evidence is present but omitted/truncated | Context assembly | Fix token budgeting, deduplication, ordering, or evidence selection |
| Context is correct but answer ignores it | Prompt/model behavior | Test a clearer grounding instruction and output schema; compare models on the same context |
| Answers vary but are otherwise supported | Decoding | Test temperature and other sampling settings on repeated, fixed inputs |
| Failure is limited to one deployment/version | Release or dependency | Roll back or pin the known-good version, then run a controlled comparison |

Change one layer at a time where possible. A model swap can mask a retrieval defect, increase cost, and create new regressions, so require evaluation evidence before making it the default.

### Q7. What should be monitored after the fix is deployed?

**Answer:** Monitor quality and system health together: retrieval hit/recall proxies, index freshness and ingestion lag, groundedness/citation support, abstention and user feedback, error and timeout rates, p95/p99 latency, token usage, and cost. Slice results by task, tenant, source type, model/version, and time so averages do not hide a failing cohort. Use privacy-approved traces and a sampled human review process, and feed confirmed failures back into the regression set.
