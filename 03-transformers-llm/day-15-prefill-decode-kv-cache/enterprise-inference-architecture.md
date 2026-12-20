# Enterprise inference — serving with KV management

```mermaid
flowchart LR
  A[Client] --> G[Auth, quotas and context budget]
  G --> Q[Request scheduler]
  Q --> P[Prefill or prefix cache lookup]
  P --> K[Layer KV block pool and tables]
  P --> S[First token selection]
  S --> D[Decode scheduler]
  K --> D
  D --> O[Output token selection and streaming]
  O -->|Continue| D
  D -->|Append KV| K
  O -->|EOS / limit / cancel| R[Release or authorized retention]
  R --> K
  D -.-> M[TTFT, TPOT, blocks, goodput, OOM]
```

Scenario: internal GenAI remediation assistant sends long code/docs or dependency graphs and generates structured plans. Different prompt lengths, response lengths and priorities compete for GPU memory. Shape memory by model geometry, maximum context and distribution, not just parameter count. 
- Use reliable prompt/template budgets and retrieval filtering; don't allow arbitrary context growth. Reserve enough capacity/generated tokens or use safe preemption/admission policies.
- Prefix-cache stable approved system templates across authorized requests only if exact model/template/context namespace match. Long repo-specific contexts should stay scoped to authorized principals. Avoid cross-tenant reuse/timing risks; dedicated instances if strict isolation is needed.
- Use block allocation, release on finish/cancel, scheduler token budgets, monitoring. Estimate p95 active tokens, not just requests/min.
- Choose chunked prefill or disaggregated prefill/decode only after load tests; transfer bandwidth and cache compatibility matter.
- Ensure structured tool outputs validated before execution. KV caching is not a policy control. Do not stream partial tool calls to executor. Maintain separate approval, auth, sandbox and audit.
- Keep batch size, output cap, context length, quantization and cache dtype explicit in experiments. Test cache/no-cache equivalence and prefix/position invalidation.
- Monitor TTFT distributions, TPOT/ITL, P95 completion time, cache block occupancy/hit rate, evictions/preemptions, GPU memory/bandwidth, queue, throughput and goodput. Measure cold/warm separately. Roll back engine/config changes if quality or SLA regresses.

Illustrative sizing: 24 GiB GPU reservation 16 GiB model +4 GiB workspace/guardrails leaves 4 GiB KV. 32-layer GQA (8 KV heads ×128 ×BF16) .5 GiB for 4096 active tokens per request; analytical upper bound eight such independent requests. Real service may require fewer due to other overhead and throughput/latency; don't commit concurrency until profiling, benchmark and reserve headroom.
