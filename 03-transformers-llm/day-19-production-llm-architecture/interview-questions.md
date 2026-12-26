# Day 19 — 50 architect-level interview questions and model answers

## System foundations (1–10)
1. **What makes an LLM production-ready?** Reliable secure serving, measured quality and SLOs on representative workload, capacity, telemetry, durable state when needed, deployment/rollback and governance beyond checkpoint accuracy.
2. **Why clarify traffic before choosing hardware?** Prompt/output distribution, calls per task, concurrency and peak arrival drive prefill/decode work and cache pressure. Parameter count alone is inadequate.
3. **Data plane vs control plane?** Data plane handles requests and tools; control plane configures models, policies, deployment, evaluation and scaling. Isolate privileges.
4. **Model gateway vs API gateway?** Public gateway manages user entry and identity/quota; model gateway chooses approved model endpoint, provider contract, routing and inference budgets.
5. **How choose managed vs self-hosted?** Compare representative quality, privacy/retention/region, latency, capacity, cost/task, operational skill and failover. Confirm quotas and contracts.
6. **Why separate interactive and batch?** Long prompts and jobs can starve low-latency traffic; use distinct queues/pools and budgets, measure both SLOs.
7. **Synchronous vs asynchronous?** Interactive streams return progress immediately; durable long jobs use accepted task ID, queue, state, status and idempotent worker actions.
8. **Does model session state belong in KV cache?** KV cache is ephemeral inference optimization. Durable task/checkpoint, conversation and approved action state live in application store.
9. **What is a model router?** Policy-aware selection based on capability, tenant, region, health, measured quality and budgets; safe fallback not arbitrary weaker model.
10. **What is request amplification in an agent?** One task can trigger multiple LLM invocations and retries. 3 tasks/s×4 calls/task=12 model calls/s.

## Sizing and distributed serving (11–22)
11. **How derive offered token demand?** Calls/s×average input/output tokens separately; distribution and peaks matter. At 12 calls/s, 1200 input/150 output -> 14,400/1800 tokens/s.
12. **Why use measured SLO goodput for sizing?** Nominal tokens/s hides quality, latency and failures; benchmark exact workload/config with latency targets.
13. **How size zone-resilient capacity?** Planned 2.0 good req/s per replica, target12 -> 6 survivors, 3 per zone across 3 AZs -> 9 total for one AZ loss. Validate routing/dependencies.
14. **What is headroom?** Capacity reserve for bursts and variability; planned fraction of tested capacity, not GPU utilization necessarily.
15. **What is N+1?** One extra capacity unit for a single unit failure. Losing a zone with several replicas needs larger reserve.
16. **What is horizontal scaling?** Independent replicas scale throughput and availability; model weights replicated and caches cold on new replicas.
17. **When use tensor parallelism?** When model/desired context cannot fit one GPU or measured performance benefits justify communication; use appropriate topology.
18. **How many GPUs for 9 replicas with TP=2 and PP=1?** 18 GPUs, absent additional draft/other workers; 9 independently routed model replicas.
19. **Prefill/decode disaggregation?** Dedicated pools for phases can control interference and optimize resources; requires KV transfer/network and coordination; prove benefit.
20. **What is Little's law?** L=λW for stable long-run means; 12 req/s and mean 2.5s -> 30 average in flight, not peak.
21. **What happens near capacity saturation?** Queue grows, tail latency spikes, goodput can collapse. M/M/1 illustrates nonlinearity but is not a real LLM scheduler model.
22. **GPU OOM under burst?** Inspect cache tokens, weights, workspaces and block pressure; cap input/output/in-flight token budgets, tune concurrency, scale, evaluate supported quantization.

## Reliability and operations (23–35)
23. **Why autoscale on queue/work and not GPU utilization alone?** Percent utilization may be low during memory/CPU bottleneck or high under healthy load. Queue age, token work and SLO signal actual pressure.
24. **HPA vs node scaling?** HPA changes pod count; node autoscaler supplies infrastructure. GPU provisioning and model initialization delay readiness.
25. **Startup, readiness and liveness?** Startup permits initial loading, readiness controls traffic eligibility, liveness detects stuck processes for restart. Don't restart merely because overloaded.
26. **How handle model cold starts?** Warm min replicas, pre-load artifacts, capacity quotas, predictable surge provisioning, startup/readiness and tested scale-down drain.
27. **What is backpressure?** Enforce bounded capacity and reject/defer excess with explicit retry signals; token-aware admission and deadlines.
28. **What is a circuit breaker?** Temporarily avoids an unhealthy dependency, allows controlled recovery probes; complements timeouts and retries.
29. **How prevent retry storms?** Limit attempts and total retry budget, bounded exponential backoff with jitter, deadline, avoid retrying permanent errors, ensure idempotency and avoid cascading.
30. **How handle HTTP stream disconnect?** Cancel safe upstream generation, free resources; preserve durable task state and reconcile any ambiguous tool action; don't duplicate already streamed content.
31. **What is RTO vs RPO?** Max acceptable restore time versus durable loss window targets; test actual recovery.
32. **How handle AZ outage?** Route to warm survivors, verify sufficient capacity across dependencies and data availability, shed/degrade per policy; failover test.
33. **How handle region outage?** Approved DR region, backup/replication, identity/network/quotas, tested recovery; do not send regulated data to unapproved destination.
34. **What is an idempotent tool operation?** Same stable operation key does not repeat side effects; persistent ledger and reconciliation with remote system after timeout.
35. **Can a queue ensure exactly-once PR creation?** Not alone. At-least-once delivery plus operation-level remote idempotency/reconciliation, conditional state transitions.

## Evaluation, security, and cost (36–50)
36. **SLI vs SLO vs SLA?** Measurement, desired objective, contractual promise respectively.
37. **99.9% target on 1M attempts?** 1000 allowed bad events; define population and observation window.
38. **Burn rate when recent bad rate is 1%, SLO 99.9%?** 1%/0.1%=10×; use appropriate alert windows and volume.
39. **Which metrics for production?** TTFT/TPOT/ITL/E2E tails, queues, tokens/s, goodput/errors, KV/preemptions/GPU, quality, tool denied/duplicate actions, cost/success.
40. **Why not sum p95 component latencies?** Percentiles generally do not align per request; measure end-to-end traces/distribution.
41. **How use tracing?** Correlate retrieval, inference, tools and queue spans with task ID and version; no unnecessary secrets/raw prompts in telemetry; low-cardinality metric dimensions.
42. **What is canary?** Route small candidate cohort, compare quality, tail latency, goodput, safety and cost with sufficient evidence, expand or roll back.
43. **Blue/green vs shadow?** Blue/green parallel environments switch real traffic; shadow mirrors permitted read-only traffic to test, must never execute duplicate real writes.
44. **How evaluate model update?** Gold/domain/edge/security and deterministic tool tests, matched load, pin bundle, canary slices and rollback. Human review calibrates judges.
45. **How protect against prompt injection?** Treat retrieved/user/tool text as untrusted; ensure policy, output validation, least privilege and approval external to model; no single filter guarantee.
46. **How prevent cross-tenant data leak?** Authenticate, ACL before retrieval, scoped context/tool credentials, cache isolation/invalidation, redacted logs, restricted endpoints, tests.
47. **Why not let LLM directly execute Git commands?** Model output untrusted; permit only validated schema and operation, route to scoped deterministic adapters, approve exact diff/target.
48. **What is cost per successful task?** Attributed infra/provider/tool/retry/ops cost divided by correct authorized completed tasks. Lower token price is not always cheaper if quality/retries suffer.
49. **How budget agent loops?** Max model calls, total input/output tokens, wall-clock, tool attempts and monetary cap; stop/escalate safely; track consumption.
50. **Give complete architecture design in 90 seconds.** Clarify workload/quality/SLO/trust, size goodput and zone reserve, secure gateway, route to warm isolated pools, bounded queue/cache, durable agent state and tool policy, eval/canary, traces, failover and cost/success. State assumptions and evidence.
