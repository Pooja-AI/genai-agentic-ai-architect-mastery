# Parallel revision (optional 15 minutes)
| Earlier topic | Active recall | Connection |
|---|---|---|
| Module 03 | Prompt injection vs system constraints | Treat planner output as untrusted |
| RAG Day 03 | Chunking | Multi-facet evidence and context limits |
| Day 04 | Embeddings and asymmetric encoders | HyDE representation compatibility |
| Day 05 | Cosine and L2 normalization | Probe averaging |
| Day 06 | Metadata filters | Scope is independent of query text |
| Day 08 | BM25 | Vocabulary expansion and exact lookup |
| Day 09 | RRF | Fuse query variants |
| Day 10 | Cross-encoder reranking | Score real candidates against original question |
Exercise: Original query [A,B,C], rewrite [B,D,A], c=60. Compute RRF then explain why a required facet not present in either list cannot be recovered by fusion or reranking.
