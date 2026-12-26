# Production incident playbook (illustrative)
## Triage
1. Confirm affected workload, tenants, versions, region and timing. Check p95 TTFT/TPOT/E2E, completed-good/attempted rates, queue age, errors, GPU/blocks and app-level task success. Check changes, dependencies and traces.
2. Stabilize before tuning: route away from failed endpoints; bound queues/requests, preserve critical workload within tenant policy, freeze promotions. Never bypass security or tool approval.
3. Identify bottleneck, change one control, compare same workload. Monitor errors, quality and goodput. Escalate with evidence and owner. Record restore time and lost data relative to objectives.

| Symptom | Check | First mitigation | Validate |
|---|---|---|---|
| TTFT high, TPOT stable | queue/prefill/tokenizer/network | admission/deadlines, warm capacity, prompt/prefix route | p95 and rejected requests |
| TPOT/ITL high | decode batch, bandwidth, long prefill, GPU/network | tune batch token budget/chunks, isolate long prompts | throughput, per-tenant fairness |
| OOM/preemptions | weights/workspace, active tokens, blocks | cap admitted tokens/context, add compatible capacity | OOM, goodput, quality |
| High retry rate | timeout scopes and downstream errors | circuit breaker, jitter, budget, no replay writes | errors + duplicate actions |
| New model quality drops | version/slice/eval and retrieval traces | stop canary, rollback compatible bundle | quality, safety, latency |
| Tenant leakage suspected | ACL/cache/log identity | isolate affected path, stop cross-boundary cache, preserve audit within policy and incident-response escalation | deny tests, data owner review |
| Uncertain PR side effect | operation ledger, remote branch/PR | stop retries, reconcile remote state, record | one authorized outcome |
| Region unavailable | verified approved secondary region, replicated state | invoke DR if policy permits, otherwise degrade/read-only | RTO/RPO, permission, capacity |

## Postmortem template
Impact (attempts, user/task effects, duration, SLO burn, any data impact); timeline from traces; contributing conditions (no blame); detection gap; mitigations; evidence; owner and due date for each fix; regression/eval tests; update runbook and ADR. Test recovery and monitor recurrence.
