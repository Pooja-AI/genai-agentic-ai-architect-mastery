# Architecture decision records (proposed)
| ADR | Decision | Alternatives | Rationale / revisit trigger |
|---|---|---|---|
| 01 | Hybrid retrieval for mixed identifier/semantic workload | BM25 only, dense only | lexical identifiers and paraphrases; revisit after labeled ablations |
| 02 | Bounded decomposition only for multi-evidence queries | fixed query for all; unconstrained agents | reduce needless tool calls; revisit on coverage and latency |
| 03 | Authoritative access filter plus evidence recheck | prompt-only or client-side | trust boundary; verify on policy changes |
| 04 | Versioned index and atomic pointer promotion | direct in-place overwrite | reproducible rollback; revocations survive rollback |
| 05 | Async ingestion, durable queue, idempotent writes | synchronous source refresh | isolate request latency; reconcile freshness |
| 06 | Structured answer with claims and citations | free-form generation | auditability; claim-verification quality still needs testing |
| 07 | Separate read and approved action workflows | direct autonomous changes | explicit privilege separation and auditable decisions |
| 08 | Stage fallback with bounded time budget | unlimited retries | protect tail latency and quotas; test fallback utility |
| 09 | Independent holdout and slice gates | fixture aggregate alone | prevent overfitting and hidden subgroup failures |
| 10 | Scoped versioned cache only | globally shared semantic cache | prevent accidental cross-boundary reuse; assess hit rate and invalidation |
| 11 | Provider-neutral telemetry | raw prompt logs | minimize sensitive content; measure quality and reliability separately |
| 12 | Managed vs custom retrieval selected after PoC | choose vendor first | compare access control, ingestion, indexing, reranking, operations, cost, portability |
