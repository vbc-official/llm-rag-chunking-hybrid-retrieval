# Hybrid Vector + BM25 RAG Chunking, Reranking, and Citations (RAG lai Vector + BM25: Chia đoạn, xếp hạng lại và trích dẫn)

> **Category / Danh mục:** AI, LLM & Agent Engineering | **Repository:** `vbc-official/llm-rag-chunking-hybrid-retrieval` | **License:** MIT

- **EN:** Architects production Retrieval-Augmented Generation pipelines combining structure-aware chunking, dense vector search, sparse BM25 lexical retrieval, reciprocal rank fusion, and cross-encoder reranking.
- **VI:** **RAG lai Vector + BM25: Chia đoạn, xếp hạng lại và trích dẫn** - Thiết kế pipeline RAG production kết hợp chia đoạn theo cấu trúc, tìm kiếm vector dày đặc, truy xuất từ khóa BM25, hợp nhất RRF và xếp hạng lại bằng cross-encoder.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Hybrid Vector + BM25 RAG Chunking, Reranking, and Citations** (**RAG lai Vector + BM25: Chia đoạn, xếp hạng lại và trích dẫn**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Building a knowledge assistant over technical docs, policies, tickets, or product catalogs where exact keywords and semantic meaning both matter.
- Fixing a naive vector-only RAG pipeline that misses exact error codes, SKUs, acronyms, or clause numbers.
- Adding verifiable chunk-level citations to grounded LLM answers.

**Sample Prompts (EN / VI):**
- *"Use `llm-rag-chunking-hybrid-retrieval` to execute Hybrid Vector + BM25 RAG Chunking, Reranking, and Citations for my current project."*
- *"Áp dụng skill `llm-rag-chunking-hybrid-retrieval` (RAG lai Vector + BM25: Chia đoạn, xếp hạng lại và trích dẫn) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Hybrid Vector + BM25 RAG Chunking, Reranking, and Citations."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Chunk by document structure (headings, sections, paragraphs) before falling back to token-count splitting.
- Pair dense embeddings with sparse BM25/SPLADE lexical search so exact identifiers and semantic paraphrases are both recalled.
- Retrieve broadly (high recall in stage 1) and rerank narrowly (high precision in stage 2) before prompt assembly.
- Propagate immutable document and section metadata through every stage to enable ACL filtering and exact citations.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Corpus Profile** | Document formats (Markdown, HTML, PDF, code), average length, update frequency, and language. |
| **Access Control Requirements** | Tenant IDs, role permissions, or document visibility tags required at query time. |
| **Query Workload** | Expected query types (factoid, multi-hop synthesis, exact ID lookup) and latency SLA. |
| **Infrastructure Stack** | Vector/hybrid index engine, embedding model, and reranker endpoint or local model. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Corpus Profile": "<Document formats (Markdown, HTML, PDF, code), av>",
  "Access Control Requirements": "<Tenant IDs, role permissions, or document visibi>",
  "Query Workload": "<Expected query types (factoid, multi-hop synthes>",
  "Infrastructure Stack": "<Vector/hybrid index engine, embedding model, and>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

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

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Reciprocal Rank Fusion (RRF): `score(d) = sum(1 / (k + rank_i(d)))` across retrievers with `k = 60` as a robust default.
- Pre-Filter Security Rule: Never apply ACL or tenant filtering only after top-K retrieval; filter inside the index query so permitted results are not crowded out.
- Context Ordering Rule: Place highest-scoring chunks at the beginning and end of the context block if using very long contexts to mitigate lost-in-the-middle effects.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Splitting tables or code blocks mid-row with naive character-count chunkers, destroying structural meaning.
- [!] Relying solely on cosine similarity without BM25, causing failures on product codes, legal citations, and proper nouns.
- [!] Passing 20+ unranked chunks into the prompt, inflating cost and diluting answer precision.

### Verification Checklist
- [ ] Structure-aware ingestion and chunking pipeline with contextual headers.
- [ ] Hybrid dense + BM25 index with ACL metadata filtering.
- [ ] RRF fusion and cross-encoder reranking stage with relevance cutoff.
- [ ] Citation-grounded prompt template and retrieval recall@K benchmark report.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/llm-rag-chunking-hybrid-retrieval.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\llm-rag-chunking-hybrid-retrieval` (Windows) or `~/.gemini/config/plugins/llm-rag-chunking-hybrid-retrieval` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/llm-rag-chunking-hybrid-retrieval/` into `.agents/skills/llm-rag-chunking-hybrid-retrieval` or `.claude/skills/llm-rag-chunking-hybrid-retrieval`.

### Repository Layout / Cấu trúc tệp
```text
llm-rag-chunking-hybrid-retrieval/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/llm-rag-chunking-hybrid-retrieval/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
