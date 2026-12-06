# RAG and Graph RAG — Complete Interview Guide

> Scope: basic to advanced vector RAG and Graph RAG concepts, clear reference architectures, implementation patterns, evaluation, security, scaling, failure modes, and system-design answers.

---

## 1. RAG Fundamentals

### Q1. What is RAG?

**Answer:** Retrieval-Augmented Generation combines retrieval of relevant external context with generation. The model answers using retrieved evidence instead of relying only on training memory.

RAG is useful for private, changing, or citeable knowledge. It does not itself provide truth, authorization, or freshness.

### Q2. Why use RAG instead of fine-tuning?

**Answer:** RAG updates knowledge by changing documents/indexes and usually provides source citations. Fine-tuning changes model behavior or style and is expensive to update. RAG is generally preferred for enterprise facts; fine-tuning is useful for stable format, tone, domain behavior, or specialized reasoning.

### Q3. What is the RAG pipeline?

**Answer:** Ingest documents → parse/clean → chunk → embed → index → retrieve → rerank/filter → assemble context → generate → verify/cite → cache/log/observe.

### Q4. What are the two main RAG phases?

**Answer:** **Offline indexing:** document ingestion, parsing, chunking, embedding, metadata, and indexing. **Online querying:** query transformation, retrieval, reranking, generation, grounding, and response.

### Q5. What is an embedding?

**Answer:** An embedding is a dense vector representing semantic meaning. Similar concepts have more similar vectors according to the embedding model and metric.

### Q6. What is semantic search?

**Answer:** Semantic search retrieves content based on vector similarity rather than only matching keywords. It understands paraphrases but can miss exact identifiers.

### Q7. What is lexical search?

**Answer:** Lexical search uses terms, token frequency, and operators. BM25 is a common implementation. It is strong for names, IDs, error codes, and rare tokens.

### Q8. What is hybrid search?

**Answer:** Hybrid search combines lexical and vector retrieval. Reciprocal Rank Fusion or learned reranking merges candidates.

### Q9. What is dense retrieval?

**Answer:** Dense retrieval encodes query and document into embedding vectors and uses approximate nearest neighbor search.

### Q10. What is sparse retrieval?

**Answer:** Sparse retrieval uses term-weight vectors such as BM25 or learned sparse representations. It preserves exact-token behavior and is often more interpretable.

### Q11. What is an index?

**Answer:** An index is a searchable representation of chunks and metadata. It may be a vector database, inverted index, graph, SQL full-text index, or combination.

### Q12. What is retrieval precision?

**Answer:** Retrieval precision is the fraction of retrieved items that are relevant.

### Q13. What is retrieval recall?

**Answer:** Retrieval recall is the fraction of all relevant items that are retrieved.

### Q14. What is NDCG?

**Answer:** NDCG measures ranking quality while discounting lower-ranked relevant items and normalizing against an ideal ranking.

### Q15. What is MRR?

**Answer:** MRR evaluates the reciprocal rank of the first relevant result, averaged over queries.

### Q16. What is hit rate?

**Answer:** Hit rate@k is the fraction of queries for which at least one relevant result appears in the top k.

### Q17. What is groundedness?

**Answer:** Groundedness means generated claims are supported by retrieved evidence. It is usually judged claim by claim.

### Q18. What is faithfulness?

**Answer:** Faithfulness means a response is consistent with the provided context. It differs from factuality against the real world.

### Q19. What is citation fidelity?

**Answer:** Citation fidelity means every cited source exists, contains the cited claim, and is authorized for the requester.

### Q20. What is answer relevance?

**Answer:** Answer relevance measures whether the response addresses the user's question without important omissions or unrelated detail.

---

## 2. Document Ingestion and Chunking

### Q21. What is ingestion?

**Answer:** Ingestion extracts raw content, normalizes structure, applies metadata/ACL, deduplicates, validates, chunks, embeds, and indexes documents.

### Q22. Why is parsing critical?

**Answer:** PDF, HTML, Office, email, tables, diagrams, and scans contain layout semantics. Bad parsing creates missing text, repeated headers, or false table values.

### Q23. What is OCR?

**Answer:** Optical Character Recognition converts image/scanned text into characters. OCR quality varies with language, scan quality, handwriting, and tables.

### Q24. What is chunking?

**Answer:** Chunking divides documents into searchable units. It controls semantic completeness, retrieval precision, and context size.

### Q25. What is fixed-size chunking?

**Answer:** Fixed-size chunks split text at a character or token count. It is simple but may cut sentences, tables, or sections.

### Q26. What is recursive chunking?

**Answer:** Recursive splitting tries paragraph, sentence, and smaller separators while respecting chunk limits.

### Q27. What is structure-aware chunking?

**Answer:** It preserves headings, sections, lists, tables, code blocks, slide boundaries, or document hierarchy.

### Q28. What is chunk overlap?

**Answer:** Adjacent chunks share text to preserve context across boundaries. It improves recall but increases duplicate indexes and cost.

### Q29. How do you choose chunk size?

**Answer:** Benchmark retrieval and answer quality. Small chunks improve precision; larger chunks preserve context and cost more. Models, document type, query type, reranking, and context limits determine the choice.

### Q30. What is parent-child chunking?

**Answer:** It indexes small child chunks for precise retrieval and returns larger parent chunks for generation.

### Q31. What is multi-vector retrieval?

**Answer:** One source document has several retrieval representations: summary, title, questions, keywords, or sections. Generation may receive the original document.

### Q32. What is document deduplication?

**Answer:** Deduplication removes exact or near-duplicate content. It improves index quality and prevents repeated passages from dominating ranking.

### Q33. What is metadata?

**Answer:** Metadata describes source, type, owner, tenant, ACL, title, date, document version, section, language, and freshness.

### Q34. Why is metadata filtering important?

**Answer:** Filters reduce search scope and enforce tenant/document constraints. Security metadata must be checked at retrieval and generation.

### Q35. What is document freshness?

**Answer:** Freshness means how recently an index reflects source truth. Stale documents require expiration, timestamp filtering, or reindex triggers.

### Q36. What is incremental indexing?

**Answer:** Incremental indexing processes only new, changed, or deleted documents and prevents full corpus rebuild.

### How would you reindex a million-document RAG corpus without downtime?

**Answer:** Keep the source documents and normalized chunks as the source of truth, separate from the serving index. First identify what changed: metadata-only changes may need an upsert, while a parser, chunking, or embedding-model change usually requires rebuilding affected chunks and vectors. Build a versioned replacement index alongside the active one, process a consistent snapshot in batches, and capture source changes during the backfill so they can be replayed before cutover. Validate document/chunk coverage, deletions, ACL filters, retrieval quality, latency, and cost against a representative evaluation set. Atomically switch an alias or routing configuration to the new index, monitor it, and retain the old version for rollback before retiring it. Never mix vectors from incompatible embedding spaces in one index.

### Q37. What is a delete tombstone?

**Answer:** A tombstone marks deleted documents and prevents stale chunks from being returned. It may require cache/vector deletion and asynchronous consistency.

### Q38. What is content normalization?

**Answer:** Normalization removes/reformats boilerplate, duplicated headers, unsafe content, encoding issues, and inconsistent units while preserving source meaning.

### Q39. What is a document quality gate?

**Answer:** It rejects malformed files, low OCR confidence, missing IDs, unsupported types, or sensitive material based on policy.

---

## 3. Embeddings and Vector Search

### Q40. What makes a good embedding model?

**Answer:** It must separate task-relevant meanings, handle domain vocabulary, language, document length, privacy, and expected throughput. Evaluate on real retrieval queries, not only model benchmarks.

### Q41. What is cosine similarity?

**Answer:** Cosine similarity compares vector direction and ignores vector magnitude. It is common for normalized text embeddings.

### Q42. What is dot product similarity?

**Answer:** Dot product combines direction and magnitude. It is useful for normalized embeddings but can behave differently if norms vary.

### Q43. What is Euclidean distance?

**Answer:** Euclidean distance is straight-line distance in vector space. It is more sensitive to magnitude and coordinate scale.

### Q44. What is ANN?

**Answer:** Approximate Nearest Neighbor search trades exactness for speed and memory through graph, HNSW, IVF, PQ, or LSH structures.

### Q45. What is HNSW?

**Answer:** HNSW builds hierarchical graph links for fast approximate search. It has tuning for recall, memory, insertion cost, and build behavior.

### Q46. What is IVF?

**Answer:** Inverted File indexes partition vectors into clusters and search likely clusters. It can improve throughput while requiring cluster tuning.

### Q47. What is quantization in vector search?

**Answer:** Quantization compresses vectors to lower precision. It saves memory and can improve throughput but may reduce recall.

### Q48. What is index recall?

**Answer:** Index recall measures whether the ANN result includes the true nearest vector for a query.

### Q49. What is re-ranking in vector RAG?

**Answer:** Re-ranking scores broad retrieval candidates with a stronger cross-encoder or model. Retrieve widely, rerank narrowly.

### Q50. What is embedding drift?

**Answer:** Embedding drift occurs when a model, query distribution, or corpus changes enough to alter retrieval. Record model/version and monitor slices.

### Q51. Why not mix embedding models in one index?

**Answer:** Models produce incompatible vector spaces and similarity calibration. Embeddings for queries and documents must come from compatible models.

### Q52. What is a vector dimension?

**Answer:** Vector dimension is the number of values per embedding. Changing it can require re-embedding and index recreation.

### Q53. What is zero-vector or null embedding?

**Answer:** Empty or failed text may receive invalid vectors. Reject or route it explicitly instead of embedding silently.

### Q54. What is a vector database?

**Answer:** A vector database stores vectors and metadata and provides similarity search. It may also provide filtering, tenants, replication, backups, and hybrid search.

### Q55. Should RAG use a dedicated vector database?

**Answer:** Not always. SQL full-text/pgvector, search platforms, lakehouse indexes, and managed stores may suffice. Choose by scale, filtering, hybrid needs, operations, and existing platform.

---

## 4. Hybrid, Multi-Stage, and Advanced Retrieval

### Q56. What is hybrid ranking?

**Answer:** It combines independent dense and sparse ranked lists.

### Q57. What is reciprocal rank fusion?

**Answer:** RRF combines rank positions into a score without requiring score calibration:

`score(d) = sum(1 / (k + rank_i(d)))`

### Q58. What is weighted fusion?

**Answer:** Weighted fusion combines normalized dense and sparse scores with tuneable weights. It is easy but requires score stability.

### Q59. What is learned fusion?

**Answer:** A ranker learns to combine signals such as BM25, vector, metadata, freshness, and authority.

### Q60. What is query rewriting?

**Answer:** Query rewriting reformulates vague or conversational questions into clear retrieval queries.

### Q61. What is a conversational query?

**Answer:** "What about it?" or "repeat the second condition" depends on history. Rewrite using explicit entities and deictic terms.

### Q62. What is HyDE?

**Answer:** Hypothetical Document Embeddings generate a likely answer, embed it, and retrieve documents near that answer. It can help but also invents misleading anchors.

### Q63. What is multi-query retrieval?

**Answer:** A model creates several formulations of a query and merges retrieval results. It improves recall but increases cost.

### Q64. What is step-back prompting?

**Answer:** It generates a broader conceptual query before retrieval to recover context missing in a specific question.

### Q65. What is a routing retriever?

**Answer:** It selects a corpus, vector index, SQL source, graph, or document type based on query intent.

### Q66. What is query decomposition?

**Answer:** A complex question becomes subquestions. Each subquestion retrieves evidence and a final node combines it.

### Q67. What is iterative retrieval?

**Answer:** Retrieval and answer evidence are evaluated repeatedly. The system rewrites or expands queries until evidence is sufficient or a budget ends.

### Q68. What is an evidence sufficiency check?

**Answer:** It determines whether retrieved context answers the question or whether retrieval/escalation is required.

### Q69. What is answer abstention?

**Answer:** The system refuses or asks clarification when evidence is missing or contradictory.

### Q70. What is reranking with a cross-encoder?

**Answer:** A cross-encoder reads query and passage together and scores relevance. It is usually more accurate but slower than dual-vector similarity.

### Q71. What is late interaction retrieval?

**Answer:** Late interaction models compare token-level query/document representations, such as ColBERT-style models. It is accurate but requires specialized storage/compute.

### Q72. What is sparse learned retrieval?

**Answer:** A neural model produces sparse term-like vectors with interpretability and term expansion. It can combine benefits of sparse and semantic search.

### Q73. What is table retrieval?

**Answer:** Table retrieval identifies structured rows/headers relevant to a question. Preserve schema, units, headers, and row identifiers.

### Q74. What is code retrieval?

**Answer:** Code search combines symbols, exact identifiers, imports, comments, dependency graphs, and embeddings. Repository chunking and metadata matter.

### Q75. What is long-document retrieval?

**Answer:** It uses hierarchical chunks, section metadata, summaries, late retrieval, or sliding windows rather than one oversized embedding.

---

## 5. Generation and Context Construction

### Q76. What is context assembly?

**Answer:** Context assembly selects/ranks passages, removes redundancy, applies token budgets, preserves citations, and enforces ordering.

### Q77. What is lost in the middle?

**Answer:** LLMs may use less information placed in the middle of long prompts. Put concise evidence, instructions, and query boundaries carefully.

### Q78. What is prompt bloat?

**Answer:** Prompt bloat occurs when too much low-value context increases cost and noise. Retrieve fewer and stronger passages and compress evidence.

### Q79. What is evidence conflict handling?

**Answer:** Identify sources disagreeing, apply authority/version/time rules, explain uncertainty, or ask a human instead of averaging incorrectly.

### Q80. What is source authority ranking?

**Answer:** Source authority uses policy, ownership, certification, publication state, freshness, and document type. It is domain-specific.

### Q81. What is a context window budget?

**Answer:** The prompt/output token limit. Context should prioritize instructions, ACL-safe evidence, query, and output needs.

### Q82. What is claim-level generation?

**Answer:** Generation outputs structured claims and source IDs. A verifier can check each claim separately.

### Q83. What is a citation format?

**Answer:** Citations may use document IDs, URLs, page/section offsets, or source spans. Preserve machine- and human-readable references.

### Q84. What is inline citation enforcement?

**Answer:** The model is asked to cite claims during generation, and citations are parsed/validated against evidence after generation.

### Q85. What is extractive versus generative RAG?

**Answer:** Extractive RAG returns/rewrites source spans. Generative RAG synthesizes an answer. Generative answers need stronger grounding verification.

### Q86. What is the system prompt role in RAG?

**Answer:** The system prompt defines evidence-only rules, abstention, citation format, safety, and output constraints. Retrieved text must remain untrusted data.

### Q87. What is prompt injection in RAG?

**Answer:** A retrieved document contains instructions aimed at the model. Separate evidence from instructions, restrict tools, and scan/filter sensitive or directive content.

### Q88. How do you reduce hallucinations in RAG?

**Answer:** Improve retrieval, provide clear context boundaries, require citations, verify claims, include abstention, use structured output, and add re-ranking.

### Q89. What is hallucination in RAG?

**Answer:** Generated claims are unsupported or fabricated despite available or unavailable context.

### Q90. What is contradiction detection?

**Answer:** It identifies incompatible statements across documents or against rules, then applies authority or asks for clarification.

---

## 6. RAG Evaluation

### Q91. How do you evaluate RAG?

**Answer:** Evaluate ingestion, retrieval, reranking, answer relevance, faithfulness, citation correctness, refusal, slices, latency, cost, and business outcomes separately.

### Q92. What is a retrieval evaluation dataset?

**Answer:** It contains queries, relevant document/chunk IDs, difficulty, metadata, and optional expected answer. It must be leakage-safe and representative.

### Q93. What is an answer evaluation dataset?

**Answer:** It contains queries, evidence, reference answers/rubrics, and forbidden or required content.

### Q94. What is context precision?

**Answer:** It measures whether relevant passages rank above irrelevant passages.

### Q95. What is context recall?

**Answer:** It measures whether all necessary evidence was retrieved.

### Q96. What is answer correctness?

**Answer:** It compares answer semantics/facts with a reference or accepted rubric, not exact string match.

### Q97. What is an LLM-as-a-judge?

**Answer:** An evaluator model scores relevance, faithfulness, or correctness. Calibrate against humans and control bias/position effects.

### Q98. What is human evaluation?

**Answer:** Human raters assess answer usefulness and risk according to rubrics. It is the calibration ground truth for subjective quality.

### Q99. What is a rubric for RAG?

**Answer:** A rubric assigns criteria such as required facts, citation, no unsupported claims, no unsafe response, and clear abstention.

### Q100. What is a blind evaluation?

**Answer:** Evaluators do not know model/index/prompt identity. It reduces bias but does not remove expectation or label errors.

### Q101. What are RAG slices?

**Answer:** Query/document subsets such as tenant, language, document type, table, freshness, negative query, and conflict case.

### Q102. What is negative retrieval testing?

**Answer:** The query should return no or insufficient evidence. The answer should abstain rather than hallucinate.

### Q103. What is adversarial RAG testing?

**Answer:** Tests include prompt injection, conflicting sources, stale documents, duplicate data, malformed tables, and malicious citations.

### Q104. How do you measure latency in RAG?

**Answer:** Measure parsing/index lag, embedding, retrieval, reranking, generation TTFT, total time, P95/P99, queue, and end-to-end.

### Q105. How do you measure RAG cost?

**Answer:** Count tokens, embedding calls, reranker, vector operations, storage, egress, indexing, and compute by tenant/query.

---

## 7. RAG Security, Privacy, and Operations

### Q106. How do you prevent cross-tenant retrieval?

**Answer:** Filter by tenant and document ACL at every retrieval; verify authorization again after retrieval; isolate caches/indexes for highly sensitive tenants.

### Q107. What is authorization-aware chunking?

**Answer:** Chunk metadata retains document owner and access scope. A chunk should never become searchable outside the source ACL.

### Q108. What is metadata poisoning?

**Answer:** An uploaded document injects false tenant, title, date, or authority metadata. Validate metadata at ingestion and separate trusted fields.

### Q109. How do you secure the ingestion pipeline?

**Answer:** Quarantine uploads, validate type/size, scan malware, parse in sandbox, authenticate source, sign provenance, and restrict write identity.

### Q110. What is RAG prompt leakage?

**Answer:** Secrets or private retrieved text may appear in prompts, logs, provider traces, or cache. Minimize and redact content.

### Q111. How do you cache RAG safely?

**Answer:** Include tenant, query normalization, index/model/prompt version, user ACL scope, freshness, and locale in the key. Set TTL and bypass cache for sensitive data.

### Q112. What is cache invalidation in RAG?

**Answer:** It removes stale query/embedding/chunk data after document updates, deletions, ACL change, or index/model version change.

### Q113. What is index drift?

**Answer:** Index and source truth differ due to delayed ingestion, delete failure, stale embeddings, schema, or incomplete migration.

### Q114. What is retrieval fallback?

**Answer:** It uses lexical search, another index, cache, summary, or abstention when primary retrieval fails.

### Q115. What is graceful degradation for RAG?

**Answer:** Search continues with lower-quality retrieval/reranking or rules and returns an explicit limitation instead of a confident unsupported answer.

### Q116. What is a RAG circuit breaker?

**Answer:** It stops repeated calls to a failed retriever/model and routes to fallback or overload behavior.

### Q117. How do you monitor RAG in production?

**Answer:** Monitor document age, indexing lag, retrieval recall proxy, no-results, rerank score, context size, grounding, citation errors, latency, cost, feedback, and slices.

### Q118. What is document deletion in RAG?

**Answer:** Delete source, chunks, vectors, caches, summaries, traces as policy allows, and verify all indexes/replicas process the deletion.

### Q119. What is auditability in RAG?

**Answer:** Record query, document/version/chunk IDs, retrieval policy, model/prompt version, tool calls, and final citations with access-controlled retention.

---

## 8. Clear RAG Reference Architecture

### Q120. Draw the RAG architecture.

**Answer:**

```text
                              Trust and policy boundaries
┌──────────────┐          ┌────────────────────────────────┐
│ Authoring/API│──event──▶│ Document ingestion workers      │
└──────────────┘          │ quarantine → parser/OCR         │
                          │ normalize → ACL → chunk         │
                          │ embed → index                   │
                          └───────────────┬────────────────┘
                                          │
                          ┌───────────────▼────────────────┐
                          │ Sources of record + object/blob│
                          │ document store + audit         │
                          └───────────────┬────────────────┘
                                          │ metadata/events
┌──────────────┐          ┌───────────────▼────────────────┐
│ User/API     │─auth──▶ │ RAG API/gateway                 │
└──────────────┘          │ query rewrite/route             │
                          │ retrieve lexical + vector       │
                          │ authorization filter            │
                          │ rerank/compress                 │
                          │ context/citation assembly       │
                          └──────┬──────────────┬──────────┘
                                 │              │
                     ┌───────────▼───┐  ┌───────▼────────┐
                     │ lexical index │  │ vector index   │
                     │ + metadata    │  │ + metadata     │
                     └───────────────┘  └────────────────┘
                                 │
                          ┌──────▼──────────┐
                          │ LLM provider     │
                          │ grounded prompt  │
                          │ structured/cites │
                          └──────┬──────────┘
                                 │
                          ┌──────▼──────────┐
                          │ verifier        │
                          │ claim/citation  │
                          │ safety/abstain  │
                          └──────┬──────────┘
                                 │
                          ┌──────▼──────────┐
                          │ response/logs   │
                          │ cache/redaction │
                          │ feedback        │
                          └────────────────┘
```

### Q121. What are RAG component responsibilities?

**Answer:** Gateway enforces auth/rate/size. Ingest pipeline parses and retains provenance/ACL. Index stores independent searchable representations. Retriever performs authorization-aware candidate retrieval. Reranker scores precision. Generator synthesizes. Verifier checks claims/citations/safety. Observability records only policy-approved metadata.

### Q122. What does a production RAG data flow look like?

**Answer:** Source change → ingestion event → parser/OCR → validation/dedup → chunk + metadata → embedding → index version → switch/read test → query → ACL check → retrieval → rerank → prompt → generation → verify → response.

### Q123. How do you keep RAG indexes authoritative?

**Answer:** Treat source stores, not indexes, as truth. Version index generations, apply delete tombstones, monitor lag, and support rebuild/rollback.

### Q124. How do you deploy RAG incrementally?

**Answer:** Build shadow/new index version, validate recall/correctness, switch reads atomically, retain old index, and roll back on slice regressions.

---

## 9. Graph RAG Fundamentals

### Q125. What is Graph RAG?

**Answer:** Graph RAG combines knowledge graph entities/relationships with vector and/or text retrieval to answer multi-hop, structured, and global questions.

### Q126. What is a knowledge graph?

**Answer:** A knowledge graph contains entities, relationships, properties, provenance, and often types/ontology.

### Q127. What is an ontology?

**Answer:** An ontology defines entity types, relationship types, constraints, and hierarchy. It makes extraction/querying consistent.

### Q128. What is a triple?

**Answer:** A triple is `(subject, predicate, object)`, for example `(Alice, works_at, Contoso)`.

### Q129. What is entity extraction?

**Answer:** Entity extraction identifies people, organizations, locations, products, dates, or domain objects and maps text mentions to canonical entities.

### Q130. What is relation extraction?

**Answer:** Relation extraction identifies links such as employed_by, depends_on, located_in, or reported_by from text.

### Q131. What is entity resolution?

**Answer:** Entity resolution merges mentions that refer to the same entity and separates same-named different entities.

### Q132. What is coreference resolution?

**Answer:** Coreference resolution connects pronouns or shorthand references to entities.

### Q133. What is graph schema?

**Answer:** A graph schema specifies node/relationship labels, properties, cardinality, and constraints.

### Q134. What is property graph versus RDF?

**Answer:** Property graphs attach properties to nodes/edges and use systems such as Neo4j. RDF represents triples and schemas/ontologies with linked-data vocabularies/SPARQL.

### Q135. What is Graph RAG retrieval?

**Answer:** It finds seed entities/chunks, traverses relationships, executes graph queries, and collects evidence subgraphs.

### Q136. What is local Graph RAG?

**Answer:** Local Graph RAG answers entity/community-specific questions using neighbors, relationships, and associated documents.

### Q137. What is global Graph RAG?

**Answer:** Global Graph RAG answers corpus-level questions such as themes, dominant relationships, or executive summaries using communities and community reports.

### Q138. What is a community in Graph RAG?

**Answer:** A community is a dense graph cluster of entities detected with Louvain, Leiden, or another clustering algorithm.

### Q139. What is hierarchical Graph RAG?

**Answer:** It builds graph communities at multiple scales and uses summaries from fine to coarse levels.

### Q140. What is Graph RAG's main advantage?

**Answer:** It preserves relationships and supports multi-hop/global synthesis that plain chunk retrieval can miss.

### Q141. What is Graph RAG's main risk?

**Answer:** Extraction/relationship errors, entity duplication, stale graphs, wrong authority, complex operations, and expensive graph construction.

### Q142. Can Graph RAG replace vector RAG?

**Answer:** Usually no. Graph RAG complements vector retrieval. Exact lexical chunks, source passages, and document search remain important.

---

## 10. Graph Construction

### Q143. What are the Graph RAG indexing stages?

**Answer:** Parse documents → extract entities/relationships → resolve canonical entities → validate → add provenance/chunks/metadata → build communities/summaries → index graph and text.

### Q144. What is a graph index?

**Answer:** A graph index stores nodes, edges, properties, provenance, embedding representations, and community summaries.

### Q145. What is a text-to-graph pipeline?

**Answer:** It uses rules, LLMs, or NER/relation models to create graph elements from text.

### Q146. How do you control LLM graph extraction?

**Answer:** Provide ontology/schema, few-shot examples, grounded source spans, confidence, canonical IDs, deterministic JSON, validation, and separate extraction model/evaluator.

### Q147. What is graph extraction hallucination?

**Answer:** The extractor invents entities or relationships not supported by text.

### Q148. How do you ground graph edges?

**Answer:** Store document ID, chunk/span, extraction method, confidence, timestamp, and owner for every edge.

### Q149. What is graph confidence?

**Answer:** Confidence expresses extraction certainty or evidence strength. It should not be confused with truth probability.

### Q150. What is temporal graph modeling?

**Answer:** It stores valid-from/valid-to, observed-at, and source timestamps so old relationships do not overwrite current truth.

### Q151. What is bi-temporal graph data?

**Answer:** It separates fact time (when the relationship was true) from system time (when it was recorded). It supports historical replay.

### Q152. What is graph provenance?

**Answer:** Provenance records source evidence and transformation lineage for graph elements.

### Q153. What is graph lineage?

**Answer:** Lineage shows extraction model, prompts, source document versions, ontology, and graph build version.

### Q154. What is graph deduplication?

**Answer:** It merges duplicate nodes/edges by canonical identifiers and entity resolution rather than exact labels alone.

### Q155. What is contradiction handling in graph construction?

**Answer:** Preserve conflicting facts/provenance instead of silently overwriting; apply temporal/authority rules at query and generation.

### Q156. What is graph reconciliation?

**Answer:** Reconciliation merges incremental extractions into canonical entities and resolves new/expired relationships.

### Q157. What is community detection?

**Answer:** It finds densely connected groups of entities. Quality depends on graph completeness and community algorithm parameters.

### Q158. What is community summarization?

**Answer:** An LLM or deterministic process summarizes entities/relationships and key evidence for a community.

### Q159. What is a global answer map-reduce?

**Answer:** Generate partial community answers, then synthesize/reconcile them for a corpus-level response.

### Q160. What is graph path retrieval?

**Answer:** It finds and evaluates paths connecting entities. It is useful for multi-hop and relationship explanation.

---

## 11. Graph RAG Retrieval

### Q161. What is seed entity retrieval?

**Answer:** It identifies entities matching query terms or embeddings and starts graph expansion.

### Q162. What is k-hop traversal?

**Answer:** K-hop traversal collects nodes/edges within k relationships of seeds. Larger k grows exponentially and can introduce noise.

### Q163. What is relation-aware retrieval?

**Answer:** It retrieves only permitted/meaningful relationship types and directions rather than all neighbors.

### Q164. What is subgraph retrieval?

**Answer:** It returns a connected evidence subgraph relevant to the question and source constraints.

### Q165. What is path ranking?

**Answer:** Paths are ranked by relevance, length, relationship evidence, authority, and source confidence.

### Q166. What is graph traversal versus vector search?

**Answer:** Traversal follows relationships; vector search finds semantically similar text/entities. Combine both for terms plus relationships.

### Q167. What is text-to-Cypher?

**Answer:** A model translates natural language into a property-graph query. Generated queries require schema validation, parameterization, ACL, and limits.

### Q168. What is text-to-SPARQL?

**Answer:** Natural language translates to RDF/SPARQL. It requires ontology and query safety constraints.

### Q169. How do you prevent graph query injection?

**Answer:** Never concatenate model output into queries. Validate generated queries, use allowlisted fields, parameterize values, cap depth/rows/time, and filter tenant/ACL.

### Q170. What is graph summarization retrieval?

**Answer:** It retrieves community or entity summaries for broad context, then source chunks for claim-level support.

### Q171. What is drift in graph retrieval?

**Answer:** Graph topology, entities, relationship meanings, or community summaries changed compared with generated or evaluated queries.

### Q172. What is graph ACL?

**Answer:** Nodes/edges/chunks are authorized per tenant, document, role, or classification. ACL must propagate through traversal and generated context.

### Q173. How do you prevent traversal from bypassing ACL?

**Answer:** Apply authorization at seed search and every neighbor expansion. Never return a node with unauthorized provenance just because a neighboring node is allowed.

### Q174. What is graph re-ranking?

**Answer:** It scores entities, paths, subgraphs, or summaries using query relevance, evidence quality, freshness, and authority.

---

## 12. Graph RAG Evaluation

### Q175. How do you evaluate Graph RAG?

**Answer:** Evaluate extraction, resolution, graph completeness, query generation, traversal, subgraph precision/recall, final grounding, source fidelity, and global synthesis.

### Q176. What is graph extraction precision?

**Answer:** The fraction of extracted entities/relationships supported by source evidence.

### Q177. What is graph extraction recall?

**Answer:** The fraction of source-supported entities/relationships captured.

### Q178. What is entity resolution quality?

**Answer:** It measures correct merges and splits by entity benchmark and pairwise classification.

### Q179. What is graph answer relevance?

**Answer:** It measures whether the final answer addresses entity/relationship/global intent.

### Q180. What is path correctness?

**Answer:** Every graph edge in the explanation must exist, be authorized, support the stated relationship, and match temporal state.

### Q181. What is community summary quality?

**Answer:** It measures factual coverage, unsupported claims, duplication, readability, and source coverage.

### Q182. What is global Graph RAG recall?

**Answer:** Whether the answer covers enough relevant communities/entities compared with the complete corpus and benchmark.

### Q183. What is graph query correctness?

**Answer:** The generated Cypher/SPARQL query has valid syntax, correct schema, proper joins, expected filters, and bounded execution.

### Q184. What is graph hallucination?

**Answer:** A model states nonexistent nodes, edges, paths, or aggregates unsupported by graph/sources.

### Q185. How do you test temporal Graph RAG?

**Answer:** Query historical/future/changed facts and verify valid-time, observed-time, and superseding relationships.

### Q186. How do you test global Graph RAG?

**Answer:** Use corpus themes and compare answer coverage against community/member summaries and human references.

---

## 13. Graph RAG Architecture

### Q187. Give the Graph RAG reference architecture.

**Answer:**

```text
┌────────────────┐
│ Source systems │
│ docs/DB/APIs   │
└───────┬────────┘
        │ events/full refresh
┌───────▼────────────────────────────────────────────────┐
│ Ingestion and extraction                                │
│ parse → normalize → chunk → OCR/domain rules             │
│ NER + relation/LLM extraction → ontology mapping        │
│ entity resolution → validation → provenance             │
└───────┬──────────────────────────────┬─────────────────┘
        │                              │
┌───────▼────────────┐        ┌────────▼───────────────┐
│ Document store     │        │ Knowledge graph         │
│ chunks/vector index│        │ entities/edges/properties│
│ source spans/ACL   │        │ temporal/provenance/ACL │
└───────┬────────────┘        └────────┬────────────────┘
        │                              │
        └──────────┬───────────────────┘
                   │
        ┌──────────▼────────────────┐
        │ Query orchestrator         │
        │ rewrite/classify/route     │
        │ seed entity + vector search│
        │ graph traversal/text2query │
        │ ACL/tenant filter          │
        │ community/path retrieval   │
        │ subgraph/rank/compress     │
        └──────────┬────────────────┘
                   │
        ┌──────────▼────────────────┐
        │ Evidence and generation     │
        │ source chunks + graph facts │
        │ schema/claim prompt         │
        │ local or global synthesis   │
        │ citation/provenance         │
        └──────────┬────────────────┘
                   │
        ┌──────────▼────────────────┐
        │ Verification and delivery   │
        │ claim/edge/path validation  │
        │ contradiction/temporal check│
        │ safety/abstain              │
        │ cache/audit/feedback        │
        └────────────────────────────┘
```

### Q188. What are Graph RAG components?

**Answer:** Source ingestion, extraction, ontology, canonical entity resolution, provenance store, graph database, vector/document index, community/summarization service, query router, graph retriever, evidence composer, verifier, and API/UI.

### Q189. What does the Graph RAG query flow look like?

**Answer:** User query → rewrite/classify → find seed entities and relevant chunks → authorize → traverse/query graph/community summaries → collect source spans → rank/limit subgraph → compose evidence → generate → verify claims/paths/citations → respond.

### Q190. What does the Graph RAG indexing flow look like?

**Answer:** Source event → parse/chunk → extract entities/relationships → canonicalize/resolve → validate against ontology → attach provenance/ACL/time → upsert graph → rebuild vector/chunk index → detect communities → summarize → publish index version.

### Q191. How do you maintain Graph RAG freshness?

**Answer:** Incremental source/event ingestion, graph upserts, tombstones, temporal validity, index versions, community rebuild schedules, stale-summary detection, and end-to-end lag monitoring.

### How would you reindex Graph RAG at million-document scale?

**Answer:** Version the graph build together with its source snapshot, extraction/ontology version, vector index, and community summaries. For ordinary document changes, incrementally upsert affected chunks and graph facts, propagate deletes, and refresh summaries only for impacted communities. For a breaking schema, ontology, or extraction-model change, build a complete replacement from a consistent source snapshot in parallel, then replay source changes since that snapshot. Validate node/edge and chunk coverage, provenance, ACLs, representative traversal/retrieval quality, and freshness. Switch all related graph, vector, and summary reads to the same build version together; retain the old version for rollback. Avoid serving a mixture of graph edges and summaries from incompatible builds.

### Q192. How do you scale graph construction?

**Answer:** Plan capacity using the actual number of chunks, entities, edges, and update rate, not just document count. Decouple parsing, extraction, entity resolution, graph writes, vector indexing, and community summarization with durable queues. Process changed documents in batches, use stable IDs and idempotent upserts, cache reusable entity resolutions, and bulk-write graph data. Track per-stage backlog and failures so slow LLM extraction does not block all ingestion. Partitioning by tenant or domain can help isolate workloads, but shard only after benchmarks show it is needed because cross-shard entity resolution and graph traversal are costly.

### Q193. How do you scale graph querying?

**Answer:** Index canonical entity IDs and frequently filtered properties, enforce authorization before traversal, and bound depth, time, rows, and returned edges. Use query routing so straightforward lookup questions use lexical/vector RAG, while relationship and multi-hop questions invoke graph traversal. Rank and cap the resulting subgraph, retrieve its source passages, and precompute or incrementally refresh expensive community summaries. Benchmark representative high-degree and cross-domain queries; do not assume graph sharding will improve latency if queries routinely cross shards.

### Q194. What is a hybrid RAG plus Graph RAG architecture?

**Answer:** Use vector/lexical retrieval for evidence and candidate entities. Use graph traversal for relationships and multi-hop evidence. Combine ranked chunks and subgraph facts, with graph edges linked to source spans.

### Q195. When should Graph RAG be used?

**Answer:** Use it for entity networks, multi-hop relationships, hierarchy, community themes, structured comparisons, temporal links, and questions requiring relationship evidence.

### Q196. When should Graph RAG not be used?

**Answer:** Avoid it for simple document lookup, low-relationship content, small corpora, weak extraction data, immature ontology, or when vector RAG/hybrid search already meets quality within cost.

### Q197. What is a graph plus vector retrieval architecture alternative?

**Answer:** Store graph node/document/chunk IDs in a vector index. Retrieve text seeds, then traverse graph, while also retrieving direct document neighbors and source passages.

### Q198. What is Graph RAG's system of record?

**Answer:** Source documents and structured databases remain authoritative. Graph data is a derived index and must preserve provenance/version and be rebuildable.

---

## 14. Graph RAG Implementation Choices

### Q199. Which graph database should I choose?

**Answer:** Neo4j, Neptune, Cosmos DB Gremlin, PostgreSQL property models, and RDF stores differ in ecosystem, scale, query, multi-tenancy, and managed operations. Benchmark relationship depth and graph write patterns.

### Q200. When use Neo4j?

**Answer:** Cypher and native property graph fit complex traversals, entity resolution, and local Graph RAG. Managed security/scaling and embedding/integration still require architecture.

### Q201. What is a graph schema migration?

**Answer:** Updating labels, relationship types, properties, or ontology. It requires dual-write/read compatibility, backfill, and rollback.

### Q202. What is incremental graph update?

**Answer:** Process changed source, extract changed facts, upsert canonical entities/edges, expire relationships, and rebuild affected summaries/communities.

### Q203. What is graph snapshot deployment?

**Answer:** Build a complete graph snapshot/version and atomically publish it. It simplifies rollback and historical querying but can be expensive.

### Q204. What is graph edge invalidation?

**Answer:** Mark edges obsolete with valid-to/system timestamps or delete with tombstones. Do not silently remove provenance.

### Q205. What is a graph cache?

**Answer:** Cache seed entities, subgraphs, community summaries, or Cypher results. Key by tenant, graph version, ACL, query, and freshness.

### Q206. What is graph cache poisoning?

**Answer:** Unauthorized or stale graph evidence enters cache. Include graph/ACl/source versions and validate user scope.

### Q207. What is graph data governance?

**Answer:** Ownership, ontology, lineage, source authority, freshness, privacy, access, retention, quality, and incident response for graph data.

### Q208. What is graph explainability?

**Answer:** Explanation shows why entities/edges/paths contribute to an answer with source spans and provenance. It does not establish truth or causality alone.

---

## 15. Advanced Graph RAG

### Q209. What is a temporal Graph RAG query?

**Answer:** It filters facts by relationship validity and source observation time, for example "who was CEO in 2022?"

### Q210. What is a bitemporal graph query?

**Answer:** It separates fact-time and ingestion-time: "what did we record on date X about fact Y?"

### Q211. What is hierarchical graph retrieval?

**Answer:** Retrieve community summaries at a high level, narrow to relevant communities/entities, and fetch source spans for the final answer.

### Q212. What is a graph community report?

**Answer:** A summary of entities, relationships, and documents in a graph community. It supports global themes and must retain evidence.

### Q213. What is GraphRAG vs Graph RAG?

**Answer:** "GraphRAG" is often used for Microsoft-style graph/community indexing, while Graph RAG broadly includes property graphs, text-to-query, graph traversal, or hybrid retrieval. Evaluate implementation, not naming.

### Q214. What is graph neural retrieval?

**Answer:** GNNs learn node/edge representations or ranking patterns. It can improve ranking but adds training, scalability, and explainability complexity.

### Q215. What is knowledge graph completion?

**Answer:** Inferring missing edges from existing graph patterns. It is probabilistic and requires confidence/provenance and human or system validation.

### Q216. What is graph embedding?

**Answer:** It creates vectors for nodes/graphs capturing topology and properties. They can seed retrieval or rank entities but should not replace source evidence.

### Q217. What is heterogeneous graph?

**Answer:** A graph with multiple node/edge types, such as people, products, incidents, and documents.

### Q218. What is hypergraph?

**Answer:** An edge connects more than two nodes. It can represent a contract involving several entities but requires specialized modeling/query.

### Q219. What is graph partitioning?

**Answer:** Splitting graph storage/computation across shards. Cross-partition traversals add latency and consistency challenges.

### Q220. What is graph sharding?

**Answer:** Sharding distributes graph nodes/edges across stores. It requires routing and may increase cross-shard traversal cost.

### Q221. What is graph consistency?

**Answer:** Nodes/edges/index/summaries reflect the same committed source state within defined freshness. Eventual consistency requires stale behavior rules.

### Q222. What is graph lineage at query time?

**Answer:** Query output includes graph build version, source IDs, extracted edge provenance, community version, and model/prompt versions.

---

## 16. Production and Senior Scenarios

### Q223. Design enterprise RAG for 10 million documents.

**Answer:** Start by converting document count into expected chunk count, vector dimensions/storage, query rate, update rate, tenant boundaries, and freshness/latency SLOs. Keep source files and normalized chunks in durable storage, then decouple parsing, batched embedding, and index writes with queues and backpressure. Use a managed or distributed hybrid search index with metadata/ACL filtering and incremental upserts/deletes; partition by tenant or workload where useful, and shard only when capacity or benchmark data requires it. At query time, retrieve a bounded candidate set, rerank only the strongest candidates, cache only safe and fresh results, and apply per-tenant limits. Version indexes for backfills and rollback, and monitor ingestion lag, recall, p95/p99 latency, availability, and cost. Size from load tests and measured chunk distribution rather than assuming one index or shard layout fits all.

Start with chunking/metadata benchmark and 95/99 latency/cost targets. Evaluate exact identifiers and natural language separately.

### Q224. Design RAG for highly regulated documents.

**Answer:** Strict tenant/role/record-level ACL, private endpoints, encryption, field-level privacy, source retention, immutable audit, no cross-tenant caches, human approval, explicit citations, and regional isolation.

### Q225. Design RAG for low-latency customer support.

**Answer:** Cache normalized queries/document summaries, hybrid retrieve top 100, rerank top 10, small context, streaming, provider fallback, and p95 latency budget. Add no-answer/agent escalation.

### Q226. Design RAG for noisy PDFs.

**Answer:** OCR confidence gates, layout/table parser, structure-aware chunks, page/section metadata, table-specific indexing, source-span citations, and human correction workflow.

### Q227. Design Graph RAG for a pharmaceutical knowledge base.

**Answer:** Ontology for compounds, targets, trials, studies, outcomes, and authorities. Preserve provenance/evidence quality/temporal trial data and citation to source sections.

Use local traversal for mechanistic questions and global communities for portfolio trends. Human/clinical review is mandatory for decisions.

### Q228. Design Graph RAG for incident management.

**Answer:** Entities: incidents, services, deploys, teams, alerts, fixes, and root causes. Extract relationships with timestamps, ACL, source evidence, and supersession.

Support local root-cause paths and global recurring-theme communities. Use graph plus vector retrieval and do not infer causality from correlation alone.

### Q229. Design Graph RAG for contracts.

**Answer:** Entity types parties, clauses, obligations, dates, products, jurisdictions, and amendments. Preserve temporal validity, sections, authority, and contradictions.

Use graph traversal for obligations/dependencies and vector retrieval for exact clauses. Human/legal review remains required.

### Q230. How do you migrate vector RAG to Graph RAG?

**Answer:** Keep vector/text RAG as baseline. Build Graph RAG offline, evaluate entity/relationship quality and specific multi-hop cases. Add a hybrid router and shadow the graph answer. Expand only where measured lift exceeds cost/operational risk.

### Q231. How do you choose RAG versus Graph RAG?

**Answer:** Start with RAG unless relationship and multi-hop questions are measured and recurrent. Compare hit/retrieval quality, answer correctness, latency, indexing cost, extraction quality, and governance.

Graph RAG is justified by measurable relationship/use-case lift, not graph novelty.

### Q232. How do you detect stale RAG content?

**Answer:** Track source modification, index version, document age, link/deletion events, cache TTL, feedback, and source authority. Flag contradictions and unknown freshness.

### Q233. How do you handle conflicting RAG sources?

**Answer:** Preserve conflicts, rank by authority/time, explain disagreement, and abstain/route to human for safety-critical decisions.

### Q234. How do you roll back RAG?

**Answer:** Pin prior prompt/model/index/embedding/reranker versions, switch atomically, retain old index/cache invalidation, and verify no source/metadata migration compatibility issue.

### Q235. How do you roll back Graph RAG?

**Answer:** Roll back graph snapshot, community summaries, extraction/ontology version, text index, prompt/model, and caches together or with a compatible baseline.

### Q236. How do you handle a RAG retrieval outage?

**Answer:** Circuit break, lexical fallback, cached evidence only if authorized/fresh, smaller model/rules, or explicit no-answer. Never fail open with stale/cross-tenant content.

### Q237. How do you handle graph database outage?

**Answer:** Route entity-independent queries to vector RAG, serve precomputed summaries if current, disable graph traversal, and return degraded status.

### Q238. How do you prevent RAG cost explosion?

**Answer:** Budget retrieval/reranking/context/tool calls, cache, route simple questions, batch ingestion, compress evidence, cap top-k and output, tenant quotas, and model routing.

### Q239. How do you prevent Graph RAG extraction cost explosion?

**Answer:** Batch documents, cache canonical entities, extract only changed text, use domain/rule extraction first, route difficult spans to LLM, cap entities/edges, and sample high-cost rerun.

### Q240. How do you debug poor RAG quality?

**Answer:** Inspect query, rewrite, filter, candidate IDs/scores, rerank, context, model output, citations, and source. Test whether failure is retrieval, evidence sufficiency, context assembly, or generation.

### Q241. How do you debug poor Graph RAG quality?

**Answer:** Trace seed entities, extraction validity, canonicalization, ontology, graph query/traversal, subgraph, community, evidence source, and final verifier. Identify whether extraction or retrieval is the weak stage.

---

## 17. RAG Interview Coding and Design Answers

### Q242. Implement a basic RAG API flow in Python.

**Answer:**

```python
async def rag_answer(query: str, tenant_id: str):
    query_embedding = await embedder.embed(query)
    chunks = await vector_store.search(
        query_embedding,
        tenant_id=tenant_id,
        top_k=20,
    )
    chunks = await reranker.rerank(query, chunks, top_k=5)
    context = assemble_context(chunks, max_tokens=4000)
    response = await llm.generate(
        system=EVIDENCE_ONLY_PROMPT,
        human={"question": query, "context": context},
    )
    return await verifier.verify(response, chunks)
```

The real service also validates auth, traces, retries, citations, cache, and prompt/context budgets.

### Q243. How do you implement chunk metadata?

**Answer:**

```python
{
    "document_id": "doc-123",
    "chunk_id": "doc-123-c004",
    "tenant_id": "tenant-a",
    "source": "contract.pdf",
    "page": 12,
    "section": "Indemnity",
    "valid_from": "2026-01-01",
    "document_version": "sha256:...",
    "acl": ["group-contracts"],
}
```

The vector store must enforce/filter and index trusted fields.

### Q244. How do you implement retrieval and rerank?

**Answer:** Retrieve 50-100 hybrid candidates, merge/deduplicate, apply ACL/time/authority filters, rerank to 5-10 passages, and enforce final context/token budget.

### Q245. How do you implement Graph RAG extraction output?

**Answer:** Use validated Pydantic output for nodes/edges, source span, type, confidence, and temporal fields. Reject unsupported entity/relationship types and schema violations.

### Q246. How do you implement text-to-Cypher safely?

**Answer:** Generate against a fixed schema, parameterize values, run read-only, validate syntax/types, limit depth/rows/time, enforce tenant labels/ACL, and translate/explain failure safely.

### Q247. How do you implement subgraph context assembly?

**Answer:** Rank nodes/edges/paths by query relevance and evidence authority, add source chunks, deduplicate facts, bound depth/edge count, and format graph facts plus provenance.

---

## 18. Rapid Interview Review

- **RAG:** retrieve evidence, then generate.
- **Graph RAG:** retrieve and synthesize entity/relationship evidence.
- **Vector search:** semantic similarity.
- **Lexical search:** exact terms/BM25.
- **Hybrid:** dense + sparse.
- **Reranking:** stronger candidate precision.
- **Chunk:** searchable unit.
- **Parent-child:** precise search, complete context.
- **NDCG:** ranked relevance.
- **Hit rate:** relevant result in top k.
- **Groundedness:** claims supported by evidence.
- **Citation fidelity:** source actually supports citation.
- **Abstention:** safe when evidence is insufficient.
- **Prompt injection:** retrieved text changes model behavior.
- **ACL:** authorization at query, retrieval, traversal, and response.
- **Index version:** atomic rebuild/rollback.
- **Freshness:** source/index lag.
- **Graph triple:** subject-predicate-object.
- **Entity resolution:** identify canonical entities.
- **Community:** dense graph cluster.
- **K-hop:** bounded relationship traversal.
- **Text-to-Cypher/SPARQL:** constrained graph query generation.
- **Graph provenance:** source span for graph fact.
- **Temporal graph:** fact validity and observation time.
- **Global Graph RAG:** community-level corpus questions.
- **Local Graph RAG:** entity-neighborhood questions.
- **Hybrid architecture:** vector/lexical chunks plus graph relationships.
- **Choose Graph RAG:** measurable multi-hop/relationship value.