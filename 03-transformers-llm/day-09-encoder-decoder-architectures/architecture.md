# Architecture patterns
```text
Encoder: source → bidirectional blocks → hidden states → task head
Decoder: prompt → causal blocks → logits → next token → repeat
Seq2Seq: source → encoder → memory (K,V)
         target → causal decoder (Q) → cross-attention → logits
RAG: query → bi-encoder → authorized vector search → cross-encoder rerank → generative LLM
Agent: intent classifier → supervisor → retrieval / analysis / authorized tools → reporting → validation
```
Evaluate retrieval recall@k, reranking nDCG, grounded answer quality, tool success, latency and cost. Compare models on representative workloads, not architecture labels alone. Encoder-decoder can cache source projections; decoder-only can cache prompt KV. Neither is universally faster.
