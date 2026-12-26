# Day 18 — 70-concept interview revision table
| # | Concept | Interview-ready explanation |
|---:|---|---|
| 1 | Checkpoint | Weights/config used by inference, not a service. |
| 2 | Inference | Fixed-parameter forward passes and sampling/generation. |
| 3 | Serving | Exposes inference to clients, schedules concurrent work, manages resources. |
| 4 | vLLM | Model inference/serving engine, not an LLM or agent. |
| 5 | Chat template | Formats messages into model-specific tokenizable sequence. |
| 6 | Tokenizer | Converts text/template to vocabulary IDs, used to count context. |
| 7 | Request admission | Checks context, quota, capacity, deadline and supported settings. |
| 8 | Scheduler | Chooses active sequence/token work for each iteration. |
| 9 | Prefill | Processes prompt and builds K/V; last prompt logits can yield first output. |
| 10 | Decode | Advances generated sequence using existing K/V; ordinary generation is sequential per sequence. |
| 11 | Sampler | Chooses token from logits via greedy or sampling policy. |
| 12 | EOS | Token indicating completion, subject to generation settings. |
| 13 | Streaming | Returns incremental chunks, not necessarily exact token boundaries. |
| 14 | Context window | Maximum supported sequence length including input and output budget. |
| 15 | KV cache | Per-layer keys and values of previously processed positions. |
| 16 | KV sizing | 2*L*sum(T)*Hkv*Dh*bytes, before block rounding and sharing. |
| 17 | GQA | Groups queries per KV head; reduces raw KV size relative to MHA. |
| 18 | Weight memory | Parameters times bytes/parameter plus quantization metadata and other tensors. |
| 19 | Runtime overhead | Activations, graphs, kernels, allocator, communication and other buffers. |
| 20 | Quantization | Lower precision representations; separate weight and cache dtype. |
| 21 | Static batch | Cohort held until longest completes in teaching example; idle slots possible. |
| 22 | Dynamic batch | Collects requests up to time/size, may not refill every step. |
| 23 | Continuous batching | Admit/finish requests at iteration granularity within budgets. |
| 24 | Token budget | Limit of aggregate positions processed per scheduling iteration. |
| 25 | Max sequences | Limit on concurrent scheduled sequences, separate from token budget. |
| 26 | Padding | Extra positions added for rectangular batches, potentially wasting work. |
| 27 | Chunked prefill | Schedule chunks of long prompts alongside decode to manage interference. |
| 28 | Head-of-line blocking | Long/slow work delays eligible short work behind it. |
| 29 | Decode priority | Policy favors ongoing decode to protect cadence; starvation must be managed. |
| 30 | PagedAttention | Maps logical KV blocks to noncontiguous physical blocks. |
| 31 | Block size | Token positions per cache block; smaller blocks can reduce tail waste but add overhead. |
| 32 | Block table | Sequence's ordered mapping of logical blocks to physical blocks. |
| 33 | Internal fragmentation | Unused capacity inside allocated blocks, typically final block. |
| 34 | External fragmentation | Free capacity scattered; equal block sizes reduce issue in a block pool. |
| 35 | Reference count | Number of owners of shared physical block; free when no owner/cache holds it. |
| 36 | Copy-on-write | Copy shared state before a mutation instead of corrupting other owners. |
| 37 | Preemption | Interrupt scheduling and reclaim state; restore/recompute by runtime strategy. |
| 38 | Prefix caching | Reuse compatible cached full prefix blocks, primarily reducing prefill. |
| 39 | Cache eviction | Reclaim cached, unneeded blocks when pressure demands. |
| 40 | Cache isolation | Restrict sharing by trust boundary, model/config and compatible identity. |
| 41 | FlashAttention | IO-aware tiled exact attention computation, not a KV allocator. |
| 42 | Speculative decoding | Draft candidates, verify with target; benefit depends on acceptance and cost. |
| 43 | Compute-bound | Limited primarily by arithmetic performance, often prompt work. |
| 44 | Memory-bound | Limited by bytes moved, often small-batch decode. |
| 45 | Arithmetic intensity | FLOPs per byte moved, compare with compute/bandwidth crossover. |
| 46 | TTFT | Send to first output; includes queue and network on client measurement. |
| 47 | ITL | Time between streamed outputs; clarify chunks vs tokens. |
| 48 | TPOT | Per-request (last-first)/(N-1), undefined for N≤1. |
| 49 | E2E latency | Send through final completion, including protocol overhead if measured. |
| 50 | Request throughput | Completed requests per wall-clock interval. |
| 51 | Output throughput | Output tokens per wall-clock interval; not per-user speed. |
| 52 | Goodput | Correct/successful requests satisfying defined latency targets per time. |
| 53 | P95 | 95th percentile of defined latency population; not mean or worst. |
| 54 | SLO | Target percentage or threshold for observable service behavior. |
| 55 | SLA | Contractual commitment with specified terms, distinct from internal SLO. |
| 56 | Little's law | Stable long-term mean in-flight L=arrival rate λ * mean residence W. |
| 57 | Open-loop load | Send at controlled arrival rates without waiting for prior completion. |
| 58 | Closed-loop load | Fixed clients/concurrency send next after completion; can mask overload. |
| 59 | Backpressure | Limit/admit/shed load rather than unbounded queue growth. |
| 60 | Cancellation | Stop unused generation and reclaim request resources promptly. |
| 61 | Tensor parallel | Shard per-layer computation; collectives across devices. |
| 62 | Pipeline parallel | Layer groups on different stages, transfers and pipeline bubbles. |
| 63 | Expert parallel | Distribute MoE experts, route/return hidden activations across devices. |
| 64 | Data parallel replica | Separate model-serving copy; increases independent throughput. |
| 65 | Disaggregation | Separate prompt/decode workers; transfer KV and coordinate. |
| 66 | Cache-aware routing | Route by usable warm prefix plus load/tenant policy. |
| 67 | Autoscaling | Scale on queue, work, memory and SLO; account for warmup and cooldown. |
| 68 | Idempotency | Prevent repeated tool side effects on replay/retry. |
| 69 | Canary | Limited traffic to new version, quality/latency checks and rollback. |
| 70 | Cost per good task | Total cost / correctly and successfully completed tasks, accounting for retries. |
