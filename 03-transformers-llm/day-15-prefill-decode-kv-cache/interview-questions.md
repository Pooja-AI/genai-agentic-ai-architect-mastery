# Day 15 — 50 interview questions
| # | Question | Interview-ready answer |
|---:|---|---|
| 1 | What is prefill? | Process prompt positions through layers, build KV when enabled, obtain first next-token logits. |
| 2 | What is decode? | Process newly selected tokens incrementally, reuse historical K/V, generate further tokens. |
| 3 | Is first output token made during prefill or decode? | Its distribution comes from the last valid prompt position in ordinary prefill; selection yields first token. |
| 4 | Is first output token's KV already cached? | Not merely because it was sampled; it must be processed in a subsequent forward. |
| 5 | How many decode forwards for G outputs? | Typically G−1 after prefill, no extra final forward; variations for speculative/beam. |
| 6 | What is KV cache? | Per-layer key/value inference activations of processed positions used by future attention. |
| 7 | Is KV stored model knowledge? | No. Temporary context-dependent activations; parameters remain static. |
| 8 | Why can past K/V be reused? | Causal mask prohibits later tokens influencing earlier states with same prefix/model/positions. |
| 9 | Why not cache queries? | Future tokens require their own Q against past K/V; past Q no longer needed. |
| 10 | What is key? | Projected representation used in similarity scores with query. |
| 11 | What is value? | Projected representation weighted to form attention output. |
| 12 | What is query? | Current-position projection that scores accessible keys. |
| 13 | Attention formula? | softmax(QKᵀ/√Dh+mask)V. |
| 14 | Why scale by sqrt(Dh)? | Controls dot-product magnitude and softmax saturation. |
| 15 | Cache shape? | Per-layer K and V commonly [B,Hkv,T,Dh], physical layout may differ. |
| 16 | Prefill score shape? | [B,Hq,T,T] conceptually; kernel needn't materialize matrix. |
| 17 | One-token decode score shape? | [B,Hq,1,past+1]. |
| 18 | Why cache per layer? | Each layer has distinct context-transformed hidden states and projections. |
| 19 | What about position offset? | New positions must follow processed prefix; align masks and cache slots; model-specific. |
| 20 | Does cached decode skip Transformer layers? | No, new token runs all required layers; old positions aren't re-forwarded. |
| 21 | Does caching remove attention cost? | No, current query still attends allowed history and loads past K/V. |
| 22 | Attention complexity without/with cache? | Naive growing-prefix full attention O(T²d) per step vs single cached O(Td); other ops remain. |
| 23 | Why prefill often compute-heavy? | Many prompt tokens processed concurrently, large matrix operations; workload-dependent. |
| 24 | Why decode often bandwidth-heavy? | Repeated weight/cache reads with few new tokens per step; hardware/batch/context matter. |
| 25 | KV memory formula? | 2×L×Hkv×Dh×bytes×total cached tokens, homogeneous full attention. |
| 26 | Why factor 2? | Key and value each stored. |
| 27 | Why use KV heads not query heads? | Physical cache stores K/V heads; GQA/MQA share across query heads. |
| 28 | 32 layers/32 KV heads/128/BF16 size per token? | 524288 bytes = 512 KiB. |
| 29 | Same case at 4096 tokens? | 2 GiB MHA raw cache per sequence. |
| 30 | GQA 8 KV heads at 4096 tokens? | 0.5 GiB raw, 4× reduction vs 32 KV heads. |
| 31 | MQA? | One KV head shared across query heads; 64 MiB at example geometry/context. |
| 32 | Does quantizing weights shrink KV automatically? | No; KV dtype is separately configured. |
| 33 | Static vs dynamic cache? | Preallocated max shape vs grows; memory/compilation/reallocation tradeoffs. |
| 34 | Quantized/offloaded cache? | Reduce GPU footprint via compression or host storage; overhead/quality/latency trade-offs. |
| 35 | What is PagedAttention? | Attention over cache blocks mapped from logical to physical locations, inspired by OS paging. |
| 36 | Why use fixed-size blocks? | Allocate/release on demand, reduce contiguous reservation/copy and external fragmentation. |
| 37 | Block table? | Maps sequence logical token block index to physical cache block. |
| 38 | At block size 16, 37 cached tokens? | ceil(37/16)=3 blocks, 11 unused slots. |
| 39 | Does paged cache remove all waste? | No, tail slack, pool metadata and other overhead remain. |
| 40 | What is copy-on-write? | When sharing a partial block, allocate private copy before divergence to prevent overwrite. |
| 41 | Prefix caching vs KV caching? | Standard KV reuse within request; prefix caching can share exact compatible prompt blocks across requests. |
| 42 | Can similar text reuse prefix cache? | Not reliably; exact token/position/model/adapter compatibility required. |
| 43 | How protect cross-tenant cache? | Authorized namespace/isolation, avoid unauthorized reuse, scoped salt/IDs, retention policy; salt alone not security boundary. |
| 44 | Continuous batching vs PagedAttention? | Scheduling versus cache layout/attention memory mechanism. |
| 45 | Chunked prefill? | Split long prompt into chunks for scheduling; adjust masks/cache, trade TTFT and interference. |
| 46 | Disaggregated prefill/decode? | Separate GPU pools with KV transfer; resource tradeoff vs network overhead. |
| 47 | TTFT vs TPOT? | Request-to-first-token vs subsequent token timing; specify measurement convention. |
| 48 | How estimate GPU concurrency? | Reserve model/workspace/headroom, divide remaining KV budget by measured per-request cache incl. length/blocking/SLO. |
| 49 | What happens on request cancel/EOS? | Release/refcount blocks or authorized retention; scheduler stops appropriately. |
| 50 | Design enterprise serving? | Context/output budgets, versioned compatible caches, block pool/scheduler, tenant isolation, monitoring, validate quality, load test and rollback. |
