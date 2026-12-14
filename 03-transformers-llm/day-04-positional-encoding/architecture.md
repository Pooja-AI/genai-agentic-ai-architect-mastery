# Enterprise architecture
User → query classification → authorized retrieval → hybrid search → reranking → context budget manager → long-context LLM → grounded response.

| Scenario | Decision |
|---|---|
| Financial/legal documents | Preserve order, cross-references and access controls |
| Manufacturing diagnostics | Retrieve distributed events and evidence |
| Multi-agent workflows | Bound agent-specific state and tool payloads |
| Code repositories | Retrieve related files and symbols |
| Self-hosted serving | Budget KV cache, prefill latency and GPU memory |
| Context extension | Validate supported scaling, quality and serving constraints |

Long context supports joint reasoning over bounded inputs; RAG supports relevance, freshness, authorization and controlled cost. Evaluate needle and multi-needle retrieval, beginning/middle/end sensitivity, multi-hop reasoning, summarization coverage, time to first token, throughput and cost per successful task. Needle retrieval alone is insufficient.

