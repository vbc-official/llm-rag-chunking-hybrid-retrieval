---
name: llm-rag-chunking-hybrid-retrieval
description: >-
  Use when: Building a knowledge assistant over technical docs, policies, tickets, or product catalogs where exact keywords and semantic meaning both matter. Architects production Retrieval-Augmented Generation pipelines combining structure-aware chunking, dense vector search, sparse BM25 lexical retrieval, reciprocal rank fusion, and cross-encoder reranking. Produces: Structure-aware ingestion and chunking pipeline with contextual headers. | Kích hoạt khi cần: RAG lai Vector + BM25: Chia đoạn, xếp hạng lại và trích dẫn - Thiết kế pipeline RAG production kết hợp chia đoạn theo cấu trúc, tìm kiếm vector dày đặc, truy xuất từ khóa BM25, hợp nhất RRF và xếp hạng lại bằng cross-encoder..
---

# Hybrid Vector + BM25 RAG Chunking, Reranking, and Citations (RAG lai Vector + BM25: Chia đoạn, xếp hạng lại và trích dẫn)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** AI, LLM & Agent Engineering | **Repository:** `vbc-official/llm-rag-chunking-hybrid-retrieval`
> **VI Summary:** Thiết kế pipeline RAG production kết hợp chia đoạn theo cấu trúc, tìm kiếm vector dày đặc, truy xuất từ khóa BM25, hợp nhất RRF và xếp hạng lại bằng cross-encoder.

## 1. When to Use / Khi nào kích hoạt
- Building a knowledge assistant over technical docs, policies, tickets, or product catalogs where exact keywords and semantic meaning both matter.
- Fixing a naive vector-only RAG pipeline that misses exact error codes, SKUs, acronyms, or clause numbers.
- Adding verifiable chunk-level citations to grounded LLM answers.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Chunk by document structure (headings, sections, paragraphs) before falling back to token-count splitting.
- Pair dense embeddings with sparse BM25/SPLADE lexical search so exact identifiers and semantic paraphrases are both recalled.
- Retrieve broadly (high recall in stage 1) and rerank narrowly (high precision in stage 2) before prompt assembly.
- Propagate immutable document and section metadata through every stage to enable ACL filtering and exact citations.

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **Corpus Profile** | Document formats (Markdown, HTML, PDF, code), average length, update frequency, and language. |
| **Access Control Requirements** | Tenant IDs, role permissions, or document visibility tags required at query time. |
| **Query Workload** | Expected query types (factoid, multi-hop synthesis, exact ID lookup) and latency SLA. |
| **Infrastructure Stack** | Vector/hybrid index engine, embedding model, and reranker endpoint or local model. |

## 4. Step-by-Step Workflow / Quy trình thực hiện
### Step 1: Parse and Structure-Chunk Documents
  - Split documents along semantic boundaries (headings, tables, code blocks) targeting 300 to 600 tokens per chunk with 10% to 15% overlap only where sentences span boundaries.
  - Prepend a contextual header (Document Title > Section Path) to each chunk so isolated chunks retain meaning.

### Step 2: Index Dense Vectors, Sparse Terms, and Metadata
  - Generate dense embeddings for each enriched chunk and build a BM25 inverted index over the same chunk IDs.
  - Store `doc_id`, `chunk_id`, `section_path`, `updated_at`, and `acl_tags` as filterable metadata fields.

### Step 3: Execute Pre-Filtered Hybrid Retrieval
  - Apply mandatory tenant and ACL metadata filters before or during index scan to prevent unauthorized data leakage.
  - Fetch top-K candidates (for example, `K = 40`) from both dense vector search and BM25 lexical search.

### Step 4: Fuse and Rerank Candidates
  - Merge dense and sparse result lists using Reciprocal Rank Fusion (RRF) with `k = 60`.
  - Score the fused top 25 to 40 candidates with a cross-encoder reranker and keep the top 5 to 8 chunks above a minimum relevance threshold.

### Step 5: Assemble Context with Citation Handles
  - Assign short deterministic citation IDs (`[C1]`, `[C2]`) to each selected chunk in the prompt context.
  - Instruct the generator to cite `[Cn]` inline for every factual claim and abstain if no chunk supports the answer.

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- Reciprocal Rank Fusion (RRF): `score(d) = sum(1 / (k + rank_i(d)))` across retrievers with `k = 60` as a robust default.
- Pre-Filter Security Rule: Never apply ACL or tenant filtering only after top-K retrieval; filter inside the index query so permitted results are not crowded out.
- Context Ordering Rule: Place highest-scoring chunks at the beginning and end of the context block if using very long contexts to mitigate lost-in-the-middle effects.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Splitting tables or code blocks mid-row with naive character-count chunkers, destroying structural meaning.
- [!] Relying solely on cosine similarity without BM25, causing failures on product codes, legal citations, and proper nouns.
- [!] Passing 20+ unranked chunks into the prompt, inflating cost and diluting answer precision.

### Verification Checklist
- [ ] Structure-aware ingestion and chunking pipeline with contextual headers.
- [ ] Hybrid dense + BM25 index with ACL metadata filtering.
- [ ] RRF fusion and cross-encoder reranking stage with relevance cutoff.
- [ ] Citation-grounded prompt template and retrieval recall@K benchmark report.
