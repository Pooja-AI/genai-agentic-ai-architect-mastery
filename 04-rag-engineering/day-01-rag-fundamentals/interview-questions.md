# Day 01 — 50 interview questions and model answers
## Foundations
1. **What is RAG?** Retrieve relevant authorized information, assemble evidence with the query, generate grounded response and validate it; no model weight update required for normal modular inference.
2. **Why RAG if LLM has billions of parameters?** Parameters are learned patterns, not reliable source-of-truth storage. New/private facts may be missing; retrieval supplies current allowed evidence.
3. **Does RAG eliminate hallucinations?** No. Retrieval, context, generation and citations can fail. Evaluate support, correctness and abstain when evidence inadequate.
4. **What is parametric versus non-parametric memory?** Trained model weights versus external explicit documents/index that can change independently.
5. **Can RAG work without vector database?** Yes. Lexical/search API, SQL, graph or small array exact retrieval can supply evidence. Match retrieval to task.
6. **What are three principal stages?** Retrieve evidence, augment input, generate; validate and cite afterwards.
7. **Does RAG retrain LLM?** Typical modular RAG does not update generator weights at inference; trainable retriever/generator systems also exist.
8. **What is grounded generation?** Generate claims supported by the provided authorized evidence, not just plausible prose.
9. **RAG versus long context?** For small corpus direct prompt may work; select relevant evidence for large or evolving collections, compare quality/latency/cost/access.
10. **RAG versus fine-tuning?** RAG current evidence; fine-tuning adapts behavior/weights. Fine-tuning is not reliable dynamic lookup; combine if justified.
## Ingestion and representations
11. **Offline vs online RAG?** Offline/continuous ingest, chunk, encode, index; online query encode, retrieve, rerank, pack, generate, validate.
12. **What is chunking?** Split documents into retrievable passages; choose size/overlap by structure, query relevance, and token budget.
13. **What does overlap solve?** Context crossing boundaries; duplicates and cost increase; evaluate instead of universal values.
14. **What metadata should you retain?** Source ID and location, authoritative version, tenant/ACL, title, chunk offset, model/index version, lifecycle.
15. **Is vector database the source of truth?** Usually derived index/source reference; authoritative original governs freshness/rights.
16. **What is embedding?** Numeric representation of text/query/chunk; neural representations may capture meaning and retrieval suitability.
17. **Are embedding dimensions vocabulary tokens?** No. Model-dependent coordinates, not directly human-labeled concepts.
18. **Can generator and retrieval model have different dimensions?** Yes. Retriever vectors match compatible query/doc model; generator consumes retrieved text, not retrieval vectors directly.
19. **What is a bi-encoder?** Query and passage encoded separately into compatible space; precompute passage vectors.
20. **What changes when embedding model changes?** Usually re-embed corpus or version/migrate index; mixing incompatible spaces invalidates similarity.
## Search mathematics
21. **How calculate cosine?** Dot product divided by product of norms; zero vector undefined; value not truth probability.
22. **Cosine vs dot?** For unit vectors same, otherwise dot magnitude dependent; follow model/index metric.
23. **Cosine vs Euclidean?** Unit vectors squared L2=2−2cosine; descending cosine equals ascending distance.
24. **What is lexical sparse search?** Match terms or identifier features, often efficient inverted index; can miss paraphrases.
25. **What is TF-IDF?** Multiply term frequency by inverse document frequency, often L2 normalize; lexical relevance baseline.
26. **What is dense search?** Learned vector proximity for query/doc, may match semantic paraphrases, not perfect.
27. **What is exact versus ANN search?** Exact evaluates eligible vectors; ANN searches approximate candidates to trade recall, latency, memory.
28. **Top-k versus threshold?** K caps result count; score threshold excludes weak evidence; calibrate per representation.
29. **What is hybrid?** Combine lexical and dense candidates/ranks (e.g. RRF); evaluate against each baseline.
30. **What is reranking?** Jointly rescore candidate shortlist, often cross-encoder; extra latency but can improve rank.
## Retrieval and generation evaluation
31. **What is context packing?** Dedupe, select, order and budget evidence with source references; fit actual model tokenizer and output reserve.
32. **How does RAG affect KV cache?** More input positions increase prefill work and cached K/V size. Avoid indiscriminately larger k.
33. **Is similarity score 0.9 equivalent to 90% accuracy?** No, a geometric score, not calibrated truth.
34. **What is Precision@K?** Relevant retrieved in first K divided by K under chosen convention.
35. **What is Recall@K?** Relevant found in first K divided by all relevant labeled for query.
36. **What is MRR?** Mean reciprocal rank of first relevant result; zero if no relevant retrieved.
37. **Why separate retrieval and generation evaluation?** Correct evidence can still yield wrong answer; missing evidence requires retrieval fixes.
38. **What is an unanswerable question?** Insufficient authorized relevant evidence; check abstention, don't divide recall by zero.
39. **Does citation imply faithfulness?** No. Check referenced evidence actually supports specific claims and is current/allowed.
40. **How debug poor answer?** Trace parse→chunk→index/version/filter→retrieval→packed evidence→generation; inspect candidates and validated sources.
## Architect and security
41. **When choose MCP/API rather than RAG?** Exact dynamic structured facts/actions require authoritative scoped tools (e.g. current job status); use docs RAG for explanatory text. MCP can expose either type.
42. **RAG versus MCP?** RAG is pattern; MCP is integration protocol. A search MCP tool can implement retrieval.
43. **What is agentic RAG?** A bounded controller chooses search/tools, queries, evaluates and stops; added complexity/latency/security.
44. **How secure multitenant retrieval?** Trusted identity, enforce ACL before eligible retrieval/prompt, revalidate before access/actions, isolate keys/cache/indices/telemetry; not prompt instructions.
45. **What is indirect prompt injection?** Retrieved untrusted text attempts to change behavior. Treat as evidence data; independent policy/validators and approval.
46. **How manage updates/deletes?** Revisioned upsert/reindex, authoritative ACL checks, tombstones/delete, cache invalidation; validate freshness.
47. **Can an embedding expose sensitive data?** It can carry sensitive information and be subject to inference/recovery risks; apply same access and retention discipline.
48. **What if similarity results have no adequate evidence?** Abstain, request clarification or use an approved additional source; never bypass ACL or invent answer.
49. **How size 1M 768-d FP32 vectors?** 1e6*768*4=3.072e9 B≈2.861 GiB raw; add index, payload, source, replicas/overhead.
50. **Design enterprise RAG in 90 seconds.** Clarify users/tasks/data/SLI, versioned ACL-aware parsing/chunk/index, query auth and retrieval/hybrid/rerank, pack refs within budget, approved generator and validation, precise tools for live records, security/abstention, stage latency, retrieval/answer eval and cost/freshness.
