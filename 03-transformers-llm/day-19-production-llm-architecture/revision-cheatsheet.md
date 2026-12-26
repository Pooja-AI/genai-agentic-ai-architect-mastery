# Day 19 — 70-concept revision table
| # | Concept | Interview-ready explanation |
|---:|---|---|
| 1 | Functional requirement | Feature or behavior: answer, propose, stream, execute approved action. |
| 2 | Nonfunctional requirement | Quality, latency, availability, security, cost, resilience. |
| 3 | Workload distribution | Input/output lengths, traffic patterns, concurrency, tasks and tool durations. |
| 4 | Task amplification | User task may invoke many model calls; estimate calls and retries. |
| 5 | Model gateway | Provider abstraction, routing, budgets and approved model access. |
| 6 | API gateway | Public service entry, identity, request policy, quotas. |
| 7 | Data plane | Runtime request execution and tool calls. |
| 8 | Control plane | Deployment, registry, policies, evals, scaling configuration. |
| 9 | Model selection | Match task quality/capabilities/privacy/latency and cost. |
| 10 | Model registry | Versioned approved artifacts and provenance. |
| 11 | Managed service | Provider operates inference infrastructure; check terms, quotas and controls. |
| 12 | Self-hosting | Own model runtime, GPU platform, security, maintenance and cost. |
| 13 | Hybrid routing | Multiple approved model pools with validated compatibility and boundaries. |
| 14 | Interactive pool | Low-latency serving separate from background load. |
| 15 | Async job | Durable task ID, queue, workers, status updates and deadlines. |
| 16 | SSE | One-way event stream for incremental responses. |
| 17 | Admission control | Reject/defer requests exceeding capacity, context, deadline or policy. |
| 18 | Token quota | Per-tenant and per-task consumption limits. |
| 19 | Bounded queue | Fixed maximum queued work; avoid unbounded growth. |
| 20 | Backpressure | Signal overload and slow/reject callers. |
| 21 | Load shedding | Selectively reject excess work while protecting service. |
| 22 | Bulkhead | Isolate failures/traffic by pool, tenant or dependency. |
| 23 | Circuit breaker | Temporarily stop calling unhealthy downstream; controlled recovery probes. |
| 24 | Exponential backoff | Increase retry delay; jitter reduces synchronization; cap attempts. |
| 25 | Retry budget | Restrict amplified retries to protect overall capacity. |
| 26 | Deadline | Time limit for overall task/request; propagate remaining budget. |
| 27 | Cancellation | Stop unnecessary work, reclaim resources, reconcile actions. |
| 28 | Idempotency key | Stable operation identifier to deduplicate safe retries. |
| 29 | Durable checkpoint | Persistent workflow progress used for resume/reconciliation. |
| 30 | DLQ | Quarantine jobs after bounded retry; inspect and controlled replay. |
| 31 | Horizontal scaling | Add independent model replicas. |
| 32 | Vertical scaling | Increase device capacity or capability. |
| 33 | Tensor parallelism | Shard layer operations with communication across GPUs. |
| 34 | Pipeline parallelism | Assign consecutive layers to stages. |
| 35 | Expert parallelism | Distribute MoE experts with routed activation traffic. |
| 36 | Replica | Serving instance, may contain multiple GPUs. |
| 37 | Queue age | Oldest waiting work age; useful overload and autoscaling signal. |
| 38 | HPA | Scales pods from resource/custom/external metrics with adapters. |
| 39 | Node autoscaling | Provisions/removes infrastructure; separate from HPA. |
| 40 | Cold start | Artifact load, GPU init and warmup before readiness. |
| 41 | Startup probe | Wait for initialization before regular health probes. |
| 42 | Readiness probe | Is endpoint prepared to receive traffic? |
| 43 | Liveness probe | Is process healthy enough to continue, else restart? |
| 44 | Graceful drain | Stop admissions, allow bounded existing work, then release. |
| 45 | Failure domain | Components sharing a risk such as AZ/host/network. |
| 46 | N+1 | Enough extra capacity for one component failure; not necessarily AZ loss. |
| 47 | Disaster recovery | Restore service and durable state after major disruption. |
| 48 | RTO | Target time to restore service. |
| 49 | RPO | Target maximum acceptable durable data-loss window. |
| 50 | SLI | Quantitative service measurement. |
| 51 | SLO | Desired SLI target over a window. |
| 52 | SLA | Contractual service commitment. |
| 53 | Error budget | Allowable bad-event fraction under target SLO. |
| 54 | Burn rate | Observed bad fraction divided by allowed bad fraction. |
| 55 | Goodput | SLO-meeting successful requests/time; declare quality and denominator. |
| 56 | Little's law | Stable averages L=λW; no max-concurrency claim. |
| 57 | Tail latency | P95/P99 over declared population; distinct from mean. |
| 58 | RED | Rate, errors, duration for service telemetry. |
| 59 | USE | Utilization, saturation, errors for resources. |
| 60 | Trace | Correlated request path spanning app, model and tools. |
| 61 | Gold dataset | Representative examples with expected behavior and human/deterministic labels. |
| 62 | Canary | Limited candidate traffic and evidence-based expansion/rollback. |
| 63 | Blue/green | Parallel old/new environments with controlled switch. |
| 64 | Shadow | Mirror allowed read-only traffic without side effects. |
| 65 | Grounding | Evidence-backed answers validated against source and task. |
| 66 | ACL-aware retrieval | Filter source data by current user/resource authorization before model. |
| 67 | Least privilege | Give only needed tool/resource permissions; short-lived scopes. |
| 68 | Human approval | Bind risky operation approval to exact target and change. |
| 69 | Cache isolation | Partition compatible cached data by trust/version, prevent leakage and stale ACL. |
| 70 | Cost per successful task | All attributed cost divided by verified correct completed tasks. |
