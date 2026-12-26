# Parallel revision (optional 15 minutes)
| Earlier topic | Recall | Connection |
|---|---|---|
| Module 03 | Context window and tokenization | Exact prompt budget/reserve |
| RAG Day 03 | Chunking and overlap | Stable spans and hierarchical structure |
| Day 04/05 | Embeddings, cosine and pooling | Local vs document representations |
| Day 06 | Metadata and vector payloads | Parent IDs, ACL and revision |
| Day 07 | ANN search recall | Routing can prune evidence |
| Day 08/09 | BM25 and RRF | Candidate retrieval and fusion |
| Day 10 | Cross-encoder | Rerank vs compress |
| Day 11 | Decomposition | Multi-root/facet coverage |
Exercise: compare k=3 and budget=30/90/130 in examples.py. Explain why parent expansion fails at small budget and why single-root pruning misses a multi-root question.
