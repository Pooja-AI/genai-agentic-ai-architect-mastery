# Enterprise architecture

Manufacturing failure analysis (illustrative, not a claim about actual project implementation):

| Requirement | Starting technology |
|---|---|
| Defect classification | CNN or vision model |
| Exact error codes | BM25 / lexical retrieval |
| Similar incidents | Embedding model and vector search |
| Technical documents | Transformer language model |
| Report generation | LLM |
| Current procedures | RAG |
| Multi-system investigation | Agent with bounded tools |
| Consequential actions | Rules and human approval |

Evaluate accuracy, retrieval recall, groundedness, latency, cost, permissions and operational reliability. Use deterministic workflows when the path is known. Benchmark long-context versus retrieval; more context is not always better.
