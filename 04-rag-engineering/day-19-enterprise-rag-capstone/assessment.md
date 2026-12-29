# Day 19 mock assessment — 100 marks
Time: 45 minutes. Attempt before reading answers. Section A: 10 x 4 = 40; Section B: 5 x 12 = 60.

## Section A
1. Different teams have approved different versions of Atlas. Which retrieval control prevents mixing their guidance? A. Prompt disclaimer B. Server-side ACL before context C. Larger K D. Higher temperature
2. Exact artifact names and natural-language paraphrases matter equally. Which first experiment? A. Pure dense B. Pure sparse C. Hybrid with labeled ablation D. More generation tokens
3. A query requests version, Java compatibility and tests. Which design most directly improves multiple-source coverage? A. One top-1 search B. Unbounded agent C. Bounded subqueries with evidence validation D. Delete metadata
4. A source is revoked after an answer is cached. What must happen? A. Serve until TTL expires B. Scope and reauthorize/invalidate cache C. Trust old index D. Ask model
5. Calculate mean in-flight requests at stable peak 30 QPS, mean latency 1.2 s.
6. Calculate daily/30-day requests at 10k users and 8 requests/day each.
7. For 2.4M requests and 99.9% SLO, how many bad requests permitted? What is burn rate at 0.5% bad?
8. Why can 100% grounded-answer rate coexist with poor utility?
9. Why should not stage p95 values simply be summed?
10. A failed summary branch must be retried without repeating successful extraction. Describe the workflow property required.

## Section B
11. Draw ingestion and query planes for the Maven assistant, including versioning, ACL, evidence validation, telemetry and optional action approval. Explain main alternatives.
12. Calculate raw and modeled vector storage for 1M chunks, 768 dimensions, 4 bytes/dimension, 1.5x overhead and two total copies. Explain caveats and how would validate capacity.
13. Monthly model cost at 2.4M requests, 25% complete cache hits, one model call per miss, 1800 input and 300 output tokens, hypothetical $1 and $4 per million tokens. Compare no cache and name exclusions.
14. Design evaluation and canary rollout with at least five independent measures and failure slices; include abstention and privacy.
15. Describe incident response for a new index that increases unauthorized-source signals and latency. Explain rollback, source revocation, alerting and verification.
