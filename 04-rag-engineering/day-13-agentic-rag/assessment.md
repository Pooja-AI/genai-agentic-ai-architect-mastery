# Day 13 mock assessment — 100 marks, 30 minutes
Attempt before opening answer key. Questions 1–10: 5 marks each;
11–15: 10 marks each. Record reasoning, not just option.

1. A simple greeting comes in. Best route? A) 3 searches B) direct C) write tool D) web fallback.
2. User asks build test AND PR approval; one relevant build passage is returned. What is missing? A) relevance B) complete evidence coverage C) model weights D) more output tokens.
3. Which describes CRAG? A) trains reflection tokens B) fixed query C) retrieval evaluator triggers correction D) graph DB.
4. Which describes Self-RAG? A) learned reflection tokens B) simple prompt only C) always 3 searches D) approval ledger.
5. At p=.6 and n=3 independent attempts, probability of at least one success? A) .60 B) .784 C) .936 D) 1.
6. Expected calls in question 5? A) 3 B) 1.56 C) .936 D) 1.2.
7. Retriever returns stale policy from another tenant. Best next step? A) accept if score high B) redact and answer C) enforce scope and reject D) ask model to decide ACL.
8. A workflow pauses for approval. What guarantees no duplicate write? A) temperature 0 B) checkpoint alone C) durable idempotency/reconciliation D) larger model.
9. Evidence is insufficient and hard budget exhausted. Best action? A) invent B) retry indefinitely C) abstain/clarify D) disable ACL.
10. Which measures production quality correctly? A) toy fixture accuracy only B) cosine score only C) end-to-end quality, security, latency and cost on representative held-out cases D) tool count only.
11. Draw a state machine for a compound Maven policy request. Include direct/clarify routes, retrieval, evaluator, retry cap, abstention and grounded response.
12. A source bundle costs 34 words, another 42, budget 60. Compute maximum facet coverage if each covers one distinct required facet; explain safe behavior and one possible lawful improvement.
13. Design an independent approval and resume process for a proposed dependency remediation. Include action binding, authorization, expiry, TOCTOU, idempotency and audit.
14. Traffic mix: 25% direct, 50% one search, 25% three searches. Calculate expected calls and daily search count for 8,000 requests. Compare with all requests using three searches and explain one quality caveat.
15. Fixed workflow covers 80/100 compound cases; an adaptive version covers 95/100, but p95 rises from 1.1s to 2.4s. Design an evaluation and rollout plan with tradeoffs, missing-evidence and security tests, latency controls and rollback.
