# Enterprise architecture
RAG retrieves external evidence; neural attention aggregates internal representations. RAG pipeline: authorization → query embedding → retrieval → reranking → context assembly → tokenization → transformer → grounded response. Attention is not a vector database and does not guarantee factuality.

| Scenario | Design decision |
|---|---|
| Multi-agent workflows | Agent-specific context, tool result filtering, external state, iteration limits |
| Financial documents | Preserve relevant evidence and relationships; evaluate accuracy |
| Manufacturing diagnostics | Retrieve relevant observations before model processing |
| Multimodal | Cross-attention or joint sequence depending on architecture |
| Serving | Benchmark prefill latency, throughput, memory and cost; consider optimized kernels and caching |

At context lengths 2000, 4000, 8000, 16000, full dense score interactions per head are 4M, 16M, 64M, 256M. Incremental cached decoding differs. Attention weights are not definitive causal explanations.
