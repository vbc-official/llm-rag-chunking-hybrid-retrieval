import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
