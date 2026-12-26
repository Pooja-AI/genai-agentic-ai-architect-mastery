# Day 01 — Retrieval-Augmented Generation fundamentals

## 1. Start from the problem: model knowledge is not a database
A pretrained LLM represents learned patterns in its parameters and produces a probabilistic sequence of tokens. It is not a reliable live lookup table of all facts. It may not know a new internal policy, dependency catalog, recent repository changes or confidential content. Larger models and better prompts alone cannot provide unavailable evidence. A long context window is only input capacity; relevant evidence still must be selected. An LLM can also fabricate plausible answers with or without RAG.

Example (synthetic internal documentation): "Which validation is required before opening an automated remediation pull request?" Without retrieved docs, a model may make up a policy. If the current approved policy says build/tests plus exact-diff approval, retrieve that specific version and instruct the model to answer with source references. Enforce actual approval separately, never trust generated text as permission.

## 2. Definition
Retrieval-Augmented Generation = retrieve relevant external information for a query, augment the model input with selected evidence, generate an answer conditioned on that evidence. The original 2020 paper combined learned parametric and retrieved non-parametric memory with a neural retriever and seq2seq generator; it explored trainable formulations. Modern modular RAG often uses pretrained retrieval and generation models independently, with no fine-tuning required to start. The pattern includes keyword/search APIs, SQL or graph retrieval—not exclusively dense vectors—depending on the task.

- Retrieval: find candidate records/passages from authorized data.
- Augmentation: assemble instructions, user query, evidence with identifiers, and constraints within token budget.
- Generation: LLM uses context and learned representations to generate output; cite sources, validate output, abstain/clarify when evidence insufficient.
- Grounding: support important claims with relevant source evidence. Citation existence does not prove claim entailment. Evaluate support and correctness separately.

## 3. End-to-end architecture: two planes
```text
INDEX BUILD / UPDATE (offline or continuous ingestion)
Source docs -> parse/OCR where required -> normalize -> chunk
            -> extract metadata (source, version, ACL, offsets)
            -> embedding/lexical encoding -> searchable index + source store

QUERY TIME (online)
User -> API Gateway / auth -> trusted tenant and access policy
     -> query normalization -> retriever (authorized search)
     -> ranked candidate chunks -> optional reranker
     -> dedup / context budget -> prompt builder
     -> authorized LLM endpoint -> answer + source references
     -> validation / abstention -> client
                     |
            traces, eval and feedback across stages
```

A source store retains authoritative text and metadata. Vector index may store vectors with IDs and payloads or reference source store. Lexical index often stores inverted postings. A vector database may implement persistence, approximate nearest-neighbor indexes and filtering; exact search can use arrays for small collections. Index is derived state; sources remain authority. New or changed documents require parsing, chunking, encoding, upsert, policy/version handling; deletions and revocations must remove or deny access (including cache). Do not embed an entire dynamic database by default. Use fit-for-purpose retrieval.

## 4. What happens internally to a document?
For a synthetic build policy document:
1. Ingest approved content, retain source ID, current version, authority, ACL.
2. Parse text/table structure and preserve offsets/pages/headings.
3. Split into passages that can be retrieved independently (chunking). Overlap may protect boundaries but increases duplication and cost.
4. Encode text into a search representation. Dense neural retrieval typically uses an embedding model (bi-encoder) separately for passages; lexical retrieval represents terms/frequencies. Use compatible tokenizer, pooling and model-specific query/document instructions; if embedding model changes, re-embed/reindex or migrate index version. Dense vectors need not be normalized unless intended metric/model.
5. Store vectors/index plus metadata. The vector is an approximate representation, not the original document nor a compressed substitute for evidence. Keep source text/refs.
6. Recompute on relevant source changes; enforce latest version policy and deletion.

Example for 3 documents: policy, training notes and cafeteria guide. Dimensionality of learned dense vector is model-dependent (e.g. 384, 768, 1024); every dimension is learned, not an explicit human-assigned concept. Day 01 uses manually assigned tiny unit vectors only to teach geometry and a real lexical TF-IDF implementation for deterministic offline code.

## 5. What happens to the query?
Authenticated caller asks a natural-language question. Trusted policy selects allowed documents. Convert query into same compatible retrieval representation: vocabulary/IDF for lexical or paired encoders and instructions for dense. Calculate similarity for candidates, rank descending (cosine/dot) or ascending distance. Take top-k eligible results; k is maximum number not guarantee relevance. A learned reranker can score query-passage pairs; optional metadata filters apply security first. Budget context using actual deployed generator tokenizer and reserve instructions, user input, output. Keep source IDs, order, remove duplicates. Evidence is untrusted text, never a new system instruction. Model receives prompt and evidence, then produces output using prefill/decode from Module 03. Return citations linked to source versions and check they are authorized; validate claims, decline if missing/conflicting evidence. Similarity scores are not calibrated probability of truth. Do not automatically execute tool calls from retrieved data.

## 6. Retrieval math and choices
Cosine sim = (q·d)/(||q||||d||), [-1,1] for real nonzero vectors (often nonnegative sparse lexical). Unit vectors have dot=cosine. Squared L2 distance for unit vectors =2−2cosine, hence rankings equivalent in exact arithmetic. Zero vectors have undefined cosine; teaching code treats zero score as no evidence and excludes. Raw vector dot can favor large norm; choose metric compatible with embedding training. Exact brute-force dot O(N*d); ANN approximates nearest neighbors for latency with recall/memory/training/index tradeoffs.
TF-IDF: count token frequency, smooth idf=ln((N+1)/(df+1))+1, component tf*idf, normalize L2 and dot. This lexical baseline matches terms, does not truly infer semantics; can miss synonyms. Neural dense retrieval may match paraphrases, but may miss identifiers/rare exact strings. BM25 lexical ranking often excellent on identifiers. Hybrid combines candidate lists (later RRF), rerank top candidates with cross-encoder. Evaluate representative queries, not assumptions.

## 7. RAG versus alternatives (architect decision)
| Need | Best starting approach |
|---|---|
| Static general reasoning, no external knowledge required | Prompt alone (verify quality) |
| Current enterprise docs/policies, long text and citations | Authorized RAG |
| Live structured data e.g. latest JIRA status, count of failed jobs, current Maven dependency tree | Validated SQL/API/tool on authoritative system with access controls and read-only by default |
| Consistent response style or domain-specific behavior | SFT/LoRA if evaluation proves need |
| Both current facts and recurring format behavior | RAG plus model adaptation if justified |
| Action e.g. start workflow or open PR | Authorized tool/API execution, validated args and explicit approval; never just text retrieval |
| Dynamic relation queries across many entities | Graph/SQL/tool; graph RAG if retrieved relational evidence helps explanation |

RAG is knowledge access pattern; MCP is a standardized integration protocol for tools/resources/prompts, not itself a vector database or alternative learning algorithm. An MCP search tool may expose retrieval; a structured MCP API may fetch exact live status. Your Java remediation agent: use RAG for policy, known compatibility notes and runbooks; use Maven analyzer or API for actual dependency graph, build/test status, vulnerability-feed results and Git operations. Do not substitute similar text for a verified live result or tool authorization.
Fine-tuning changes model weights; RAG supplies prompt context and normally does not change generator weights at query time. Fine-tuning is not reliable mechanism for continually changing facts or access enforcement. RAG and tuning can complement.

## 8. Types (preview only)
Naive RAG: retrieve top-k -> augment -> generate. Advanced RAG: better chunking, query rewrite, hybrid retrieval, rerank, compression, evidence evaluation. Agentic RAG: controller/agent may select tools, iterate retrieval/decompose, stop or ask clarifying questions; bounded turns/cost and external policy. Graph RAG: graph-derived entities/relations/path context where it improves multi-hop questions; graph quality and retrieval design matter. Multimodal RAG: ingest text/image/table/audio etc with compatible representation/fusion; not all modalities through same encoder. Long-context direct feed: small authorized corpus might fit in prompt and avoid index; compare quality, token cost and latency.

## 9. Evaluation and failure modes
Retrieve: relevant chunk Recall@K=found relevant / total relevant, Precision@K=found relevant/K (declare if fewer returned and denominator convention), MRR=mean reciprocal rank first relevant (zero if missing). Chunk labels should come from current authoritative authorized evidence, include unanswerable. Generation: support/faithfulness, answer correctness, citation precision/coverage, refusal/abstention, harmful outputs and task/authorization success. Use human labels or calibrated judge plus exact/structured tests; don't assume RAG eliminates hallucinations. Baseline lexical, neural, hybrid; measure end-to-end P95 latency, cost/query, retrieval candidates/s, index freshness, answerable and unanswerable slices. Retrieved evidence can be irrelevant, incomplete, stale, contradictory, malicious or too long; generator may ignore valid source or cite fabricated refs. RAG has failure domains across parsing, chunk boundary, model drift, index, filtering, ranking, packing and generation.
Debug: evaluate candidate recall before rerank, inspect retrieved chunks/versions, query wording, ACL filter, and actual prompt. If correct evidence retrieved but wrong answer, fix generation/validation rather than only changing vector DB. If evidence missing, check parsing/index, rights/freshness and retrieval. Avoid leaking restricted data via vectors, logs, caches, metrics, errors. Test negative access.

## 10. Security and operational controls
Authenticate requester, authorize data source/tenant/row/document before retrieval or enforce trusted filter in index; re-check before prompt, cite, and actions; no security through prompts or probabilistic ranking. Use source identity, approved revision, per-tenant caches or safely scoped allowed sharing with versions/ACL, deletion/revocation propagation and least privilege. Sensitive embeddings may disclose information; protect index and source, encrypt, restrict endpoints and logs. Retrieved docs may contain malicious instructions; keep them data, not commands; prompt framing helps but is not security barrier. Validate model output/schema, enforce independent tool policy and approval for side effects. Monitor ingestion poisoning, freshness, deny rates and data leakage; use trusted metadata, audit/lineage. In lab tenant input simulates trusted identity, not real auth. Never allow user prompt to decide its own access privileges.

## 11. How RAG connects to Module 03
Encoder embeddings -> retrieval geometry; generator token IDs -> embeddings -> transformer layers -> prefill (context grows TTFT and KV) -> decode. More retrieved text can hurt latency and quality; k and chunk size are meaningful budgets. Large context does not solve access control or truth. If embedding model uses 768-dim and generator hidden size 4096, that is fine: retriever vectors are not fed directly to generator; source text is retokenized by generator. Generator can be managed endpoint or vLLM; API contracts, policy and privacy separate.

## 12. Today practical lab
Use a synthetic policy, Maven validation, retrieval notes, cafeteria, and a second-tenant restricted policy. Exact sparse TF-IDF fitted only on authorized documents (toy choice). Retrieve top-k with threshold, pack whole passages with a simple word-count budget, render JSON evidence envelope; deterministic extractive stand-in shows citations and abstention when nothing retrieved. It is not a trained LLM or true answer entailment check. Test wrong query, unauthorized tenant, context budget, ties, version filtering and metrics. A toy dense unit-vector example illustrates geometry without implying embeddings generated by actual neural model. Try paraphrase vs literal and explain why lexical retrieval fails for synonyms. Day 04 adds learned embeddings.

## Sources
- Lewis et al., original RAG paper: https://arxiv.org/abs/2005.11401
- Sentence Transformers semantic search / bi-encoder / rerank: https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html and https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html
- MCP specification: https://modelcontextprotocol.io/specification/
- OWASP GenAI Security Project: https://genai.owasp.org/
- AWS Well-Architected generative AI lens: https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/generative-ai-lens.html
