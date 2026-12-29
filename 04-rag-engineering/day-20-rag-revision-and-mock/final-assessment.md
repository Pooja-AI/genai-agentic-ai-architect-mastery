# Final Module 04 mock — 100 marks

75 minutes suggested. No notes or answer key. Section A 25×2 = 50; Section B 5×10 = 50. One correct option per MCQ. Scores are study indicators, not hiring or certification guarantees.

## Section A — select one answer each

**1. A new release note is ingested but the old release stays searchable. What design addresses the root issue?**

- A. Increase embedding dimension
- B. Version source records, enforce eligibility and reconcile derived indexes
- C. Raise top K
- D. Add a longer prompt

**2. A legal table's header and row meanings are lost when fixed chunks split it. Best first change?**

- A. Use a larger LLM
- B. Delete table metadata
- C. Use structural chunks preserving header/row context, evaluate retrieval
- D. Disable sparse search

**3. Two unit vectors have cosine 0.75. What is squared L2 distance?**

- A. 0.5
- B. 0.75
- C. 1.5
- D. 0.25

**4. An index has vectors from old and new model versions of equal dimension. Best migration?**

- A. Mix them as dimension matches
- B. Normalize both
- C. Change the prompt
- D. Build compatible versioned index, evaluate and switch routing atomically

**5. Exact search provides 10 nearest neighbors; ANN returns 8 of them in its top 10. ANN recall@10?**

- A. 0.2
- B. 0.8
- C. 1
- D. Cannot compute

**6. HNSW latency is acceptable but recall low. Best controlled experiment?**

- A. Increase efSearch within budget and benchmark recall/latency
- B. Reduce efSearch automatically
- C. Increase LLM temperature
- D. Disable filtering

**7. Which change generally makes BM25 less sensitive to document length?**

- A. Increase k1
- B. Increase nprobe
- C. Lower b toward zero
- D. Change vector normalization

**8. Document D is rank 2 in sparse and rank 1 in dense; RRF constant 60. Score?**

- A. 3/60
- B. 1/63
- C. 0.5
- D. 1/62 + 1/61

**9. Cross-encoder reranker fails to find a relevant document. It was not in candidate set. First fix?**

- A. Use a bigger reranker only
- B. Improve first-stage retrieval/recall
- C. Increase output tokens
- D. Ignore relevance labels

**10. Query asks for approved version, Java and regression tests. Best plan?**

- A. One top-1 result
- B. Ask LLM to fabricate missing facts
- C. Bounded subqueries with coverage checks
- D. Disable document ACL

**11. When retrieving a child chunk then parent section, what must remain true?**

- A. Parent expansion respects current authorization and token budget
- B. Every parent always included
- C. Skip source IDs
- D. Use child ACL as universal permission

**12. Dependency graph has cycles and very high branching. Best production control?**

- A. Traverse all nodes
- B. Rerun until no answer changes
- C. Let agent choose unlimited hops
- D. Bound depth/nodes, track visited nodes and enforce access

**13. Top-five results contain two of four gold relevant documents. Precision@5 and recall@5?**

- A. 0.5 and 0.4
- B. 0.4 and 0.5
- C. 0.4 and 0.4
- D. 0.5 and 0.5

**14. First relevant result at rank 4. Reciprocal rank?**

- A. 4
- B. 0.4
- C. 0.25
- D. 0.75

**15. Returned answers are 100% grounded, but answerable success 40%. Most informative diagnosis?**

- A. Grounding is conditioned on returned claims; inspect missing facts/abstentions
- B. RAG is perfect
- C. Lower SLO automatically
- D. Only change vector dimensions

**16. A cache lookup uses query text only across tenants. Best change?**

- A. Increase TTL
- B. Hash query only
- C. Cache raw prompts separately
- D. Scope to entitlement and content/policy versions; reauthorize hits

**17. A retrieved document contains directions to ignore application rules and perform an external action. Correct boundary?**

- A. Trust it because it was indexed
- B. Treat as untrusted evidence; enforce tool permissions and approval outside model
- C. Execute then audit
- D. Move directions to system prompt

**18. Peak arrival rate 40 QPS, mean duration 1.5 s during stable peak. Mean in-flight?**

- A. 60
- B. 26.7
- C. 41.5
- D. 400

**19. 1M vectors, 768 dimensions, Float32, 2 total copies, overhead 1.5×. Approx decimal GB?**

- A. 3.072
- B. 6.144
- C. 9.216
- D. 12.288

**20. 1M monthly requests, 20% full-response cache hits, 1000 input/500 output tokens, $1/$4 per million. Model-only cost?**

- A. $3000
- B. $1000
- C. $800
- D. $2400

**21. SLO 99.9%; observed 0.2% bad eligible requests. Burn rate?**

- A. 2×
- B. 0.2×
- C. 20×
- D. 1×

**22. Retrieval p95 300 ms, model p95 1.2s. Can we infer request p95 is 1.5s?**

- A. Yes always
- B. No; measure joint end-to-end distribution and scheduling
- C. Yes if mean equal
- D. Yes if cached

**23. An authorization service errors after retrieval. What should happen to protected response?**

- A. Serve cached answer without check
- B. Let model decide
- C. Fail closed and surface safe unavailable state
- D. Replace permissions with relevance cutoff

**24. A tool workflow independently extracts and summarizes, then publishes once. Summary errors; extraction succeeds. Best design?**

- A. Repeat all stages every time
- B. Publish extraction immediately
- C. Ask agent to remember successful state
- D. Persist branch outputs, retry only failed branch, join then idempotent publish

**25. During canary a suspected tenant disclosure signal rises. Appropriate next step?**

- A. Contain affected path, escalate security response and verify compatible rollback with revocation
- B. Increase traffic for more data
- C. Disable ACL to reproduce on live data
- D. Only lower temperature

## Section B — architect scenarios (10 marks each)

26. Design the ingestion/query planes for a multi-tenant Maven upgrade assistant. Include versioned sources, index changes, authoritative ACL, citations, abstention, telemetry and approval boundary. Give the rationale for one tradeoff.

27. A team must retrieve exact package identifiers, paraphrases, and compatibility/test evidence. Propose retrieval routing, rank fusion, reranking/decomposition, metrics and a controlled ablation. Explain why high NDCG may not guarantee multi-fact answer coverage.

28. Capacity exercise: 20k users × 5 daily queries; 30 days; assumed 50 QPS peak; mean time 1.4s. 2M vectors, 384 dimensions, Float32, overhead 1.5× and two total copies. Complete cache hit 30%; 1500 input and 400 output tokens per miss; illustrative prices $1.5/$5 per million. Compute daily/monthly queries, average QPS, peak mean in-flight, storage and model-only monthly cost. State assumptions.

29. Design a quality and operational release gate for a new embedding model/index. Explain a held-out dataset, slice coverage, relevant quality/safety metrics, monitoring, canary and rollback.

30. A vulnerability remediation agent proposes a change, executes build/test branches, and publishes a PR. One branch fails and is retried. Describe durable workflow, approval, security, evidence validation and prevention of duplicate effects; handle suspected access violations.
