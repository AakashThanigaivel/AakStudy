# LangChain and LangGraph — Basic to Advanced Interview Guide

> Scope: LangChain components, LCEL, RAG, tools, agents, LangGraph state machines, persistence, HITL, MCP, streaming, deployment, security, testing, and architecture trade-offs.

---

## 1. LangChain Foundations

### Q1. What is LangChain?

**Answer:** LangChain is a Python/JavaScript framework for composing model calls, prompts, tools, retrieval, memory, parsers, agents, and observability. It accelerates common LLM patterns but should not force complex workflows into agent abstractions when deterministic code is better.

### Q2. What is LangChain Core?

**Answer:** LangChain Core defines cross-framework primitives such as `Runnable`, chat messages, prompts, tool definitions, callbacks, serializers, output parsers, and events.

### Q3. What is a `Runnable`?

**Answer:** A `Runnable` is a composable unit supporting synchronous, async, batch, and streaming execution. Every prompt, model, parser, retriever, and custom chain can implement the interface.

### Q4. What is LCEL?

**Answer:** LangChain Expression Language (LCEL) composes Runnable components declaratively with pipes, branching, batching, fallback, retries, and streaming:

```python
chain = prompt | model | parser
response = await chain.ainvoke({"question": "..."})
```

### Q5. What are the benefits of LCEL?

**Answer:** It creates readable composition, standard async/batch/stream behavior, parallel execution helpers, configuration, fallbacks, and observability integration.

### Q6. What is a chat model interface?

**Answer:** Chat models accept `BaseMessage` objects or message dictionaries and return AI messages. They support system, human, AI, tool, and in some integrations developer messages.

### Q7. What is the difference between an LLM and chat model?

**Answer:** A text-LLM interface accepts and produces raw strings. A chat model accepts message roles and tool events and generally exposes richer conversation semantics.

### Q8. What is `invoke`?

**Answer:** `invoke(input)` executes one operation and waits for the complete result.

### Q9. What is `ainvoke`?

**Answer:** `ainvoke(input)` is the async form and should be used for async provider/database calls.

### Q10. What is `batch`?

**Answer:** `batch(inputs)` executes multiple inputs efficiently. It should have bounded concurrency and can return partial or individual exceptions according to configuration.

### Q11. What is `stream`?

**Answer:** `stream(input)` yields partial output. Streaming finalizes into a full response in most chains but requires preserving per-stage behavior and cancel handling.

### Q12. What is `astream_events`?

**Answer:** `astream_events(version="v2")` exposes runtime events such as chain start/end, model stream chunks, tools, retriever calls, and custom events. It supports tracing and UI updates.

### Q13. What is a prompt template?

**Answer:** A prompt template turns structured variables into model input. ChatPromptTemplate separates system/human/AI roles and supports few-shot examples and partial variables.

```python
prompt = ChatPromptTemplate.from_messages([
    ("system", "Answer only from supplied context."),
    ("human", "{question}\n\nContext:\n{context}")
])
```

### Q14. What is prompt injection?

**Answer:** Untrusted text instructs a model to ignore system rules or misuse tools. LangChain does not eliminate it. Apply privilege boundaries, context separation, schemas, tool allowlists, retrieval ACL, and output validation.

### Q15. What is an output parser?

**Answer:** An output parser converts model text into structured Python values. `JsonOutputParser`, Pydantic parsers, comma parsers, and custom parsers may be used.

### Q16. Why should Pydantic validate model output?

**Answer:** Pydantic validates types, enums, ranges, required fields, and nested structures. It is a runtime enforcement boundary, not a guarantee that semantically correct facts are produced.

### Q17. What is structured output?

**Answer:** Structured output makes a provider emit constrained JSON/tool calls. LangChain helpers and provider-native APIs reduce parsing failures but provider support and strictness vary.

### Q18. What is `with_structured_output`?

**Answer:** It asks a chat model to conform to a Pydantic/JSON schema. It may use native structured generation or a tool call; unsupported schemas/providers may change behavior.

### Q19. What is a callback?

**Answer:** A callback receives events for model/prompt/tool/chain lifecycle. It is useful for tracing, metrics, logging, streaming UI updates, and cost accounting.

### Q20. What is LangSmith?

**Answer:** LangSmith traces, evaluates, annotates, and monitors LangChain/LangGraph runs. Production use requires sampling, redaction, retention, tenant isolation, and consent.

### Q21. What is a retriever?

**Answer:** A retriever accepts a query and returns relevant documents. It abstracts vector, keyword, graph, SQL, or hybrid retrieval.

### Q22. What is `Document`?

**Answer:** A LangChain `Document` contains `page_content`, metadata, and optionally an ID. Metadata should include source, ACL, tenant, document version, timestamp, and chunk type.

### Q23. What is a vector store?

**Answer:** A vector store persists embeddings and metadata and supports approximate or exact nearest-neighbor search. It requires model-version compatibility and ACL filtering.

### Q24. What is an embedding model?

**Answer:** An embedding model maps text or multimodal content into vectors. The same model family and version should generally embed index and query text.

### Q25. What is RAG?

**Answer:** Retrieval-Augmented Generation retrieves external context and adds it to model generation. Separate retrieval and generation quality, and preserve source citations.

---

## 2. LCEL and Composition

### Q26. How does LCEL parallel execution work?

**Answer:** `RunnableParallel` executes named branches concurrently:

```python
parallel = RunnableParallel(
    answer=answer_chain,
    documents=retriever
)
```

Use bounded concurrency and timeouts.

### Q27. What is `RunnablePassthrough`?

**Answer:** It forwards input unchanged or assigns transformed keys. It is useful to preserve the original query while creating derived values.

### Q28. What is `RunnableLambda`?

**Answer:** It wraps Python callables into Runnables. It should be small, typed, and async-aware. Heavy CPU work should not block async chains.

### Q29. What is `RunnableConfig`?

**Answer:** Runtime configuration includes tags, metadata, callbacks, concurrency, and configurable fields. It should not carry secrets or tenant authorization unless securely stored.

### Q30. What is `.with_config()`?

**Answer:** It attaches permanent tags, metadata, callbacks, and config context to a Runnable.

### Q31. What is `.with_retry()`?

**Answer:** It retries transient failures according to a retry policy. Retries require backoff, jitter, attempt limits, and idempotency for irreversible tools.

### Q32. What is `.with_fallbacks()`?

**Answer:** It invokes a fallback Runnable after configured exceptions. Useful fallbacks include cached answers, smaller models, rules, or a retriever-free response with explicit degraded status.

### Q33. What is `.bind()`?

**Answer:** It binds default model parameters or tools, for example temperature or response format, to a Runnable.

### Q34. What is `.configurable_fields()`?

**Answer:** It exposes runtime-selectable fields for model, temperature, prompt, or behavior. It enables routing and experimentation without source recompilation.

### Q35. How does LCEL support streaming?

**Answer:** Runnables return chunk streams, and compatible stages compose via pipe. APIs still need SSE/WebSocket handling, cancellation, and first-token metrics.

### Q36. What is a runnable sequence?

**Answer:** A sequence passes each stage result to the next. Branches can split state into separate named outputs.

### Q37. How do you stop LCEL overengineering?

**Answer:** Use ordinary Python for deterministic logic and LCEL when composability, retries, streaming, and provider interfaces provide value. Ten opaque pipes may be harder to test than explicit functions.

---

## 3. Prompt Engineering and Messages

### Q38. What belongs in a system message?

**Answer:** Stable role, domain, policy, output contract, and behavior. It should not contain secrets or untrusted user/retrieved content.

### Q39. What belongs in a human message?

**Answer:** The user's task and relevant request-specific context. Preserve and validate it, but treat it as untrusted.

### Q40. What is `HumanMessage`, `AIMessage`, and `SystemMessage`?

**Answer:** These are LangChain chat message classes representing user, assistant, and instruction roles. Tool and function messages represent tool interactions in supported providers.

### Q41. What is message pruning?

**Answer:** Pruning removes or summarizes old messages to fit context, cost, and privacy budgets. Preserve facts needed for identity, state, and constraints.

### Q42. What is message trimming?

**Answer:** Trimming cuts message history to token limits. It may split tool call/response pairs or remove safety context. Use structured state and summaries rather than raw blind slicing.

### Q43. What is conversation summarization?

**Answer:** A model summarizes prior turns. Summaries are lossy and should be timestamped, fact-checked, and regenerated or replaced when long-lived state changes.

### Q44. What is few-shot prompt composition?

**Answer:** Few-shot prompts include representative input/output examples. Retrieve/deduplicate examples and keep them within context budgets.

### Q45. What is partial formatting?

**Answer:** Partial formatting binds variables such as policy or model name while leaving runtime variables for later. It is useful for shared prompt templates.

### Q46. How do you prevent prompt leakage?

**Answer:** Do not put secrets in prompts, log protected text, expose system prompts to clients, or rely on user instructions to keep data private.

---

## 4. Tools and Agents

### Q47. What is a tool in LangChain?

**Answer:** A tool is a callable with name, description, argument schema, and implementation. Models decide whether to call tools, but application code validates and executes them.

### Q48. How do you define a tool?

**Answer:** Use `@tool` with a clear docstring and typed arguments or `StructuredTool` for explicit handling:

```python
@tool
def lookup_order(order_id: str) -> str:
    """Look up an authorized order by ID."""
    return ...
```

### Q49. What is tool binding?

**Answer:** Tool binding exposes schemas to a chat model using provider tool-calling capabilities.

### Q50. What is the difference between `bind_tools` and `tool_choice`?

**Answer:** `bind_tools` defines available tools. `tool_choice` may force or restrict tool selection for providers that support it.

### Q51. What is a tool call message?

**Answer:** The AI message requests one or more tool calls. The application executes them and sends `ToolMessage` results back to the model.

### Q52. What is tool result validation?

**Answer:** Validate size, schema, authorization, freshness, and types before inserting tool output into model context. External content remains untrusted.

### Q53. What is an agent?

**Answer:** An agent dynamically chooses actions/tools over a loop. It has planning, observation, tool, state, stopping, and safety risks.

### Q54. What is a ReAct agent?

**Answer:** ReAct alternates reasoning and tool actions. It can improve task completion but exposes unreliable internal reasoning and may loop or overuse tools.

### Q55. What is `create_react_agent`?

**Answer:** It creates a LangGraph/LangChain ReAct-style agent by binding tools to a model and routing tool calls. Do not assume the model is actually reasoning safely.

### Q56. What is `create_tool_calling_agent`?

**Answer:** It creates an agent using provider-native structured tool calls. It is usually preferable to prompt-based ReAct where supported.

### Q57. What is an agent executor?

**Answer:** `AgentExecutor` runs agent/tool iterations and enforces limits. It is a legacy/imperative abstraction compared with explicit LangGraph state machines for complex behavior.

### Q58. Why prefer LangGraph over a loop?

**Answer:** LangGraph adds typed state, conditional edges, checkpoints, interrupts, retries, observability, parallel branches, and resumability. It makes control flow explicit.

### Q59. How do you limit agent iterations?

**Answer:** Set maximum steps, time/token/cost budgets, repeat-call detection, tool budget, timeout, and a final escalation state.

### Q60. How do you prevent repeated tool calls?

**Answer:** Cache successful lookups, detect identical arguments/result history, remove one-time tools, or require explicit user approval after repeated attempts.

### Q61. How do you prevent irreversible tool misuse?

**Answer:** Least privilege, read-only defaults, typed schemas, allowlists, confirmation, idempotency, dry run, budgets, human approval, and post-action audit.

### Q62. What is human-in-the-loop?

**Answer:** A workflow pauses for approval, edit, or review before an action. The state and interrupt result should be durable and authorization revalidated before execution.

### Q63. What is MCP?

**Answer:** Model Context Protocol standardizes tool and resource exposure across model applications. In LangChain, MCP-style clients/tools can isolate external capabilities behind a compatible adapter.

---

## 5. RAG with LangChain

### Q64. What are LangChain retrievers?

**Answer:** Retriever implementations expose `invoke(query)` and async variants. You can compose them with compression, routing, ensemble, parent/child, and reranking nodes.

### Q65. What is a document loader?

**Answer:** A loader ingests PDF, HTML, text, database, API, or cloud data into `Document` objects.

### Q66. What is a text splitter?

**Answer:** A splitter divides documents into chunks based on characters, tokens, recursively split separators, or structure. Chunk design affects recall and prompt context.

### Q67. What is chunk overlap?

**Answer:** Adjacent chunks share text to retain boundary context. Overlap improves recall but increases duplicates/index size.

### Q68. What is `RecursiveCharacterTextSplitter`?

**Answer:** It tries separators in order, such as paragraphs and sentences, while respecting chunk size. It is a simple baseline; structure-aware splitters may be better for tables or code.

### Q69. What is a parent document retriever?

**Answer:** It indexes small child chunks for precise search while retrieving larger parent documents for generation context.

### Q70. What is multi-query retrieval?

**Answer:** It generates several query variants, retrieves for each, and merges results. It can improve recall but adds model calls and retrieval cost.

### Q71. What is context compression?

**Answer:** It filters/reranks retrieved documents or extracts relevant spans before generation.

### Q72. What is reranking in LangChain?

**Answer:** Reranking reorders retrieved documents using a cross-encoder or strong model. LCEL can chain retrieval, reranker, and prompt.

### Q73. What is ensemble retrieval?

**Answer:** Ensemble retrieval combines lexical and vector retrievers using weighted or reciprocal-rank fusion.

### Q74. What is `MultiVectorRetriever`?

**Answer:** It separates retrieval representations from returned documents. Example: index summaries or hypothetical questions but return complete source documents.

### Q75. What is self-query retrieval?

**Answer:** A model translates natural language into metadata filters plus semantic query. Validate and constrain metadata fields to avoid injection or unsupported filters.

### Q76. What is conversation-aware retrieval?

**Answer:** It rewrites a follow-up question using conversation context before retrieval. LangGraph state is useful to maintain explicit query, history, filters, and evidence.

### Q77. What is a RAG chain?

**Answer:** Typical flow: history/query rewrite → retrieve → merge evidence → prompt → model → parser/citation validation.

### Q78. How do you cite sources in LangChain RAG?

**Answer:** Add document IDs and URLs to metadata, instruct generation to reference IDs, parse citations, and validate every citation against supplied passages.

### Q79. What is groundedness verification?

**Answer:** Check that generated claims are supported by retrieved context using deterministic overlap/rules or a separate judge model.

### Q80. How do you avoid vector-store ACL leakage?

**Answer:** Filter tenant/document IDs at the retrieval call and enforce authorization again after retrieval and before generation. Do not trust user-supplied metadata alone.

### Q81. What is RAG evaluation in LangChain?

**Answer:** Evaluate retrieval recall/NDCG and answer groundedness, relevance, citation fidelity, refusal, latency, cost, and end-to-end success with representative cases.

---

## 6. Memory and Conversation State

### Q82. What is LangChain memory?

**Answer:** Memory stores conversation or derived state. Modern applications should use typed application state/checkpointing rather than an opaque memory object.

### Q83. What is `ConversationBufferMemory`?

**Answer:** It stores raw conversation messages. It is simple but can grow context and cost quickly.

### Q84. What is `ConversationBufferWindowMemory`?

**Answer:** It retains recent messages only. Older facts are lost unless summarized or stored as structured state.

### Q85. What is `ConversationSummaryMemory`?

**Answer:** It summarizes history. It reduces tokens but loses detail and introduces model-generated errors.

### Q86. What is `ConversationSummaryBufferMemory`?

**Answer:** It retains recent raw messages and summarizes older ones under a token threshold.

### Q87. Why is memory not a database?

**Answer:** Memory is context, often lossy or private. Systems of record must remain authoritative and durable.

### Q88. What is chat history persistence?

**Answer:** Persist conversation messages, metadata, and state across sessions with tenant/user isolation and retention policies.

### Q89. What is stateless versus stateful design?

**Answer:** Stateless requests derive all needed context externally. Stateful graphs preserve workflow progress and conversation state. Stateful systems require expiry, cleanup, and concurrency control.

### Q90. How do you isolate conversation memory?

**Answer:** Include tenant/user/thread identifiers, authorize thread access, isolate stores, and prevent cross-thread retrieval/caching.

### Q91. What is conversation compression?

**Answer:** Compression combines rolling summary, selected facts, and recent messages. It is more controllable than blindly truncating.

---

## 7. LangGraph Fundamentals

### Q92. What is LangGraph?

**Answer:** LangGraph is a framework for stateful, graph-based workflows. Nodes perform work and edges control state transitions.

### Q93. What is a state graph?

**Answer:** A state graph has a typed state schema, entry point, nodes, edges, and optional interrupt/checkpoint behavior.

### Q94. What is a state?

**Answer:** State is durable workflow data: messages, evidence, tool results, user approvals, retries, tenant context, and output.

### Q95. What is a node?

**Answer:** A node is a function receiving state and producing a state update. Nodes should perform one bounded responsibility.

### Q96. What is an edge?

**Answer:** An edge moves execution from one node to another. Conditional edges route based on state.

### Q97. What is a conditional edge?

**Answer:** A conditional edge calls a routing function and returns the next node:

```python
graph.add_conditional_edges(
    "route",
    choose_next,
    {"tools": "tools", "end": END}
)
```

### Q98. What is `START`?

**Answer:** `START` represents graph entry and receives initial state updates.

### Q99. What is `END`?

**Answer:** `END` represents terminal execution and output state.

### Q100. What is a TypedDict state schema?

**Answer:** `TypedDict` describes state keys and types. It is static validation/documentation; Pydantic or runtime checks enforce dynamic values.

### Q101. What is a Pydantic state schema?

**Answer:** Pydantic state validates fields and can support nested data. It may add overhead and differ in merge behavior.

### Q102. What is a state reducer?

**Answer:** A reducer defines how parallel or repeated node updates merge into state:

```python
messages: Annotated[list[AnyMessage], add_messages]
```

### Q103. Why is `add_messages` useful?

**Answer:** It merges new messages by ID and allows updates/replacements rather than blindly overwriting conversation history.

### Q104. What is a channel?

**Answer:** A channel is a named state mechanism, often reduced or last-write-wins. LangGraph 1.x exposes state schemas as channels internally.

### Q105. What is a subgraph?

**Answer:** A subgraph is a graph reused as a node or nested workflow. It isolates state and implementation while composing larger workflows.

### Q106. What is graph compilation?

**Answer:** `build.compile(...)` validates structure and creates an executable app with entry nodes, state, checkpoints, and interrupts.

### Q107. What is graph visualization?

**Answer:** Graph visualization renders nodes and edges for design review. It does not validate runtime data quality or side-effect safety.

---

## 8. LangGraph Execution and State

### Q108. What is `invoke` in LangGraph?

**Answer:** `invoke(state, config)` runs until termination or interrupt and returns final state.

### Q109. What is `ainvoke` in LangGraph?

**Answer:** It runs a graph asynchronously and is used for I/O-bound retrieval/model/tool nodes.

### Q110. What is `stream` in LangGraph?

**Answer:** It emits node/state events as the graph advances. `stream_mode` controls updates, values, messages, or custom events.

### Q111. What is `stream_mode="updates"`?

**Answer:** It emits state updates for each node rather than complete state snapshots.

### Q112. What is `stream_mode="values"`?

**Answer:** It emits the complete state after updates.

### Q113. What is `stream_mode="messages"`?

**Answer:** It emits model message chunks and metadata for UI token streaming.

### Q114. What is `Command`?

**Answer:** `Command` combines state updates with control routing. It can update state and resume a named node/route in one result.

### Q115. What is `Send`?

**Answer:** `Send` creates a dynamic branch to a node with a specific state payload. It enables map/reduce fan-out over documents or tasks.

### Q116. How do you implement fan-out/fan-in?

**Answer:** Use routing/`Send` to create worker state for each item and a reducer/aggregate node to merge results.

### Q117. What is an interrupt?

**Answer:** An interrupt pauses graph execution at a defined point until a caller resumes with approved/edited state.

### Q118. What is human-in-the-loop approval?

**Answer:** Use `interrupt_before`/`interrupt` for sensitive tool execution, approval, or review. Persist state and identity and reauthorize after resume.

### Q119. What is `interrupt_before`?

**Answer:** It pauses before running a node, allowing state review or approval.

### Q120. What is `interrupt_after`?

**Answer:** It pauses after a node and exposes its result before subsequent action.

### Q121. What is resume?

**Answer:** Resume continues a persisted thread after interrupt or failure using thread/checkpoint ID and approved state.

### Q122. What is a thread ID?

**Answer:** A thread ID identifies a stateful graph conversation/workflow. It must be tenant/user isolated.

### Q123. What is a checkpoint?

**Answer:** A checkpoint stores graph state after an execution step. It enables pause/resume, time travel, and recovery.

### Q124. What is a checkpointer?

**Answer:** A checkpointer persists state to memory or external storage. Common choices include SQLite/Postgres or managed persistence.

### Q125. What is `MemorySaver`?

**Answer:** `MemorySaver` stores checkpoints in process memory and is suitable for tests/local development, not durable multi-process production.

### Q126. What is `SqliteSaver`?

**Answer:** It persists checkpoints to SQLite. It is simple for local/single-node workloads but has production scaling/HA limits.

### Q127. What is `PostgresSaver`?

**Answer:** It persists checkpoints to PostgreSQL, supporting durable production state with transaction, backup, and concurrency considerations.

### Q128. What is time travel?

**Answer:** Time travel retrieves/reruns prior graph checkpoints. It helps debugging and replay, but replay may repeat external side effects.

### Q129. What is replay safety?

**Answer:** Replay can repeat tool calls or transactions. Use idempotency keys, side-effect audit, approval state, and compensation where needed.

### Q130. What is graph versioning?

**Answer:** Graph/code versions and checkpoint schemas should be versioned because old state may not match new nodes or reducers.

### Q131. What is checkpoint retention?

**Answer:** Retention defines how long thread state/checkpoints persist. It should include privacy, deletion, legal hold, cost, and access controls.

### Q132. How do you handle concurrent updates to a thread?

**Answer:** Serialize thread execution or use optimistic versioning/conflict detection. Prevent separate requests from overwriting state or duplicate side effects.

---

## 9. LangGraph Patterns

### Q133. What is a supervisor graph?

**Answer:** A supervisor routes tasks to specialist nodes/agents and aggregates results. Use explicit allowed routes and budgets.

### Q134. What is a router graph?

**Answer:** A router classifies intent and sends it to retrieval, tool, escalation, or direct response nodes.

### Q135. What is a prompt/retrieval/answer graph?

**Answer:** Query rewrite, retrieve, rerank, context assembly, generation, citation validation, and fallback are separate nodes.

### Q136. What is a tool-calling graph?

**Answer:** Model node emits tool calls; router sends to tool node; tool results return to model node; repeated until final response or limit.

### Q137. What is an agentic RAG graph?

**Answer:** It dynamically retrieves, routes, revises queries, verifies evidence, and escalates. It should not become an unbounded loop.

### Q138. What is a plan-execute graph?

**Answer:** Planner creates tasks, executor runs them, reviewer validates result, and state stores dependencies and outputs.

### Q139. What is a reflection graph?

**Answer:** A critic evaluates draft output and requests revisions or human review. It adds latency/cost and should use measurable rubrics.

### Q140. What is a multi-agent graph?

**Answer:** Separate specialized nodes communicate through shared or scoped state. It adds complexity and requires trust/authorization boundaries.

### Q141. What is a map-reduce graph?

**Answer:** Split a large document/task, run workers through `Send`, reduce outputs, and handle partial failure.

### Q142. What is an iterative retrieval graph?

**Answer:** Retrieve, evaluate evidence, rewrite query, and retrieve again until sufficient or budget exhausted.

### Q143. What is a guardrail node?

**Answer:** A node validates input, policy, authorization, output schema, citations, or tool side effects before progression.

### Q144. What is an approval state?

**Answer:** State records requested action, approver, scope, timestamp, and decision. It prevents relying on a transient boolean alone.

### Q145. What is a compensation node?

**Answer:** It reverses or mitigates a partial external side effect after failure. Use idempotent compensation and audit.

### Q146. What is an escalation node?

**Answer:** It stops autonomous action and returns a human-review/ticket status or safely degraded response.

---

## 10. Checkpointing and Persistence

### Q147. What is a saver?

**Answer:** A saver writes checkpoints, reads history, and supports updates. External savers require encryption, migrations, retention, and isolation.

### Q148. What is a store in LangGraph?

**Answer:** A store persists cross-thread application data such as long-term memories or entities, distinct from checkpoint state for one thread.

### Q149. What is namespace in LangGraph Store?

**Answer:** A namespace partitions stored values. It should include tenant/user/feature and allow authorized scoped access.

### Q150. What is semantic memory?

**Answer:** Semantic memory stores reusable facts or preferences. It must be source-rated, editable, deletable, and scoped.

### Q151. What is episodic memory?

**Answer:** Episodic memory stores past interactions/events. It should be summarized and not indiscriminately replayed.

### Q152. What is memory poisoning?

**Answer:** Untrusted text or data corrupts long-term memory. Validate provenance and require confirmation for sensitive permanent facts.

### Q153. What is checkpoint encryption?

**Answer:** Encrypt state at rest and in backups, restrict service access, mask logs, and support tenant/key deletion when required.

### Q154. How do you migrate graph state?

**Answer:** Version graph/state/checkpoint schemas, migrate or branch old threads, and retain backward adapters. Never assume old reducers are compatible.

---

## 11. Advanced LangGraph

### Q155. What is graph recursion?

**Answer:** Graph recursion is repeated node execution during one run. Set recursion limits and terminate with explicit budget conditions.

### Q156. What is loop detection?

**Answer:** Detect repeated states, tool calls, retrieval queries, or unchanged outputs. Stop and escalate after a configured threshold.

### Q157. What is deterministic routing?

**Answer:** Routing uses explicit rules/state instead of model calls. Use it for clear authorization, intent, or policy decisions.

### Q158. What is model routing?

**Answer:** Route by cost, risk, latency, language, or task complexity to different models. Record version and fallback state.

### Q159. What is dynamic graph construction?

**Answer:** Build nodes/edges at runtime from configuration or user role. Validate graph structure and authorization before compilation.

### Q160. What is distributed LangGraph execution?

**Answer:** Nodes or services execute across processes/queues. Checkpoint state, durable tasks, idempotency, leases, and replay semantics become explicit concerns.

### Q161. What is exactly-once behavior?

**Answer:** Exactly once is difficult across model/tool/database boundaries. Combine idempotency, transaction/outbox, checkpoint state, and retries for the achievable semantics.

### Q162. What is durable execution?

**Answer:** Durable execution preserves progress and resumes after process failure. It depends on checkpointing, durable queues, and replay-safe tools.

### Q163. What is a task lease?

**Answer:** A lease gives a worker exclusive time to complete a task. It prevents lost work but requires expiry, fencing, and retry handling.

### Q164. What is event sourcing for agents?

**Answer:** Store model/tool/state events as append-only history. It supports audit and replay but requires privacy and side-effect handling.

### Q165. What is state corruption?

**Answer:** Invalid state makes routing or tool calls unsafe. Add schemas, invariants, validation nodes, rollback, and thread quarantine.

### Q166. What is partial failure handling?

**Answer:** Preserve completed branches, mark failed branches, aggregate partial results, and expose explicit status rather than return a false success.

### Q167. What is fan-out concurrency safety?

**Answer:** Bound worker count, aggregate with reducers, isolate provider/tool credentials, and merge partial failure explicitly.

### Q168. What is graph observability?

**Answer:** Trace graph ID, thread ID, node, state update, model/tool ID, latency, token/cost, checkpoint, retry, and interrupt status.

### Q169. What is secret handling in LangGraph state?

**Answer:** Do not place secrets in prompts/checkpoints. Reference secret IDs and load them only inside authorized tool/model boundaries.

### Q170. What is PII handling in graph state?

**Answer:** Minimize, tokenize or redact fields, set retention, restrict logs/checkpoints, and provide deletion/export workflows.

---

## 12. Security and Governance

### Q171. How do you defend against tool prompt injection?

**Answer:** Treat tool/document text as data, separate instructions, validate schemas and authorization, require HITL for side effects, and constrain network/filesystem access.

### Q172. How do you protect against SSRF through tools?

**Answer:** Allowlist URLs/domains, block private/cloud metadata ranges, revalidate redirects/DNS, run tools with limited network identity, and time out requests.

### Q173. How do you protect filesystem tools?

**Answer:** Use allowlisted roots, canonicalize paths, reject traversal, enforce file types/sizes, and isolate process permissions.

### Q174. How do you protect shell/code tools?

**Answer:** Prefer typed APIs over shell commands. Sandbox execution, allowlist binaries, remove credentials/network, set limits, and disallow arbitrary generated code for high-risk tasks.

### Q175. How do you audit agent actions?

**Answer:** Log actor, tenant, thread, graph/node/tool versions, arguments with redaction, authorization, result, timestamp, and compensation ID.

### Q176. How do you implement authorization for tools?

**Answer:** Authorize the identity and resource inside the tool, not only in the model prompt. Revalidate before resume/compensation.

### Q177. How do you implement tenant isolation?

**Answer:** Scope thread/checkpoint/store/retrieval/cache/tool credentials by tenant. Test cross-tenant negative cases and never trust model-produced tenant IDs.

### Q178. How do you prevent secret exfiltration?

**Answer:** Avoid secret-bearing prompts, restrict tool outputs, filter logs, enforce network/data egress, and validate external destinations.

### Q179. What is agent sandboxing?

**Answer:** Sandboxing limits file, network, process, and cloud permissions. It is defense in depth alongside schema and human approval.

### Q180. What is policy-as-code for agents?

**Answer:** Declarative policy validates routes, tool arguments, fields, and identities before execution. It should be testable/versioned and separately enforced.

### Q181. What is high-risk vs low-risk LangGraph routing?

**Answer:** Low-risk read/search nodes may run autonomously. Writes, payments, identity changes, and external comms require tighter approval and fallback.

---

## 13. Evaluation and Testing

### Q182. How do you test LangChain chains?

**Answer:** Unit-test parsers, prompts with fake models, retrievers, tool schemas, fallbacks, and full chain inputs/outputs. Use fixtures not live providers.

### Q183. How do you test LangGraph nodes?

**Answer:** Test each node as a pure function where possible, inject model/tool dependencies, and assert state updates and side effects.

### Q184. How do you test routing?

**Answer:** Cover every route, unknown output, ambiguity, loop limit, state mutation, and denied/unauthorized transitions.

### Q185. How do you test interrupts?

**Answer:** Assert pause state, persisted thread/checkpoint, resume behavior, approval/denial, stale approval, and idempotent tool execution.

### Q186. How do you test a tool-calling agent?

**Answer:** Mock tool messages, malformed arguments, repeated calls, tool failure, timeout, partial output, denied authorization, and iteration limits.

### Q187. How do you test RAG?

**Answer:** Use query/document triples and retrieval metrics plus groundedness, relevance, citation, refusal, stale-document, ACL, and query-rewrite slices.

### Q188. What is offline evaluation?

**Answer:** It evaluates fixed cases with human or automated labels. It catches regression but may miss real retrieval/user behavior.

### Q189. What is online evaluation?

**Answer:** It measures live behavior through feedback, experiments, satisfaction, completion, escalation, and guardrails.

### Q190. What is an LLM-as-judge in LangSmith?

**Answer:** It uses an evaluator model for scales such as relevance or correctness. Calibrate to human labels and control for evaluator position/bias.

### Q191. What is a LangSmith dataset?

**Answer:** A versioned set of inputs, expected outputs/reference docs, metadata, and rubrics used for experiment runs.

### Q192. What is tracing cardinality?

**Answer:** Limit high-cardinality labels and payload logging. Use trace, thread, run, model, and tenant IDs in controlled fields.

### Q193. What is prompt regression testing?

**Answer:** Run a prompt change against benchmark cases, safety slices, cost/latency, and schema compliance before canary rollout.

### Q194. How do you detect hallucination?

**Answer:** Ground claims against retrieved context, require citations, run claim verification, detect unsupported/entity/date/number claims, and maintain abstention.

### Q195. How do you evaluate an agent?

**Answer:** Measure task success, number/quality of tool calls, cost, latency, repeat calls, unsafe actions, escalation, partial completion, and recovery.

### Q196. What is a golden test?

**Answer:** A golden test checks expected behavior for a known representative input. It is useful for stable contracts but should coexist with robustness and adversarial tests.

---

## 14. Deployment and Operations

### Q197. How do you deploy a LangGraph app?

**Answer:** Use LangGraph Server/API or package a graph behind FastAPI/Flask, external checkpointer, auth, versioned graph, queue/timeouts, tracing, secrets, and health checks.

### Q198. What is LangGraph Platform/Server?

**Answer:** It provides deployment, persistence, streaming, threads, assistants, API, HITL, and operational primitives. Platform naming/features vary by edition, so validate the pinned version.

### Q199. What is an assistant in LangGraph deployment?

**Answer:** An assistant is a configurable graph/prompt/model deployment. It should carry a stable ID and version and enforce tenant authorization.

### Q200. What is a deployment revision?

**Answer:** A revision is a graph/code/config/model snapshot. Promote through environment and traffic controls with rollback.

### Q201. How do you manage API keys?

**Answer:** Store provider keys in a secret manager, bind through short-lived workload identities, restrict scope/rotation, and never log or checkpoint them.

### Q202. How do you implement streaming in production?

**Answer:** Use SSE/WebSocket, emit message events and final state, handle disconnect/cancellation, heartbeats, proxy buffering, and backpressure.

### Q203. How do you implement cancellation?

**Answer:** Propagate cancellation through async model/tool calls, mark thread attempt canceled, stop provider generation, and avoid non-idempotent side effects.

### Q204. How do you scale LangGraph?

**Answer:** Scale stateless app workers; keep checkpointer/store durable; distribute jobs/queues; bound graph concurrency; and scale model/retrieval providers separately.

### Q205. How do you implement retries?

**Answer:** Retry only transient model/provider/retrieval calls with jitter/backoff. Reuse durable state, idempotency keys, attempt counts, and circuit breakers.

### Q206. How do you handle provider outages?

**Answer:** Timeout, circuit break, route fallback model/provider/cache/rules, return degraded status, and preserve thread state for safe resume.

### Q207. How do you handle thread migration?

**Answer:** Export approved state, remap tenant/IDs, migrate checkpoint/store versions, verify secrets/permissions, and test old/new graph compatibility.

### Q208. How do you delete conversation data?

**Answer:** Delete checkpoints, messages, summaries, vector caches, long-term store entries, traces/log samples, backups, and external provider retained data according to policy.

### Q209. How do you version prompts and graphs?

**Answer:** Store prompt/graph/model/config IDs in state/traces and registers. Deploy backward-compatible schema changes and pin production revisions.

### Q210. How do you roll back a LangGraph deployment?

**Answer:** Restore graph/prompt/model/checkpoint-compatible versions, route traffic to old revision, preserve external data, and block incompatible replay.

### Q211. What belongs in readiness for LangGraph?

**Answer:** Model/provider, checkpointer, store, vector retrieval, tool dependencies, schema migration, secrets, and queue capacity should be available.

### Q212. What belongs in liveness?

**Answer:** Process/event loop responsiveness and basic internal health. Avoid marking liveness false for temporary downstream or model unavailability.

### Q213. How do you measure cost?

**Answer:** Track tokens, provider/tool/retrieval calls, retries, graph node count, vector operations, compute, and egress. Attribute cost by tenant/thread/feature.

### Q214. How do you reduce LangChain/LangGraph cost?

**Answer:** Cache prompts/results, route small tasks, shorten context, batch/rerank narrowly, avoid reflection loops, prefetch, stream, and set budgets.

### Q215. How do you implement rate limits?

**Answer:** Limit by tenant/user/thread/tool/model with distributed counters and token budgets. Return retry-after and fail open/closed according to risk.

---

## 15. Senior-Level Architecture Scenarios

### Q216. Design a LangGraph customer-support agent.

**Answer:** Separate intent/ACL router, knowledge retrieval, account lookup, draft response, action approval, tool execution, resolution, and escalation nodes.

Use typed state, tenant/thread/store isolation, interrupts for writes/refunds, idempotency, audit, replay-safe checkpoints, retrieval citations, model fallbacks, and human escalation.

### Q217. Design a multi-document financial analysis workflow.

**Answer:** Use ingestion, document validation, metadata extraction, chunk/document fan-out, evidence aggregation, numeric reconciliation, draft, reviewer/human, and report state.

Test unsupported documents, conflicting evidence, stale data, citations, cost, partial failure, and deterministic numeric recomputation.

### Q218. Design an enterprise RAG assistant.

**Answer:** Authenticate, rewrite query, retrieve ACL-filtered documents, rerank, assemble evidence, generate, validate citations/claims, and stream.

Use LangGraph for query recovery, retrieval retries, evidence sufficiency, escalation, checkpointed follow-up, and output guardrails.

### Q219. Design an autonomous coding agent.

**Answer:** Plan with user goal, retrieve repo context, generate patch in sandbox, run tests/lint, inspect diff, request approval, then commit/deploy only through privileged CI.

Use bounded iterations, explicit patch state, test feedback, isolated worktree, no arbitrary production credentials, and audit.

### Q220. Design an approval workflow.

**Answer:** Create typed request state, validate policy/risk, interrupt for approver, persist decision and scope, reauthorize on resume, execute idempotently, verify result, and compensate on failure.

### Q221. How would you add LangGraph to an existing LangChain app?

**Answer:** Identify state boundaries and side-effect nodes, keep LCEL chains as nodes, add typed state/reducers, configure checkpointer, add routes/interrupts, and move only complex control to graph.

### Q222. When should you not use agents?

**Answer:** Do not use agents for deterministic CRUD, fixed approval, financial calculations, simple one-call retrieval, or safety-critical decisions with no human/reliable verification.

### Q223. How would you reduce hallucination in a tool agent?

**Answer:** Validate tool arguments/results, ground claims, require citations, avoid long context, verify calculations, use deterministic tools, add critic/evidence node, and abstain/escalate.

### Q224. How would you migrate memory to a checkpointer/store?

**Answer:** Define thread vs long-term state, add schemas/namespaces, migrate existing conversation facts with provenance, isolate tenants, set retention/deletion, and test state compatibility.

### Q225. How would you explain LangChain versus LangGraph to a leader?

**Answer:** LangChain provides composable LLM/RAG/tool primitives. LangGraph organizes them into stateful workflows with durable progress, branching, HITL, and replay. Use both rather than choosing a binary stack.

---

## 16. Rapid Review

- **Runnable:** standard composable LCEL interface.
- **Prompt:** structured role/context/input.
- **Parser:** validates model text into typed output.
- **Retriever:** query to documents.
- **Tool:** name/schema/implementation.
- **Agent:** dynamic model-controlled tool loop.
- **LCEL:** readable runnable composition.
- **LangSmith:** trace/eval/monitor.
- **LangGraph:** stateful graph/workflow.
- **Node:** state transformation/action.
- **Edge:** state transition/route.
- **Conditional edge:** routing function.
- **Reducer:** merges state updates.
- **Subgraph:** reusable nested workflow.
- **Checkpoint:** persisted execution state.
- **Thread:** isolated stateful run history.
- **Interrupt:** pause for approval/edit.
- **Resume:** continue persisted execution.
- **Send:** dynamic fan-out branch.
- **Command:** update state and route.
- **Store:** cross-thread durable facts.
- **HITL:** human gate for sensitive work.
- **Fallback:** explicit alternative after failure.
- **Memory:** context; systems of record remain authoritative.
- **Tool safety:** least privilege, validation, approval, audit.
- **Agent loop:** limit iterations/time/cost.
- **RAG:** retrieval quality and grounded generation.
- **Streaming:** first token and cancellation.
- **Replay:** idempotency and side-effect safety.
- **Observability:** trace node, state, model, tool, cost.
- **Version:** graph, state, prompt, model, index together.