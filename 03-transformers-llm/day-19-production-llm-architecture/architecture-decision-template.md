# Architecture decision record (ADR)
## Decision title / date / owner
## Context
Workload classes, traffic/token distribution, quality/safety, tenant/data requirements, SLO/RTO/RPO, budget and constraints.
## Alternatives
| Option | Quality | p95 TTFT/TPOT | SLO goodput | Cost/successful task | Reliability/privacy | Tradeoffs |
|---|---|---|---|---|---|---|
| Managed API | | | | | | |
| Self-hosted GPU | | | | | | |
| Hybrid | | | | | | |
## Decision and rationale
Which model/engine/precision, topology, routing, cache, admission, tool ACL/approval, state. State assumptions and rejected paths. Cite workload benchmark and evaluation dataset/revision.
## Capacity
Calls/s, offered input/output tokens/s, goodput per replica, headroom, zone loss, cold start, GPU/node limits; queue limits, max iteration and deadlines.
## Validation
Representative load, cold/warm cache, failure injection, quality/security regression, deterministic tool assertions, canary/downgrade criteria.
## Consequences / risks / rollback
Describe cost, complexity, capacity and isolation risks. Owner, dashboard, rollback trigger and version. Record actual measurements after implementation.
