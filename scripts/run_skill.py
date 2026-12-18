#!/usr/bin/env python3
"""Python runner and input validator for llm-rag-chunking-hybrid-retrieval."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "178",
  "slug": "llm-rag-chunking-hybrid-retrieval",
  "title": "Hybrid Vector + BM25 RAG Chunking, Reranking, and Citations",
  "description": "Architects production Retrieval-Augmented Generation pipelines combining structure-aware chunking, dense vector search, sparse BM25 lexical retrieval, reciprocal rank fusion, and cross-encoder reranking.",
  "category": "AI, LLM & Agent Engineering",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Corpus Profile",
      "detail": "Document formats (Markdown, HTML, PDF, code), average length, update frequency, and language."
    },
    {
      "field": "Access Control Requirements",
      "detail": "Tenant IDs, role permissions, or document visibility tags required at query time."
    },
    {
      "field": "Query Workload",
      "detail": "Expected query types (factoid, multi-hop synthesis, exact ID lookup) and latency SLA."
    },
    {
      "field": "Infrastructure Stack",
      "detail": "Vector/hybrid index engine, embedding model, and reranker endpoint or local model."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Parse and Structure-Chunk Documents",
      "actions": [
        "Split documents along semantic boundaries (headings, tables, code blocks) targeting 300 to 600 tokens per chunk with 10% to 15% overlap only where sentences span boundaries.",
        "Prepend a contextual header (Document Title > Section Path) to each chunk so isolated chunks retain meaning."
      ]
    },
    {
      "stepTitle": "Index Dense Vectors, Sparse Terms, and Metadata",
      "actions": [
        "Generate dense embeddings for each enriched chunk and build a BM25 inverted index over the same chunk IDs.",
        "Store `doc_id`, `chunk_id`, `section_path`, `updated_at`, and `acl_tags` as filterable metadata fields."
      ]
    },
    {
      "stepTitle": "Execute Pre-Filtered Hybrid Retrieval",
      "actions": [
        "Apply mandatory tenant and ACL metadata filters before or during index scan to prevent unauthorized data leakage.",
        "Fetch top-K candidates (for example, `K = 40`) from both dense vector search and BM25 lexical search."
      ]
    },
    {
      "stepTitle": "Fuse and Rerank Candidates",
      "actions": [
        "Merge dense and sparse result lists using Reciprocal Rank Fusion (RRF) with `k = 60`.",
        "Score the fused top 25 to 40 candidates with a cross-encoder reranker and keep the top 5 to 8 chunks above a minimum relevance threshold."
      ]
    },
    {
      "stepTitle": "Assemble Context with Citation Handles",
      "actions": [
        "Assign short deterministic citation IDs (`[C1]`, `[C2]`) to each selected chunk in the prompt context.",
        "Instruct the generator to cite `[Cn]` inline for every factual claim and abstain if no chunk supports the answer."
      ]
    }
  ],
  "rules": [
    "Reciprocal Rank Fusion (RRF): `score(d) = sum(1 / (k + rank_i(d)))` across retrievers with `k = 60` as a robust default.",
    "Pre-Filter Security Rule: Never apply ACL or tenant filtering only after top-K retrieval; filter inside the index query so permitted results are not crowded out.",
    "Context Ordering Rule: Place highest-scoring chunks at the beginning and end of the context block if using very long contexts to mitigate lost-in-the-middle effects."
  ],
  "pitfalls": [
    "Splitting tables or code blocks mid-row with naive character-count chunkers, destroying structural meaning.",
    "Relying solely on cosine similarity without BM25, causing failures on product codes, legal citations, and proper nouns.",
    "Passing 20+ unranked chunks into the prompt, inflating cost and diluting answer precision."
  ],
  "checklist": [
    "Structure-aware ingestion and chunking pipeline with contextual headers.",
    "Hybrid dense + BM25 index with ACL metadata filtering.",
    "RRF fusion and cross-encoder reranking stage with relevance cutoff.",
    "Citation-grounded prompt template and retrieval recall@K benchmark report."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
