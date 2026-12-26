# Day 18 — LLM Serving: vLLM, batching, throughput and latency
**Module 03 | GenAI & Agentic AI Architect Mastery | Fundamentals → architect | 180 minutes**

## 1. What is serving?
Training learns parameters; inference keeps weights fixed and predicts tokens; serving turns inference into an available, secure, observable service for many callers. A model checkpoint is not a production service. A runtime loads weights, applies tokenizer/chat template, schedules work, executes GPU kernels, manages sequence state and samples tokens. A platform provides gateway, SLOs, observability, resource isolation, rollout and recovery.

```text
Client -> gateway (auth, quota, timeouts) -> model router
     -> replica API -> tokenizer/chat template -> admission queue
     -> scheduler -> model worker(s) -> logits -> sampler
                 <-> KV block manager
     -> detokenize/stream -> client
Metrics: queue, TTFT, TPOT, memory, errors, goodput -> autoscaler
```

A **model** is learned weights and configuration; **vLLM** is a serving engine, not a new model, fine-tuning technique or agent framework. It provides an OpenAI-compatible HTTP interface for supported models/features, not guaranteed parity with every API behavior. Agent application invokes the endpoint, decides whether to call authorized tools, and loops; vLLM generates model outputs. RAG fetches authorized data before prompt construction.

## 2. Follow one request
A caller sends messages ("Explain Java dependency mediation") and output limit. Gateway validates identity, model permission, message sizes and budget. Runtime applies the model-specific template, then tokenizes to IDs. Admission checks context limit, capacity and deadlines. Scheduler selects tokens to process. Prefill passes the prompt through layers, creating K/V states and logits at the last position. Sampling the final prompt logits produces the first output token; it does not require a separate full-prompt forward pass. Decode reuses cached state and advances one token at a time in ordinary autoregressive decoding. At each step, new K/V states are appended for the input token being processed, attention reads accessible earlier states, and subsequent logits produce another token. Detokenizer emits text chunks; chunks need not equal individual tokens. Stop on EOS, stop rule, cancellation, budget or error; release request block references, and retain eligible cached prefix blocks subject to eviction.

The full prompt and generated-token budget must fit model context. Prefix reuse can skip computation of matched cached prompt blocks; it cannot eliminate all new suffix computation. Do not confuse KV cache with an external conversation database, response memoization or RAG vector database. Previous turns generally need to be sent as model context again unless an application/server explicitly manages equivalent session state.

## 3. Prefill versus decode
| Property | Prefill | Decode |
|---|---|---|
| Tokens processed | Many prompt positions | Usually one new input position per active sequence per step |
| Parallelism | Across prompt positions under causal mask | Across requests; sequential within each request |
| Common bottleneck | Arithmetic on large prompts (workload-dependent) | Memory bandwidth for small batches (workload-dependent) |
| User metric | Queue + prefill + transport contribute to TTFT | Token cadence / TPOT / ITL |
| Optimization | FlashAttention, chunked prefill, prefix reuse | KV layout, GQA, batching, speculative decoding |

For dense full attention, prompt attention arithmetic scales roughly with T² per head. During ordinary cached decode, attention against T past keys scales roughly with T per head per new token. Other layers and hardware change end-to-end scaling. KV cache avoids rebuilding old K/V; it does not remove reads of relevant past keys and values. At high batch sizes decode can become compute-bound. Speculative decoding can verify multiple proposed tokens together; it is not simply parallel independent generation.

## 4. Batching from first principles
### Static batch
Collect requests at the start, run them as a group, and wait until the longest request finishes before admitting the next group. Earlier completed rows can leave unused slots (or wasted padding in simple implementations). Example, 2 slots, output lengths A=2, B=5, C=2 arrives step 2; all prompts abstracted away:
```text
step       0 1 2 3 4 5 6
slot 1     A A - - - C C
slot 2     B B B B B - -
```
### Continuous / iteration-level batching
Revisit active requests each scheduler iteration, refill freed slots without waiting for a whole group, subject to token/memory/deadline budgets.
```text
step       0 1 2 3 4
slot 1     A A C C -
slot 2     B B B B B
```
Toy: both execute 9 useful token steps; fixed 2 slots yield static occupancy 9/14=64.3%, continuous 9/10=90%. This is an illustrative slot utilization, not measured GPU utilization or guaranteed speedup. Real schedulers mix prefill, decode, lengths, token and memory budgets and preempt requests. Static batching can be appropriate for homogeneous offline workloads. Dynamic arrival-window batching usually forms a batch from queue up to a time/size threshold; it does not imply iteration-level replacement.

### Chunked prefill
Split a long prompt's processing into chunks, scheduling some alongside already-active decode sequences. This reduces long-prefill interference with ongoing streams, but too small a budget may stretch prompt processing and worsen TTFT. Check installed engine defaults and tune with real workloads. The vLLM V1 optimization guide describes a decode-prioritizing policy when chunked prefill is enabled; behavior can vary by engine/model/release. Token budget is tokens across a scheduling step, not max context per request; max sequences is a separate control. A toy budget of 512 tokens with 40 one-token decodes leaves at most 472 token positions for prefill that step (ignores architecture details).

## 5. PagedAttention — virtual memory analogy
Day 17 FlashAttention targets IO during attention; PagedAttention targets KV cache placement and access under variable-length requests. Traditional reservation for max output wastes memory. Allocate equal-sized physical blocks on demand; logical sequence positions map to physical blocks:
```text
Sequence A logical blocks: [0, 1, 2] -> physical [5, 1, 7]
Sequence B logical blocks: [0, 1]    -> physical [9, 3]
```
With 16 token positions per block, token index 33 (zero-based) maps to logical block 2 and offset 1; A's physical block is 7. Attention reads the K/V entries in logical sequence order, regardless of physical locations. Equal-size blocks reduce external fragmentation in the block pool; final partially used blocks still waste some slots. Block metadata, allocator buffers and device constraints still cost memory. Reference counting supports shared blocks; copy-on-write is needed for modifying shared mutable state. Release references when requests complete; preemption can discard/recompute state (or swap depending on engine/version). Paging is not automatically CPU disk swap.

Example 3 requests use 17, 31, 50 token positions with blocks of 16: allocate 2+2+4=8 blocks, 128 slots; used=98, wasted=30, utilization=76.56%. Reserving 128 slots per request would consume 384 slots. Compare like-for-like and do not infer actual physical GPU capacity solely from this toy.

## 6. Automatic prefix caching
If many requests reuse a long common system/document prefix (same token IDs, model and relevant context), completed cached full KV blocks can be reused rather than recomputing. A hash of prefix history and block tokens distinguishes identical blocks under different preceding contexts. E.g., full block size 16 and common prefix length 70: four full blocks = 64 potentially reused tokens, if resident and otherwise compatible. The unmatched tail and suffix still need processing. Prefix cache is not semantic similarity, not output caching, and does not directly accelerate generation of all future output tokens; it mainly helps prefill/TTFT. Measure cache hits as reused tokens as well as hit requests, cold vs warm, and eviction. Do not trust untrusted caller-provided tenant salts; isolate cache reuse across trust boundaries, derive partition/salt server-side when supported, and use dedicated pools for required isolation. Pin model, adapter, tokenizer, template and relevant multimodal identity. Cache invalidation on changes. Never cache sensitive generated results across authorization boundaries.

## 7. Speculative decoding
A cheaper draft proposes several tokens, the target verifies proposals in a batch, accepts a compatible prefix, and applies an appropriate correction on rejection. Exact speculative sampling algorithms preserve target distribution under their assumptions; greedy verification agrees with target greedy decoding, while heuristic approaches may differ. Acceptance rate, proposal cost, verifier cost, batch/load and hardware determine benefit. Not universally faster and not synonymous with MoE. Evaluate target quality, latency and throughput, and account for draft weights/state.

## 8. Serving architecture decisions
- Fit model and KV budget on a single GPU if feasible. Replicate for throughput and fault domains. Tensor parallel (TP) partitions operations/weights within layers, requiring collectives; pipeline parallel (PP) places consecutive layers on stages, introducing pipeline bubbles/transfers; expert parallel (EP) places experts across devices with routing traffic. Data-parallel replicas handle separate requests independently. A replica can span several GPUs; replica is not synonymous with GPU. Verify head divisibility, backend support, communication topology and failure handling. KV head replication/sharding and overhead complicate naive per-rank division.
- Quantize model weights to lower static footprint; separately choose supported KV cache dtype and measure quality; do not assume 4-bit weights imply 4-bit cache.
- Scale using queued work (tokens), arrival rate, in-flight tokens, SLO attainment and memory pressure, not only GPU utilization. Keep warmed minimum replicas; loading weights, image pulls and cache warmup take time. Use bounded queues, backpressure (429/503), circuit breaker, admission control by token budgets, cancellation and deadlines. Route long/batch traffic separately from latency-sensitive interactive workloads when needed.
- Consider disaggregated prefill/decode only when interference or resource mismatch justifies complexity; moving KV state requires strong network bandwidth and coordination and can add TTFT. Start simpler first.
- A cache-aware router might prefer a warm replica but must respect queue load and authorization. A replica failure can require replay from context, with idempotency for any downstream tool side effects.
- Streaming improves perceived responsiveness, not necessarily total generation time. Retry before output only when safe; after partial output, avoid invisible replay/duplicates, expose an explicit resume/retry protocol.
- Pin model revision, tokenizer/template, runtime/driver and container. Use golden tests for tool calls, structured output, RAG grounding, security and latency; canary then rollback. Protect all engine/admin endpoints behind private network and gateway, not just API-key middleware; use TLS, identity authorization, tenant quotas, least privilege, logs without secrets, and explicit tool approvals.

## 9. Observability: define before optimizing
| Metric | Definition / why |
|---|---|
| TTFT | Client request send to first streamed content; includes queue, prompt handling, first token, transport |
| ITL | Time between successive streamed outputs; may be chunk-based |
| TPOT | (last output time - first output time)/(N-1), N>1; per-request average |
| E2E | Send to final completion; may include final protocol overhead |
| Request throughput | Completed requests / interval |
| Output throughput | Generated tokens / wall-clock interval |
| Total token throughput | Input plus output tokens / interval (declare counted vs actually processed tokens under prefix cache) |
| Goodput | Requests meeting defined correctness/status and latency SLOs per interval |
| P50/P95/P99 | Distribution percentiles across a declared population and observation window |
| Queue wait | Time between arrival/admission and scheduler start; separate from execution |
| Cache occupancy | Used versus allocatable blocks; not identical to whole GPU memory |
| GPU memory | Weights + KV + activations + workspaces + allocator/graphs + overhead |
| Cache hit rate | Reused prompt tokens / eligible prompt tokens; state denominator |
| Error rate | Failed/canceled/rejected per attempted requests; report separately |
| SLO | Measurable objective, e.g. 95% of successful short prompts TTFT < 1s, plus success target |

TPOT for one output token is undefined, not zero. Tail metrics cannot be found by adding component P95s. Always include timeouts/rejections and latency distributions; define goodput using all attempted traffic and count accepted successful on-time completions. Compare prompt/output distributions, model revision, precision, hardware, concurrency/arrival rate, cache warmth, sampling configuration, time window, seed, and warmup. Use open-loop fixed arrival rate vs closed-loop concurrency intentionally: closed loop can hide queue growth under overload. Report P95/P99, error rate, token throughput, goodput, per-tenant fairness and task quality. Stress and soak tests expose eviction, OOM, leaks and cold starts.

## 10. What does vLLM actually do?
Model checkpoint + tokenizer -> engine workers + GPU kernels; request interface -> scheduler; KV manager -> paged allocation/reuse; sampling configuration -> tokens; streaming -> client. Supported model, hardware and features differ by version. vLLM exposes model-compatible endpoints, not a vector database, agent orchestration service or managed authentication platform. Compare with other engines (e.g. SGLang, TensorRT-LLM) and managed APIs using your own quality and workload benchmarks, operational constraints, portability, data handling, cost and scale.

## 11. Interview answer framework
Start: workload (input/output lengths, concurrency, requests/s, SLO, privacy, quality). Size: weights + KV + runtime, prompt vs decode work, GPU/network. Design: gateway, queue, replica scheduler, paged cache, continuous batching, prefix reuse and optional chunked prefill; replicate or shard based on capacity. Prove: controlled load test, p95/p99 and goodput, cost per successful task, quality/security evaluations. Operate: quotas, isolation, graceful shedding, observability, resilient rollout. Avoid claiming any optimization guarantees faster service.

## 12. Sources and reading (official / primary)
- PagedAttention paper: https://arxiv.org/abs/2309.06180
- vLLM optimization: https://docs.vllm.ai/en/stable/configuration/optimization/
- vLLM online API: https://docs.vllm.ai/en/stable/serving/openai_compatible_server/
- Benchmarking: https://docs.vllm.ai/en/stable/benchmarking/cli/
- Prefix-cache design: https://docs.vllm.ai/en/latest/design/prefix_caching/
- Distributed serving: https://docs.vllm.ai/en/stable/serving/parallelism_scaling/
- GPU installation: https://docs.vllm.ai/en/stable/getting_started/installation/gpu/index.html
- Speculative decoding: https://arxiv.org/abs/2211.17192
