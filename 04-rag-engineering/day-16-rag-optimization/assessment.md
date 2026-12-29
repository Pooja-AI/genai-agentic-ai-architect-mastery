# Mock assessment — 100 marks, 30 minutes
Questions 1–10 each 5 marks, 11–15 each 10 marks. Attempt first.

1. Which optimization is acceptable? A) remove scope filters B) remove reviewer qualifier C) reduce irrelevant context after evidence tests D) skip citation verification.
2. HNSW typically increases query exploration by tuning: A) temperature B) efSearch C) output tokens D) TTL.
3. Can reranking recover an item absent from candidates? A) yes always B) only with larger context C) no D) if cache hit.
4. Which cache reuses prompt prefix computation? A) response cache B) embedding cache C) exact retrieval cache D) prompt/KV cache.
5. A query differs by exact version but has .99 similarity. Best action? A) reuse final answer automatically B) validate entity/version/scope, retrieve fresh if uncertain C) drop version D) ask similarity score to authorize.
6. 20 hits among 30 requests. Hit rate? A) 33.3% B) 50% C) 66.7% D) 100%.
7. Permission revoked before TTL expires. Best response? A) TTL is enough B) revalidate and invalidate/block C) return cached response D) wait 60 seconds.
8. Two independent searches take 90 and 110 ms. Ideal parallel critical path before join? A) 200 B) 90 C) 110 D) 20.
9. What is the correct p95 approach? A) sum all stage p95s B) use mean C) measure full request distribution D) ignore misses.
10. Which metric pair avoids cheap wrong answers? A) context length only B) cost per successful grounded answer and quality floor C) model price only D) cache hits only.
11. Mean selected context 61.5 words -> 43.9. Compute savings and ratio. If evidence coverage is .95 both, explain two caveats before production.
12. Cache 70% hits, hit 10ms, miss 100ms, lookup 3ms. Compute expected service latency. Explain why p95 may remain high and describe scope key.
13. Model rate example $2/1M input, $8/1M output tokens. Input 4000 -> 2500, output fixed 500; compressor costs .0015/request. Compute baseline and optimized cost and percentage reduction.
14. Mean request time .4s at 50 requests/sec. Compute average concurrency. If retrieval is 20% of end-to-end time and accelerated 4x, compute overall speedup. Explain difference between latency and throughput.
15. Design a production RAG optimization architecture for Maven remediation Q&A. Cover routing/ANN/rerank, exact retrieval cache, TTL/revocation, qualifier-preserving packing, metrics/load, cost, safety gates and rollback.
