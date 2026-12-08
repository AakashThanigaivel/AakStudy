# RAG and Graph RAG Architecture — Hybrid + Graph Pipeline Blueprint

> Purpose: learn and explain a production-style RAG architecture end to end: OCR/layout ingestion, chunking, metadata filtering, hybrid search (FAISS + BM25), Graph RAG (Neo4j), cross-encoder reranking, and grounded LLM generation.

---

## 1. Architecture Overview

```text
Scanned PDFs / contracts
  -> Layout-aware OCR (Docling / Unstructured / PaddleOCR)
  -> Structural chunking + overlap (chunk_id + metadata)
  -> Dual indexing
       -> FAISS   (dense embeddings, bge-large-en-v1.5, 1024-dim)
       -> BM25    (sparse keywords)
       -> Neo4j   (Entity, Chunk nodes, MENTIONED_IN / RELATED_TO edges)

User query (+ metadata filters)
  -> Metadata pre-filter (valid chunk ids)
  -> Dense search (FAISS) + Sparse search (BM25)
  -> Reciprocal Rank Fusion (RRF)
  -> Cross-encoder rerank (bge-reranker-large) -> top 3 chunks
  -> Graph traversal (Neo4j, 1-2 hops) -> triples
  -> Grounded prompt (graph facts + excerpts + citations)
  -> LLM answer
```

| Stage | Component | Why it exists |
| :--- | :--- | :--- |
| Ingestion | Layout-aware OCR | Keeps tables, headers, and page numbers intact |
| Chunking | Structural + 10–15% overlap | Avoids cutting sentences; every chunk is traceable |
| Dense index | FAISS `IndexFlatIP` on normalized vectors | Cosine similarity for semantic meaning |
| Sparse index | BM25 | Exact keywords, error codes, SKUs |
| Graph index | Neo4j | Multi-hop questions across documents |
| Filtering | Metadata pre-filter | Year, doc type, access roles before similarity math |
| Fusion | RRF | Merges rankings with different score scales |
| Reranking | Cross-encoder | Accurate query + chunk scoring on a small candidate set |
| Generation | LLM with strict grounding | Answers only from context, with page citations |

---

## 2. Configuration and Models

```python
import json
import uuid
from typing import Any, Dict, List, Optional

import faiss
import numpy as np
from neo4j import GraphDatabase
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder, SentenceTransformer

EMBED_MODEL_NAME = "BAAI/bge-large-en-v1.5"    # 1024-dim dense embeddings
RERANK_MODEL_NAME = "BAAI/bge-reranker-large"  # cross-encoder for precision

embedder = SentenceTransformer(EMBED_MODEL_NAME)
reranker = CrossEncoder(RERANK_MODEL_NAME)


# Mock LLM call (replace with OpenAI / Gemini / Ollama SDK in production)
def call_llm(prompt: str, json_mode: bool = False) -> str:
    if json_mode:
        return json.dumps({
            "entities": [{"name": "Acme Corp", "type": "Organization"}],
            "relations": [],
        })
    return "Synthesized grounded response based on retrieved vector and graph context."
```

### 2.1 Library and Model Map

Use this table as a quick implementation checklist. The models listed are common production choices; select and benchmark them for the document language, domain, latency, and cost constraints.

| RAG step | Libraries | Example models / engines | Interview-ready role |
| :--- | :--- | :--- | :--- |
| OCR and layout extraction | Docling, Unstructured, PaddleOCR, Tesseract OCR, OCRmyPDF, PyMuPDF / PDFium | Docling with table recognition, PaddleOCR / PP-Structure, Tesseract 4/5, Azure Document Intelligence, AWS Textract | Convert scanned PDFs and images into page-aware text while preserving headings, tables, reading order, and coordinates |
| Chunking | LangChain text splitters, LlamaIndex `SentenceSplitter`, `semantic_chunkers`, spaCy / NLTK sentence segmentation | Structural splitting by heading or sentence; optional semantic splitters based on `bge-large-en-v1.5` or `text-embedding-3-large` | Split on sections or sentences, retain 10–15% overlap, and attach `chunk_id`, source, page, type, and access metadata |
| Embeddings | `sentence-transformers`, Hugging Face Transformers, OpenAI, Cohere, Google Vertex AI | `BAAI/bge-large-en-v1.5` (1024-dim), `intfloat/e5-large-v2`, `sentence-transformers/all-MiniLM-L6-v2`, `text-embedding-3-large` | Convert document chunks and queries into dense vectors using the **same embedding model and embedding instruction style** |
| Semantic search | FAISS, Qdrant, Milvus, pgvector, Pinecone, Weaviate | `IndexFlatIP` / HNSW on normalized FAISS vectors; cosine or inner product | Retrieve candidates by vector similarity; use ANN indexes for larger corpora and exact search for smaller corpora |
| Reranking | `sentence-transformers` `CrossEncoder`, FlagEmbedding, Jina Reranker, Cohere Rerank | `BAAI/bge-reranker-large`, `BAAI/bge-reranker-v2-m3`, `jina-reranker-v2-base-multilingual`, `cohere-rerank-v3.5` | Jointly score each `(query, chunk)` pair, usually over the top 10–15 candidates, and return the most precise chunks |

For this blueprint, the concrete defaults are:

- **OCR:** Docling, Unstructured, or PaddleOCR in production.
- **Chunking:** structural splitting plus 10–15% overlap.
- **Embedding:** `BAAI/bge-large-en-v1.5` through `sentence-transformers`.
- **Semantic search:** FAISS `IndexFlatIP` with normalized vectors; replace with a managed/vector-native store for scale.
- **Reranking:** `BAAI/bge-reranker-large` through `sentence-transformers.CrossEncoder`.

---

## 3. OCR and Layout-Aware Ingestion

Naive text extractors scramble tables and multi-column layouts. A layout-aware parser detects headers and paragraphs, converts tables to Markdown, and keeps metadata such as page number and document type.

**Libraries and models**

- **Docling:** a document-conversion framework that provides layout-aware PDF parsing and can coordinate OCR engines.
- **PaddleOCR / PP-Structure:** OCR plus layout and table extraction for scanned pages.
- **Tesseract OCR:** a practical OCR engine for text extraction; pair it with PDF/layout libraries when reading order or tables matter.
- **Unstructured.io:** partitions PDF, Word, HTML, and image documents into typed elements such as titles, tables, and narrative text.
- **Azure Document Intelligence / AWS Textract:** managed alternatives when hosted extraction, forms, and invoices are required.

```python
def extract_text_with_ocr(file_path: str) -> List[Dict[str, Any]]:
    """
    In production: use Docling, Unstructured.io, or PaddleOCR.
    Preserves page numbers, headers, and converts tables to Markdown.
    """
    return [
        {
            "text": (
                "# Master Services Agreement\nAcme Corp signed a cloud"
                " infrastructure contract with BetaTech on 2025-03-15."
            ),
            "metadata": {"source": file_path, "page": 1, "doc_type": "contract", "year": 2025},
        },
        {
            "text": (
                "## SLA & Penalties\nBetaTech guarantees 99.99% uptime. Error"
                " code ERR-504 incurs a 10% monthly credit."
            ),
            "metadata": {"source": file_path, "page": 2, "doc_type": "contract", "year": 2025},
        },
    ]
```

---

## 4. Chunking Strategy (Structural + Overlap)

Split while preserving section boundaries, with 10–15% overlap. Attach a unique `chunk_id` and the page metadata so any answer can be traced to its exact page.

**Libraries and models**

- **Fixed or structural:** LangChain `RecursiveCharacterTextSplitter`, LlamaIndex `SentenceSplitter`, or a custom heading-aware splitter.
- **Semantic:** LangChain `SemanticChunker` or `semantic_chunkers` with an embedding model such as `BAAI/bge-large-en-v1.5`.
- **Sentence boundaries:** spaCy or NLTK sentence segmentation can improve splits for long narrative text.
- **No chunking model is mandatory:** fixed character/token and structural chunking are usually the baseline. Semantic chunking increases preprocessing cost and should be benchmarked against simpler methods.

```python
def chunk_documents(
    pages: List[Dict[str, Any]], chunk_size: int = 400, overlap: int = 50
) -> List[Dict[str, Any]]:
    chunks = []
    for page in pages:
        words = page["text"].split()
        for i in range(0, len(words), chunk_size - overlap):
            chunks.append({
                "chunk_id": str(uuid.uuid4()),
                "text": " ".join(words[i : i + chunk_size]),
                "metadata": page["metadata"],
            })
    return chunks
```

---

## 5. Dual Indexing Engine (FAISS + BM25 + Neo4j)

Vector RAG finds local semantic similarity but fails at multi-hop questions across documents. The same chunks are therefore indexed into two stores:

- **FAISS** holds dense embeddings for fast similarity search.
- **Neo4j** holds extracted entities and relationships. Each entity links to a `:Chunk` node carrying the `chunk_id`, which bridges the knowledge graph back to the raw text.

**Embedding library and model**

- Use `sentence-transformers.SentenceTransformer` for the Hugging Face model path in this example.
- `BAAI/bge-large-en-v1.5` is the dense embedding model used below. It produces 1024-dimensional vectors.
- Encode documents once during ingestion and queries at search time with the same model, normalization settings, pooling behavior, and (where applicable) query/document instruction prefixes.
- Other common embedding choices are `intfloat/e5-large-v2`, `sentence-transformers/all-MiniLM-L6-v2`, and OpenAI, Cohere, or Vertex embedding APIs.

```python
class HybridGraphStore:
    def __init__(self, neo4j_uri: str, neo4j_user: str, neo4j_pass: str):
        self.chunks: List[Dict[str, Any]] = []
        self.dimension = embedder.get_sentence_embedding_dimension()

        # Inner product on normalized vectors = cosine similarity
        self.faiss_index = faiss.IndexFlatIP(self.dimension)
        self.bm25: Optional[BM25Okapi] = None

        try:
            self.driver = GraphDatabase.driver(neo4j_uri, auth=(neo4j_user, neo4j_pass))
        except Exception:
            self.driver = None  # allows vector-only local tests

    def ingest(self, chunks: List[Dict[str, Any]]):
        self.chunks.extend(chunks)
        texts = [c["text"] for c in chunks]

        # A. Dense vector indexing (FAISS)
        embeddings = embedder.encode(texts, normalize_embeddings=True)
        self.faiss_index.add(np.array(embeddings, dtype="float32"))

        # B. Sparse keyword indexing (BM25)
        self.bm25 = BM25Okapi([doc.lower().split() for doc in texts])

        # C. Knowledge graph extraction and ingestion (Neo4j)
        if self.driver:
            for chunk in chunks:
                self._extract_and_store_graph(chunk)

    def _extract_and_store_graph(self, chunk: Dict[str, Any]):
        prompt = f"""
        Extract entities and relationships as JSON from this text:
        {chunk['text']}
        Format: {{"entities": [{{"name": "...", "type": "..."}}], "relations": [{{"source": "...", "target": "...", "type": "..."}}]}}
        """
        graph_data = json.loads(call_llm(prompt, json_mode=True))

        with self.driver.session() as session:
            # Chunk node bridges graph -> vector text
            session.run(
                "MERGE (c:Chunk {id: $cid}) SET c.text = $text",
                cid=chunk["chunk_id"], text=chunk["text"],
            )
            for ent in graph_data.get("entities", []):
                session.run(
                    """
                    MERGE (e:Entity {name: $name})
                    SET e.type = $type
                    WITH e
                    MATCH (c:Chunk {id: $cid})
                    MERGE (e)-[:MENTIONED_IN]->(c)
                    """,
                    name=ent["name"], type=ent["type"], cid=chunk["chunk_id"],
                )
            for rel in graph_data.get("relations", []):
                session.run(
                    """
                    MERGE (a:Entity {name: $src})
                    MERGE (b:Entity {name: $tgt})
                    MERGE (a)-[:RELATED_TO {type: $rtype}]->(b)
                    """,
                    src=rel["source"], tgt=rel["target"], rtype=rel["type"],
                )
```

---

## 6. Metadata Filtering, Hybrid Search (RRF), and Graph Traversal

Metadata is applied before the expensive similarity step (for example `year: 2025` or user access roles). FAISS is a pure vector library without native JSON filtering, so valid chunk ids are computed first and the results are restricted to that subset.

Hybrid search pairs dense retrieval (meaning) with BM25 (exact tokens such as `ERR-504`). Their score scales differ, so the two ranked lists are merged with **Reciprocal Rank Fusion**: `score(d) = Σ 1 / (k + rank(d))`, with `k = 60`.

**Semantic search library and models**

- **Dense retrieval:** `faiss.IndexFlatIP` performs exact inner-product search; with normalized embeddings, inner product equals cosine similarity.
- **Sparse retrieval:** `rank_bm25.BM25Okapi` performs lexical search. Elasticsearch/OpenSearch are managed alternatives for keyword search at scale.
- **Vector databases:** Qdrant, Milvus, pgvector, Pinecone, and Weaviate can replace FAISS when native metadata filtering, persistence, distributed retrieval, or real-time updates are required.
- **ANN alternative:** FAISS HNSW or IVF indexes trade a small amount of recall for lower search latency on large corpora.

```python
    def _matches_filter(self, chunk: Dict[str, Any], filters: Optional[Dict[str, Any]]) -> bool:
        if not filters:
            return True
        return all(chunk["metadata"].get(k) == v for k, v in filters.items())

    def hybrid_retrieve(
        self, query: str, filters: Optional[Dict[str, Any]] = None, top_k: int = 5
    ) -> List[Dict[str, Any]]:
        # 1. Pre-filter valid chunk indices by metadata
        valid_indices = {
            idx for idx, c in enumerate(self.chunks) if self._matches_filter(c, filters)
        }
        if not valid_indices:
            return []

        # 2. Dense search (FAISS)
        q_emb = embedder.encode([query], normalize_embeddings=True).astype("float32")
        _, indices = self.faiss_index.search(q_emb, len(self.chunks))
        dense_ranked = [i for i in indices[0] if i != -1 and i in valid_indices]

        # 3. Sparse search (BM25)
        bm25_scores = self.bm25.get_scores(query.lower().split())
        sparse_ranked = sorted(valid_indices, key=lambda i: bm25_scores[i], reverse=True)

        # 4. Reciprocal Rank Fusion
        rrf_scores: Dict[int, float] = {}
        k_rrf = 60
        for ranked in (dense_ranked, sparse_ranked):
            for rank, idx in enumerate(ranked):
                rrf_scores[idx] = rrf_scores.get(idx, 0.0) + 1.0 / (k_rrf + rank + 1)

        top = sorted(rrf_scores, key=rrf_scores.get, reverse=True)[: top_k * 2]
        return [self.chunks[i] for i in top]

    def graph_retrieve(self, query: str) -> List[str]:
        """Query Neo4j for relationships of entities mentioned in the query."""
        if not self.driver:
            return []
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (e:Entity)-[r]->(neighbor)
                WHERE toLower($query) CONTAINS toLower(e.name)
                RETURN e.name + ' -[' + type(r) + ']-> ' + coalesce(neighbor.name, neighbor.id) AS triple
                LIMIT 10
                """,
                query=query,
            )
            return [record["triple"] for record in result]
```

---

## 7. Cross-Encoder Reranking and Generation

Bi-encoders (FAISS) embed query and document separately: fast over millions of chunks but coarse. A cross-encoder scores query and chunk together, which is accurate but too slow for the whole corpus, so it only reranks the top 10–15 hybrid candidates. The top 3 chunks plus the Neo4j triples go to the LLM with strict grounding instructions.

**Reranking library and models**

- **Library:** `sentence-transformers.CrossEncoder` provides the simple `(query, document)` pair-scoring API used below.
- **Default model:** `BAAI/bge-reranker-large` is an English cross-encoder optimized for relevance scoring.
- **Other choices:** `BAAI/bge-reranker-v2-m3` for multilingual retrieval, `jina-reranker-v2-base-multilingual` for multilingual or domain-tuned pipelines, or hosted Cohere Rerank.
- **When to use it:** rerank only a shortlist of 10–15 hybrid candidates, then keep 3–5 results for generation. This improves precision without reranking the entire document collection.

```python
    def answer_query(self, query: str, filters: Optional[Dict[str, Any]] = None) -> str:
        # A. Candidates from hybrid search and the knowledge graph
        vector_candidates = self.hybrid_retrieve(query, filters=filters, top_k=5)
        graph_facts = self.graph_retrieve(query)

        # B. Rerank text chunks with the cross-encoder
        top_chunks = []
        if vector_candidates:
            pairs = [[query, c["text"]] for c in vector_candidates]
            scores = reranker.predict(pairs)
            ranked = sorted(zip(vector_candidates, scores), key=lambda x: x[1], reverse=True)
            top_chunks = [c for c, _ in ranked[:3]]

        # C. Grounded prompt
        context_text = "\n\n".join(
            f"[Source: {c['metadata']['source']}, Page {c['metadata']['page']}] {c['text']}"
            for c in top_chunks
        )
        graph_text = "\n".join(graph_facts) if graph_facts else "No graph triples matched."
        final_prompt = f"""
        Answer the user's question using ONLY the provided context. Cite page numbers.
        --- KNOWLEDGE GRAPH FACTS ---
        {graph_text}
        --- DOCUMENT EXCERPTS ---
        {context_text}
        Question: {query}
        """
        return call_llm(final_prompt)
```

### Execution example

```python
if __name__ == "__main__":
    raw_pages = extract_text_with_ocr("contract_2025.pdf")
    chunks = chunk_documents(raw_pages)
    rag = HybridGraphStore("bolt://localhost:7687", "neo4j", "password")
    rag.ingest(chunks)
    response = rag.answer_query(
        query="What is the penalty for ERR-504 in the Acme Corp contract?",
        filters={"doc_type": "contract", "year": 2025},
    )
    print(response)
```

---

## 8. How to Explain This in an Interview

When asked *"Walk me through how you would design a RAG system for complex unstructured documents,"* answer in six stages and explain why each piece exists.

### Stage 1: Ingestion and layout-aware OCR

**What to say:** "Unstructured documents like scanned PDFs or contracts fail with naive text extractors because tables and multi-column layouts get scrambled. I start with a layout-aware OCR pipeline, such as Docling or PaddleOCR, to detect headers and paragraphs and convert tables into Markdown while preserving metadata like page numbers and document types."

### Stage 2: Chunking strategy

**What to say:** "Instead of arbitrary fixed-size splitting that cuts sentences in half, I use structural or semantic chunking with 10–15% overlap. Every chunk gets a unique `chunk_id` and rich metadata tags so we can trace answers back to the exact page."

### Stage 3: Dual storage (FAISS + Neo4j)

**What to say:** "Standard vector RAG is great for local semantic similarity, but it fails at multi-hop questions across documents. So I index into two stores at once. FAISS stores dense embeddings for fast similarity search. Neo4j stores extracted entities and relationships, and I link each entity node to a `:Chunk` node containing the `chunk_id`, which bridges the knowledge graph directly to the raw text."

### Stage 4: Metadata filtering

**What to say:** "Before doing expensive similarity math, I apply metadata pre-filtering, for example `year: 2025` or user access roles. FAISS is a pure vector library without native JSON filtering, so I filter the valid document IDs first and restrict the search to that subset."

### Stage 5: Hybrid search (dense + sparse + RRF)

**What to say:** "Pure semantic search struggles with exact keywords, error codes like `ERR-504`, or product SKUs. So I run hybrid search: dense retrieval via FAISS for conceptual meaning, paired with BM25 keyword retrieval. Since their score scales differ, I merge both ranked lists using Reciprocal Rank Fusion."

### Stage 6: Cross-encoder reranking and generation

**What to say:** "Bi-encoders encode query and document separately, which is fast for searching millions of chunks but loses fine-grained context. So I take the top 10–15 candidates from hybrid search and pass them through a cross-encoder reranker such as BGE-Reranker, which scores query and document together. Finally, I feed the top 3 reranked chunks plus the Neo4j graph triples into the LLM with strict grounding instructions."

---

## 9. Cheat Sheet for Follow-Up Questions

| If the interviewer asks... | Your crisp answer |
| :--- | :--- |
| Why use both bi-encoder and cross-encoder? | Bi-encoders pre-compute vectors for speed (retrieval). Cross-encoders read query and chunk together for high accuracy (reranking), which is too slow to run on the whole database. |
| When would you replace FAISS? | FAISS is an in-memory library. For distributed scaling, real-time deletions, and native metadata pre-filtering out of the box, I would migrate to Qdrant, Milvus, or Pinecone. |
| What is the biggest risk in Graph RAG? | Entity duplication (for example "IBM" vs "International Business Machines") and LLM extraction cost. I mitigate it with entity resolution before writing to Neo4j and smaller fine-tuned models for extraction. |
