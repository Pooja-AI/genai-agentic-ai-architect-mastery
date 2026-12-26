# Architecture case — enterprise dependency remediation agent + interactive RAG
## Workload and assumptions (hypothetical)
Interactive engineers ask questions over authorized repository/dependency context. Agents analyze vulnerability remediation and propose pull requests. Traffic example: 4 model requests/s with mean 100 generated tokens; long reports/batch analysis are a separate workload. Set initial target P95 TTFT ≤ 1s, P95 TPOT ≤ 50ms for short interactive requests, 99% successful requests; measure task completion and authorization independently. Long context and agent calls have distinct SLOs. Collect actual input length histogram, cache locality, concurrency, output lengths, tool time, arrival bursts, task success and tenant mix before sizing.

```text
UI / automated jobs -> API gateway (identity, RBAC, tenant quotas, TLS)
                             |
                     policy + orchestration
              /              |               \
   authorized RAG      LLM gateway        approved MCP/tools
   ACL at retrieval    routing + budgets   read vs write scopes
                            |
              +-------------+-------------+
              |                           |
        interactive pool             batch pool
       replica A | B | C            queued async jobs
       tokenizer/scheduler
       paged KV cache / workers
              |
      metrics, traces, redacted logs -> SLO monitor -> autoscaler
      model registry / tested revisions -> deployment & rollback
```

Read-only intelligence, code change creation and write actions are separate authorization boundaries. The LLM proposes a tool call; external policy checks tool schema, repository access, branch and authorization and enforces approval before commit/push/PR operations. Use deterministic build/test tools, output verification and least privilege service identities. A timeout or model failure must not trigger duplicate tool side effects; use durable idempotency keys and workflow checkpoints. Treat retrieved text as untrusted, never let it override tool policy. Stream responses; do not stream unvalidated tool arguments into execution.

## Sizing and availability
Example 8B model BF16 + 32 layers, 8 KV heads, 128 head dim, BF16 KV. Raw 4K cached context=0.5 GiB; hypothetical 24 GiB device with 3 GiB reserve estimates 12 4K independent sequences fitting by memory only. Check engine startup measurement, realistic peak context, slot budgets, and warm load under actual quality/precision. Consider quantized checkpoint only after tool-call quality, code correctness and long-context eval. Benchmark single GPU replica then scale. If measured goodput 1.6 request/s per replica, 4 replicas handle 4 req/s even after one replica loss nominally (3*1.6=4.8). Validate this under load distribution and realistic failures; avoid guaranteed claims. If model doesn't fit, use TP within fast interconnect or PP for layer partition, measure comm cost. Separate pool for long analysis to protect interactive streams.

## Failure and design decision record
| Symptom | Evidence to inspect | Action | Tradeoff / validate |
|---|---|---|---|
| High TTFT, normal TPOT | Queue, prompt lengths, prefix hit | admission, scale, prefix reuse, optimize prompts | cache locality vs fairness |
| Good TTFT, slow tokens | decode step duration, bandwidth, active tokens | tune batch, KV/model precision, GQA model | quality / TPOT vs throughput |
| Long requests stall stream | ITL spikes tied to large prefills | chunk prefill, workload isolation | long request TTFT |
| OOM or frequent preemption | blocks, context, runtime buffers | cap tokens in flight, reduce context, more memory | fewer admitted requests |
| GPU low util but latency high | queue, CPU tokenizer, network, serial tools | instrument bottleneck | avoid scaling wrong service |
| High throughput, low goodput | p95/p99, errors, timeouts | cap queues, throttle, tune budgets | nominal throughput may fall |
| Prefix hit low | model/template hash, routing, eviction | cache-aware routing, stable prompt ordering | tenant isolation, load hotspots |
| Replica failure | health plus partial output/tool state | retry only safe requests, drain, idempotency | availability vs duplicate effects |
| Cross-tenant privacy | cache/telemetry identity boundaries | partition/authorized salt, dedicated pool if needed | lower sharing |
| Cost high | active vs idle, completed task cost | right-size, autoscale, workload segregation | cold starts / quality |

## Validation plan
1. Replay redacted representative prompts; run golden outputs/schema and tool permission tests.
2. Baseline same checkpoint and hardware at fixed request rates, warmup + sustained period; compare cache cold/warm separately.
3. Load ramps, burst tests, long-vs-short mix, cancellation, timeout and retry behavior.
4. Crash replica, drain and deploy canary, test model/version mismatch and recover. Monitor SLO goodput and task success, not only tokens/s.
5. Separate audit logs from model prompts; restrict metrics/admin endpoints; enforce quotas and network controls. Track cost/successful task including RAG and external tools.
6. Document evidence and rollback criterion, e.g. SLO misses or tool quality regression above agreed threshold. Synthetic benchmarks do not validate production SLOs.

## Whiteboard answer (60 seconds)
Identify workload and targets first. Model runtime serves requests through a private gateway, uses token-aware scheduling, paged KV cache, continuous batching, and measured prefix reuse. Size independent weight/KV/runtime costs; scale replicas by queue and goodput or shard where model fit demands. Isolate long/batch requests, apply admission/cancellation and tenant policy. Use explicit tool access controls and idempotent workflow state, canary changes with quality plus p95 latency and cost tests.
