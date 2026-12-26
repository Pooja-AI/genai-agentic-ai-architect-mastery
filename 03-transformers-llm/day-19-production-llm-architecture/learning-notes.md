# Day 19 — Production LLM architecture and scalability
**Module 03 | GenAI & Agentic AI Architect Mastery | 180 minutes | Fundamentals to architect**

Day 18 showed how a single engine manages tokens and KV blocks. Day 19 turns that engine into a secure, scalable, available application. The aim is design reasoning and measurable tradeoffs, not memorizing cloud products.

## 1. Begin with the workload, not the tools
Requirements: interactive vs asynchronous; arrival rate and bursts; input/output token distributions (p50/p95/max); model calls per task and retries; tenant count and fairness; streaming and tool actions; quality/grounding and allowed degradation; privacy/residency; availability, RTO/RPO, SLO; budget and available GPU types. Clarify units: user sessions, tasks/s, model requests/s, active sequences and tokens/s are distinct. A request may fan out into several model calls, and a long-lived user may make no current request.

Functional goals: answer authorized questions, return sources, propose actions, perform only explicitly permitted tasks; cancellation and durable status. Nonfunctional goals: availability, latency, throughput, quality, safety, reliability, auditability, recoverability and cost. Define target per workload class, not one blanket latency for chat and a 20-minute build.

Example: 3 user tasks/s, average 4 model calls/task including expected retry amplification, yielding 12 model calls/s on average. 1,200 average input and 150 average output tokens/call. 14,400 input and 1,800 output tokens/s offered; do not treat combined throughput as equivalent compute. Interactive model SLO: P95 TTFT ≤1s and P95 TPOT ≤50ms, at least 99% valid requests successful. Distinct application target: at least 95% correctly completed authorized tasks, approved by representative evaluation. All values illustrative, measured against actual traffic later.

## 2. Reference architecture
```text
                          Clients / UI / service
                                   |
                    CDN/WAF where appropriate + load balancer
                                   |
                    Identity-aware API gateway / quotas
                                   |
                       Application / agent orchestration
                      /              |                \
         authorized retrieval     Model gateway       Tool policy
         ACL + citations          router / limits      approver / executor
              |                      |                      |
         vector + source        +----+----+            MCP tools / APIs
         stores                 |         |            idempotency ledger
                           Interactive   Async batch
                           GPU pool      queue + workers
                           zone A/B/C    zone A/B/C
                             vLLM or managed service
                                   |
                        token streams / result service

Durable DB: tasks, state, permission decisions, workflow checkpoints
Control plane: model registry, pinned artifacts, prompt versions, eval datasets,
CI/CD, autoscaling, monitoring, audit, secrets and configuration
Telemetry: trace correlation, metrics, redacted structured logs -> alerts
```

**Data plane** handles live requests and execution. **Control plane** changes config/versions, deployment, scaling policies, model approvals and evaluation. Separate privileges and blast radius. Model gateway abstracts model provider selection, normalizes supported contracts, enforces budgets, traces requests, controls retries/fallback; it is not the same as the public API gateway or agent workflow. Keep GPU endpoints private, authenticated between services; protect every admin/metrics endpoint. Gateway can be a service/library, pick complexity based on needs. Identity and ACL must flow independently of user-provided prompt.

## 3. Request lifecycle and agent state
1. Authenticate and authorize caller, validate message and request size. Generate scoped request/task correlation ID and idempotency key for action.
2. Classify task and select route based on allowed model capability, region, complexity, health, latency and budget. Use actual eval evidence, not LLM self-confidence alone.
3. Retrieve authorized sources (document/row ACL before data reaches model), optionally rerank and budget prompt tokens. Separate trusted instructions from untrusted retrieved text; injection defenses independent of model.
4. Invoke model endpoint with pinned model/template, output schema, timeout, max output and context. Admission checks queue capacity, deadlines and tokens in flight; fair scheduling.
5. Serving engine applies tokenizer, prefill, KV block allocation, decode/stream. Continuous batching, GQA, prefix cache and chunked prefill per Day 17–18; configure and benchmark.
6. Agent validates output format and grounding. Tool call is a proposal, not permission: validate schema, allowlist, resource/tenant/branch, scopes and policy; require human approval for risky writes; tools implement least privilege.
7. Store durable task state and checkpoint before irreversible actions. Use per-operation idempotency keys, transactional outbox where applicable and reconcile ambiguous failures, e.g., query existing PR before retrying.
8. Enforce overall limits (tokens, iterations, wall-clock, dollars, tool calls), stop/cancel and reclaim resources. Return result and provenance/audit reference. Privacy-filter logs.

Transport can stream text via SSE, WebSocket or gRPC depending on needs; HTTP SSE is often sufficient for one-way text. A streaming client disconnect should cancel upstream if safe; do not cancel a side effect halfway without reconciliation. Do not automatically retry a partially streamed answer as if it never happened. Async: POST task -> accepted + task ID; queue worker claims task with lease, status poll/notification; at-least-once delivery means dedup, bounded retry, DLQ/quarantine. Exactly-once side effects require idempotent external semantics or explicit reconciliation, not queue marketing.

## 4. Managed API vs self-hosted inference
| Decision | Managed foundation model service | Self-hosted runtime |
|---|---|---|
| Operations | Provider owns much serving infra | Own driver, GPUs, runtime, upgrades, capacity |
| Control | Model/config/service features vary | Choose checkpoint, kernels, quantization and scheduling |
| Cost | Often per token or reserved throughput | GPU/CPU/storage/network/idle/engineering |
| Privacy | Review service terms, retention, residency and access | Control private deployment but still accountable for leakage |
| Scaling | Quotas, provisioning, regional support | Capacity, node pools, rollout and topology |
| Availability | Verify provider guarantees/limits | Build and test failover and redundancy |
Use managed API when delivery speed/operational simplicity dominate, self-host where control or utilization warrants—and verify with representative quality and cost. Hybrid can be useful; fallback only to policy-approved compatible models/regions. Never assume model deployment alone satisfies privacy, or that open weights are always cheaper.

## 5. Scaling dimensions
- Horizontal scaling: add replicas of whole serving model (each may contain multiple GPUs). Good for independent traffic, zone resilience. Weight memory replicated; warmup and cache cold start.
- Vertical scaling: bigger GPU, higher-bandwidth device, more VRAM; finite limits and cost.
- Tensor parallelism (TP): shard layer computations across devices with collectives. Pipeline parallelism (PP): partition layers, transfers and pipeline bubbles. Expert parallelism (EP): shard MoE experts, communication and load imbalance. Use fast local links; verify model backend and head sharding; TP/PP are not replicas.
- Independent batch and interactive pools: long jobs can starve interactive streams even with continuous batching. Set per-pool budgets/priority; avoid starvation. Queue async builds outside GPU request slots.
- Prefill/decode disaggregation: separate resource pools if interference and profiling justify extra KV transfer/network complexity.
- Stateful KV resides with runtime replica. Durable agent conversation/state elsewhere. Route for warm cache plus load; sticky routing may improve locality but can hotspot. On failure retry only safe inference from durable context; KV can be recomputed, external actions cannot be blindly repeated.
- Kubernetes HPA can use custom/external metrics through configured adapters. Pod scaling and GPU node scaling are separate loops. Model loads may take minutes, so warm minimum replicas and GPU capacity, predictive provisioning for known bursts and scale-down drain. Use queue age, pending tokens or normalized demand, cache pressure and SLO metrics; CPU/GPU percent alone is inadequate. Do not blindly set target based on minute-level p95, which is noisy/delayed.

## 6. Admission, scheduling and overload
Bound request size, prompt and output length, per-tenant requests/tokens, total in-flight cache budget, queued requests/tokens and deadline. Estimate cost using both prefill and decode; fairness by tokens or weighted classes; reserved capacity for critical users if required. Load shed with 429/503 and Retry-After where appropriate, never silently drop. Queue with deadlines. On upstream congestion use circuit breaker and capped exponential backoff with jitter for transient safe failures; retry budgets prevent amplification. Separate default and long requests. Under high load, do not route to a cheaper weak model unless it is evaluated and approved for that class. Distinguish demand, admitted rate, completed rate, goodput and rejected attempts—don't hide failures.

## 7. Reliability, availability and disaster recovery
Redundant gateway, orchestration, identity, durable state, retrieval and serving replicas across independent failure domains. Spread replicas across zones, provision zone-loss reserve and verify regional capacity, dependencies and networking. Kubernetes startup probe allows model initialization; readiness indicates able to take traffic; liveness detects stuck process, not ordinary overload. Unready/draining replicas leave routing; allow in-flight requests to finish within bounded grace, cancel as needed. Pod disruption budget only mitigates voluntary disruption, not every failure, and does not ensure capacity. Use health checks, circuit breakers, timeouts (per call < workflow deadline), bulkheads, fallback, idempotency, checkpointing. Avoid cascading failures and retry storms.

RTO = acceptable time to restore service; RPO = acceptable durable data loss interval. Ephemeral KV cache may be rebuilt; tool execution ledger and approvals require durable recovery. Multi-zone handles many zone issues but not all regional failures. Regional DR only if required, with backups, replicated state, legally approved failover destination, recovery tests. Distinguish actual recovery measurements from targets. Single provider dependencies and correlated failure break simplistic independence formulas.

## 8. SLI, SLO, SLA and error budget
SLI quantitative measurement (successful eligible requests / attempts). SLO target for SLI over time (99.9% per 30 days). SLA contractual commitment. Error budget is allowable bad fraction (1-SLO). Example 1,000,000 valid attempts and 99.9% target: 1,000 bad attempts allowed. If 500 fail in 50,000 recent attempts, observed error rate 1%, burn rate 10× relative to 0.1% budget. Use fast/slow burn alerts, evaluate denominator, low traffic, missing and timeouts. For latency SLOs, count eligible requests meeting threshold, with explicit rules; never exclude valid failures just to improve metric. Separate model service SLOs from task success, human approval time and safety outcomes.

## 9. Observability and LLM evaluation
Metrics (aggregates) track RED: rate/errors/duration, and USE for hardware (utilization/saturation/errors). Model runtime: queue age/depth, request waiting/running, token rates, TTFT/TPOT/ITL/E2E p50/p95/p99, KV block occupancy, prefix reuse, preemptions, GPU bandwidth/memory, load/cold start. App: task success, retrieval recall/groundedness, schema/tool exactness, false refusals, hallucination rate with adjudication, human approval, denied actions, workflow iterations, cost per success. Traces correlate gateway, retrieval, model and tools across a task; logs store IDs, model/prompt/config versions, latency/results without unnecessary personal data, secrets or raw prompts. Use sampling/redaction and retention/tenant policy; avoid high-cardinality labels like request ID in metrics. OpenTelemetry signals and engine metrics can be correlated but do not replace assessment.

Golden test suite: representative domains, hard/edge prompts, permission/negative tests, injection and data leakage tests, structured-output schema, tool action correctness, retrieval groundedness, quality thresholds, latency under traffic and cost. Judge models are noisy and may be biased; calibrate with human review and deterministic task assertions. Synthetic random prompts measure serving, not relevance or task quality. Compare exact versions of model, tokenizer, template, sampler, RAG index, tools and engine. Baseline seed, prompt/output mix, cache temperature, hardware, concurrency / rate, warmup. Evaluate slices and confidence intervals, not only aggregate.

## 10. Deployment and inference lifecycle
Pin model artifacts, tokenizer, prompt templates, quantization, runtime/image digest, GPU driver compatibility; maintain provenance and license. Scan and approve supply chain; avoid arbitrary remote code execution when loading untrusted checkpoints. Use infrastructure as code, CI preflight, offline eval, performance/load/regression tests, then staging. Blue/green keeps old and new environments ready for switch (cost doubles during overlap). Canary gradually sends a small slice (sticky/hash or randomized with cohort control) and expands only when sufficient quality, latency, failure, safety evidence. Shadow mirrors eligible sanitized read-only requests to candidate, never performs real duplicate tools, and may add cost. Rollback pin old approved bundle including prompt/tool schema contracts; DB migrations backward-compatible. Freeze releases if error budget burned or serious safety issue. Keep alarms independent of new release. Test cancellation and failover.

## 11. Caching, optimization and cost
- KV prefix cache: reuses exact compatible prefix computation; partition by trust boundary, safe cache namespaces. Not output caching. Cache hits depend on token IDs/template/model/adapter and residency.
- Retrieval cache: cache retrieval results only under ACL/identity/index revision and TTL; invalidate on revocation. Exact response cache: only deterministic enough, permitted, context/version/schema/keyed, no cross-tenant sensitive data. Semantic cache: similarity reuse risks wrong or stale answers; evaluate heavily. Do not cache dynamic authorization decisions as if permanent.
- Prompt length control: fit relevant evidence, summarize approved context with validation, top-k retrieval tuning, avoid unnecessary system prompts/looping. Quantization and smaller models only after quality/safety tests. Cap iterations/time/tokens and route tasks by measured complexity and capabilities. Model weight memory and KV memory separate. Batch scheduling and speculative decoding are workload-dependent.
- Track total cost: GPU replica hours + idle + CPU + storage + retrieval + network + provider tokens + monitoring + engineering + retries. Allocate shared overhead; measured cost per successfully completed task matters more than price per token. Per-token billing may have different input/output/cache rates; use actual provider/service agreements and usage. Use hypothetical rates only for practice.

## 12. Security and governance
Risks: prompt injection (user/retrieved/tool inputs), sensitive disclosure, excessive agency, unsafe output handling, resource abuse, supply chain, tenant side channels. Defenses: authenticate at boundary, authorize in backend and tool, ACL-aware retrieval, minimal context, encryption, network isolation, least-privilege scoped credentials, server-side schema/data validation, sandbox tools, human approval sensitive writes, rate/token/time quotas, audit policy, secrets vault, controlled egress, cache isolation, tests and incident response. Output is untrusted: do not execute generated commands, SQL or URLs unsafely; parameterize and apply allowlisted operations. Do not rely on prompt alone or on a filter/guardrail to guarantee safety. For vulnerability agents, enforce repo+branch read/write policies; separate build environment and credentials; approval binds repo/branch/diff/operation, changes invalidate approval; check idempotency on PR open. Production security needs organization-specific threat model and review.

## 13. AWS mapping (conceptual, choose service after constraints)
| Layer | Example AWS capability |
|---|---|
| Public entry | API Gateway or ALB + WAF where appropriate |
| Orchestration | ECS/EKS, Lambda or Step Functions based on workload/time limits |
| Managed inference | Amazon Bedrock supported models and features, or SageMaker AI managed hosting |
| Self-host model | GPU EC2 / EKS node pools with supported runtime |
| Async | SQS + workers / Step Functions |
| Durable workflow | DynamoDB or RDS, S3 artifacts |
| Retrieval | OpenSearch or other authorized vector + source storage |
| Auth/secret | IAM roles, identity provider, Secrets Manager, KMS |
| Observability | CloudWatch and OpenTelemetry/compatible backend |
Validate quotas, regional availability, feature support, network, licensing and price for actual deployment. Architecture is illustrative, not a deployed AWS stack; do not assume all APIs are interchangeable. For Kubernetes, configure secure service identities and network policies, autoscaling adapters, GPUs, topology spread and graceful drain as implementation-specific work.

## 14. Design answer for interviews (90 seconds)
Clarify tasks, distribution, allowed models/data, SLO and quality, traffic and budget. Derive requests and token demand, benchmark goodput per replica under actual prompt mix, reserve headroom and zone-failure capacity. Use gateway, isolated model pools, admission and secure durable agent state; distinguish runtime and tool boundary. Leverage vLLM batching/cache/quantization only after profiling. Deploy across failure domains, warm replicas, backpressure, cancel, idempotent retries, canary and rollback. Trace P95 and goodput, evaluate quality, authorization and cost per successful task. Explain tradeoffs and validation; don't guarantee performance from theoretical math.

## Primary reading
- AWS Generative AI Lens: https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/generative-ai-lens.html
- AWS Agentic AI Lens: https://docs.aws.amazon.com/wellarchitected/latest/agentic-ai-lens/agentic-ai-lens.html
- vLLM metrics: https://docs.vllm.ai/en/stable/usage/metrics/
- Kubernetes HPA: https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/
- Kubernetes probes: https://kubernetes.io/docs/concepts/workloads/pods/probes/
- SRE Workbook alerting on SLOs: https://sre.google/workbook/alerting-on-slos/
- OWASP GenAI Security Project: https://genai.owasp.org/
- OpenTelemetry signals: https://opentelemetry.io/docs/concepts/signals/
