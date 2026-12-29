# Final assessment — answer key and grading rubric

Award 2 marks per correct MCQ; no negative marks.

1. **B — Version source records, enforce eligibility and reconcile derived indexes**. Versioned source truth, update/revocation path and reconciliation prevent stale evidence becoming eligible.

2. **C — Use structural chunks preserving header/row context, evaluate retrieval**. Preserve semantics at ingestion rather than expecting generation to reconstruct lost structure.

3. **A — 0.5**. For unit vectors, L2 squared = 2 - 2cos = 0.5.

4. **D — Build compatible versioned index, evaluate and switch routing atomically**. Same dimensions do not guarantee same semantic space.

5. **B — 0.8**. Eight overlapping results divided by ten exact neighbors.

6. **A — Increase efSearch within budget and benchmark recall/latency**. More exploration often improves recall at increased latency; test on representative filtered queries.

7. **C — Lower b toward zero**. b determines length penalty; b=0 disables length normalization.

8. **D — 1/62 + 1/61**. RRF sums reciprocal rank contributions.

9. **B — Improve first-stage retrieval/recall**. Reranking cannot recover documents never retrieved.

10. **C — Bounded subqueries with coverage checks**. Decomposition can gather distinct evidence needed to answer the compound request.

11. **A — Parent expansion respects current authorization and token budget**. Expansion must not introduce inaccessible or unnecessary content.

12. **D — Bound depth/nodes, track visited nodes and enforce access**. Limits control work and cycles; ensure graph context is authorized.

13. **B — 0.4 and 0.5**. Precision =2/5, recall=2/4.

14. **C — 0.25**. 1/4=0.25.

15. **A — Grounding is conditioned on returned claims; inspect missing facts/abstentions**. Grounding alone hides missing utility.

16. **D — Scope to entitlement and content/policy versions; reauthorize hits**. Prevent cross-scope reuse and stale authorization.

17. **B — Treat as untrusted evidence; enforce tool permissions and approval outside model**. Retrieved content isn't an authority or executable instruction.

18. **A — 60**. Little's law gives 40×1.5=60 mean in-flight, not peak maximum.

19. **C — 9.216**. 1M×768×4×2×1.5/1e9=9.216.

20. **D — $2400**. 800k calls × ($1×1000+$4×500)/1e6 = $2400.

21. **A — 2×**. 0.002 / 0.001 = 2.

22. **B — No; measure joint end-to-end distribution and scheduling**. Component percentiles cannot generally be added.

23. **C — Fail closed and surface safe unavailable state**. Policy failure cannot downgrade protected access enforcement.

24. **D — Persist branch outputs, retry only failed branch, join then idempotent publish**. Durable state plus separate retry and idempotent join prevents repeated successful work and duplicate publication.

25. **A — Contain affected path, escalate security response and verify compatible rollback with revocation**. Prioritize containment, approved evidence handling and security review; ensure rollback preserves current access policy.

## Section B — scoring rubric

26. Ingestion with approved source IDs/versions, parse/chunk/index, idempotency and deletion (3); trusted identity/current authoritative ACL before context (2); hybrid/rerank/context, cited answer or abstention (2); telemetry/approval boundary (2); justified tradeoff (1).

27. Exact lexical and semantic dense, compare baselines (2); RRF/calibrated fusion (2); rerank plus bounded multi-evidence decomposition (2); independently labeled slices/metrics and controlled ablation (3); NDCG ranking metric vs required-fact coverage (1).

28. 100,000/day and 3M/month (2); avg 100000/86400=1.157 QPS (1); 50×1.4=70 average in-flight (2); 2M×384×4×1.5×2=9.216 GB decimal (2); 2.1M misses, per call (1500×1.5+400×5)/1e6=$0.00425; total $8925 (2); hypothetical price, stable peak mean, no infrastructure etc. (1).

29. Independently labeled held-out set and slices including freshness, rights, ambiguity and multi-evidence (2); recall/ranking plus support, utility/abstention and access probes (3); version-compatible staging (2); representative canary metrics and thresholds (2); verified rollback honoring revocation (1).

30. Immutable evidence and authorized exact proposal/approval (2); restricted tool permissions and sandbox (2); persist independent branch outputs, retry within deadline (2); join required results then idempotent PR using approved operation key (2); contain suspected unauthorized access and escalate incident process, verify before resume (2).

## Study interpretation

90–100: strong performance on this mock; validate orally and against new examples. 75–89: revise weak topic slices and repeat. 60–74: revisit retrieval/evaluation/security exercises. Below 60: repeat core lessons and formulas. These are suggested self-study benchmarks, not evidence of interview success.
