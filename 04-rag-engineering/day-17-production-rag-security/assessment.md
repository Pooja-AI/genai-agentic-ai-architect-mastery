# Mock assessment — 100 marks, 30 minutes
Questions 1–10: 5 marks each; 11–15: 10 marks each. Attempt before key.

1. A prompt claims the caller is a tenant admin. Best action? A) trust prompt B) verify identity and authorization independently C) increase temperature D) retrieve all.
2. A retrieved document contains model instructions. Which risk? A) reranking B) indirect prompt injection C) tokenization D) batching.
3. A visible graph edge leads to restricted node. What should happen? A) traverse B) redact after model C) deny edge and endpoint before expansion D) trust cosine score.
4. Hash matches content. What does this prove? A) factual truth B) authorship universally C) approval automatically D) matches protected reference under hash assumptions.
5. An old reviewer approval was made for a different source revision. Best handling? A) reuse B) revalidate and require new approval if binding changed C) ignore revision D) increase TTL.
6. What prevents duplicate logical write effects? A) durable idempotency/reconciliation B) LLM confidence C) checkpoint alone D) cosine similarity.
7. A permission error occurs during retrieval. Should it retry blindly? A) yes B) only 10 times C) no, fail closed D) widen scope.
8. An index filter finds zero unauthorized results in a toy test. Which conclusion? A) certified secure B) observed result only, test real system independently C) zero real risk D) disable audit.
9. Which is correct about model guardrails? A) replacement for all authorization B) supplemental control, not resource authorization C) grant user role D) automatically sign approvals.
10. Logs contain sensitive raw prompts. Best design? A) keep all forever B) share logs globally C) minimize/redact and enforce access/retention D) increase sampling.
11. Given U={1,2,3,4,5,6}, T={1,2,3,4}, R={1,2,3}, P={1,2,4}, A={1,3,4,5}, calculate eligible intersection. Explain prefilter and recheck.
12. With independent transient failure probability .2 and 3 max attempts, calculate success and expected calls. Discuss correlation and deadline.
13. Design approval/idempotency for a Maven remediation draft. Include exact binding, identity, roles, expiry, revalidation, durable ledger and audit.
14. 99.9% time-based SLO over 30 days: compute allowed minutes. Explain RTO/RPO and why safety failures cannot be treated as permitted downtime.
15. Design multi-tenant RAG architecture with identity, ACL, ingestion/source trust, cache, model output, action boundary, observability, failure controls and release process.
