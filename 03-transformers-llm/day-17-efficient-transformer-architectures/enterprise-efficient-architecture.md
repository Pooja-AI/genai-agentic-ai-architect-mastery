# Enterprise efficient LLM serving — architecture decisions

```mermaid
flowchart LR
  A[Authenticated requests] --> B[Admission and token budgets]
  B --> S[Batch scheduler]
  S --> C[Attention: model's MHA/GQA/MQA]
  C --> F[Compatible fused/FlashAttention kernel]
  F --> K[Paged KV cache management]
  K --> D[Attention output and residual]
  D --> R{FFN architecture}
  R -->|Dense| E[Single dense FFN]
  R -->|MoE| M[Token router top-k]
  M --> N[Local or expert-parallel dispatch]
  N --> X[Expert FFNs and weighted combine]
  E --> O[Next layer / logits]
  X --> O
  O --> T[Structured generation, validation]
  T --> U[Independent tool policy and approval]
```

Use case: high-concurrency Java vulnerability remediation agent with long repository context. Choose a quality-validated GQA checkpoint for smaller KV cache if appropriate; do not change MHA weights arbitrarily. Verify optimized attention backend/mask/dtype support and compare numerical fidelity. For MoE checkpoint, provision total expert bank (sharded/distributed if needed), estimate per-token active compute and router/communication, profile load skew and capacity, ensure relevant tasks and tool outputs succeed. Combine with quantized weights and cache paging only when compatible; test exact artifact and engine.
 
| Requirement | Decision | Verify |
|---|---|---|
| Context + concurrency | GQA/MQA checkpoint | Head geometry, KV pool, actual quality |
| Long prefill memory | FlashAttention-compatible kernel | Same attention semantics, peak memory, TTFT |
| More capacity per token compute | Sparse MoE candidate | Total weights, active compute, expert traffic, quality |
| Multi-GPU MoE | Expert parallelism + topology | All-to-all bandwidth, hotspots, p95 |
| Mixed precision/quantization | Compatible kernel | Peak VRAM, latency and quality, especially long-context |
| Agentic tool execution | Separate orchestrator/policy | Schema, semantic checks, scope, approval, audit |

Benchmark same inputs, tokenizer/model revision, generation profile, hardware and load; report TTFT, TPOT, P95, throughput/goodput, peak memory, KV occupancy, expert loads and all-to-all. Use quality/safety and schema/tool benchmarks; do not compare just parameter count. Keep reproducible config and fallback/rollback. Router outputs select internal FFNs, not MCP calls or specialist agents. Preserve independent permissions and approval.
