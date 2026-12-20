# Day 15 — The internal mechanics of causal inference

## 1. Training vs prefill vs decode
Training optimizes weights on data. At inference the weights stay unchanged. Prefill and decode are two execution phases of a causal language model. Prefill processes all available prompt tokens (or chunks thereof), computing the contextual hidden states and each attention layer's projected keys and values. With cache enabled, store these K/V activations. The final valid prompt position's logits predict the first new token. Decoding processes newly selected tokens one or a few at a time, attending to cached history with new queries and adding new K/V.

## 2. Familiar example: "Krishna Allu"
Pretend there are exactly two tokens, with IDs [101,202]. Real tokenization depends on tokenizer and chat template. Batch=1, T=2, hidden width d=4096, heads=32, head width=128, layers=32, vocabulary=50,000. These are hypothetical dimensions; actual model architectures differ.

### Prefill
1. Serialize system/user chat template, tokenize, validate context and mask. IDs tensor shape [1,2].
2. Embedding lookup yields [1,2,4096]; position mechanism (e.g. RoPE applied to Q/K) tracks each absolute position.
3. For layer l, normalized hidden representation X_l projects to Q,K,V; MHA projections [1,2,4096] reshape to [1,32,2,128]. Queries, keys and values are **activation tensors** generated with learned projection weights, not model parameters or raw token embeddings.
4. Causal scaled-dot-product attention: QK^T/sqrt(128), mask future positions, softmax, weighted V. Prompt position 0 attends to itself; position 1 attends to both. Compute output projection, residual/normalization/FFN as architecture prescribes. Repeat each layer.
5. Store every participating attention layer's K and V at prompt positions, with position-aware keys where required (e.g. rotated K). Cache is layer-specific because layer inputs differ.
6. Final hidden state at last valid prompt position → vocabulary projection → [1,50000] logits → decode policy selects first token (e.g. "is").
7. **Selecting "is" does not itself create "is" K/V.** At the end of this prefill, cache still covers the two processed prompt tokens. First emitted token comes from prefill logits; some runtimes fuse scheduling or process selected tokens speculatively.

### Decode loop
1. Feed only new token "is", with past KV state (all layers), correct position=2 (zero-index in the toy unpadded sequence), and appropriate masks for total history.
2. At each layer compute q_new,k_new,v_new for that layer's new hidden vector. Append key/value to the correct cache layer.
3. New query attends against ALL allowed cached keys plus current key and their values, producing contextual output. Shape Q [1,32,1,128], K,V [1,32,3,128], scores [1,32,1,3] for MHA.
4. Complete layer projections, residuals and FFN for this new token; after final layer, vocabulary logits predict second new token, e.g. "an". Cache now covers [Krishna, Allu, is].
5. Feed "an" next and extend cache again. Repeat with EOS/max output/context/time stops. Release request cache when done unless intentionally retained for authorized reuse.

| Forward pass | Input IDs passed | Cache after forward | Newly selected output |
|---|---|---|---|
| Prefill | Krishna, Allu | Krishna, Allu | is |
| Decode 1 | is | Krishna, Allu, is | an |
| Decode 2 | an | Krishna, Allu, is, an | architect |
| Decode 3 | architect | Krishna, Allu, is, an, architect | next token |

For T prompt tokens and G generated tokens, usual single-token loop uses one prefill and G−1 additional decode forwards to emit G (assuming first from prefill, no final extra forward, no speculative/beam variations). Final emitted token may not be cached unless processed later. Plan capacity conservatively for full prompt+output budget.

## 3. Why KV caching is valid
In full causal attention, each position only depends on itself and earlier positions in every layer. Appending later tokens cannot change earlier hidden states or projected K/V for identical weights, inputs, positions, masks and inference configuration. Thus reuse previous K,V exactly up to numerical implementation differences. If prompt contents/position semantics/weights change, invalidate affected prefix/suffix. Bidirectional encoders have different dependency patterns; don't assume same causal reuse. Sliding-window/other attention architectures may have different retention needs.

Why not cache Q? A historical query was used to compute that historical token's output; future tokens need their own Q and historical K/V. Old Q is not required for standard causal incremental attention. The KV cache is not a database, an embedding store, a response cache, training memory, or learned weights. It is temporary inference activations. Storing K/V costs memory and reading them costs bandwidth, but avoids repeating prior projections/attention/FFN computations. Every new token STILL passes through all active layers and attends to allowed past positions. 

Without cache: recompute entire growing prefix at each step (common naive approach). With cache: append new K,V; compute only new position through network (or chunk). Full dense attention score work per prefix has O(T² d) scaling; a single cached step O(T d), where d aggregate head width, ignoring model projections/MLP and batching. Existing K/V must still be read. Prefill processes many positions together and often compute-heavy; decode often memory-bandwidth-heavy especially small batches, but bottleneck depends on hardware, context, batch and kernels.

## 4. Attention shape and memory
Batch B, layers L, Hq query heads, Hkv key/value heads, Dh head dimension, T cached positions per request, S bytes per stored scalar. Typical dense full-attention cache K,V each [B,Hkv,T,Dh] per layer, maybe paged/transposed layout physically. For variable lengths sum cached tokens across active sequences. 
MHA Hkv=Hq; GQA fewer KV heads shared among query-head groups; MQA Hkv=1 (Day 17 depth). Cache stores actual KV heads, not replicated Q heads. GQA may logically broadcast K/V for computation, not necessarily materialize duplicates.
KV bytes = 2 × L × Hkv × Dh × S × total cached tokens. Assumes same geometry/precision all layers, full attention, no sharing or allocator overhead. For heterogeneous/sliding models sum layers separately. Model weight memory is independent of per-request cache; engine workspace, transient buffers, allocator reserves, runtime and fragmentation add overhead. Tensor/pipeline parallelism alters per-device allocation. Attention cache precision can differ from weight precision.

Hypothetical L=32, Dh=128, Hq=32, BF16 KV=2 bytes:
- MHA Hkv=32: 512 KiB/token, 2 GiB per 4096 tokens.
- GQA Hkv=8: 128 KiB/token, 512 MiB per 4096 tokens.
- MQA Hkv=1: 16 KiB/token, 64 MiB per 4096 tokens.
For GQA 8 active sequences × 4096 tokens → 4 GiB raw KV. For variable lengths use sum, not product of max unless padding/static allocation dictates it. Quantized KV (e.g. 8-bit) can reduce raw size, plus metadata and dequantization, quality and hardware tradeoffs; weight-only quantization does not automatically shrink KV precision.

## 5. Cache implementation choices
- Dynamic cache grows as sequence extends; straightforward but naive realloc/copy can be costly.
- Static cache preallocates maximum shape, can support compilation, at cost of idle reserved slots for short requests.
- Paged cache allocates fixed token blocks from a pool and maps logical order to non-contiguous physical blocks.
- Offloaded cache moves some state to slower host memory, reducing GPU pressure but increasing transfer/latency.
- Quantized cache compresses K/V with quality, metadata, kernel and dequantization tradeoffs.
- Sliding window retains recent positions as architecture permits; changing model attention arbitrarily can degrade correctness. Sink/hybrid architectures have special retention.
- Prefix reuse across requests: only exact compatible token prefixes with same model/revision, adapter, position and other inference metadata; never semantic similarity as a shortcut. Prompt prefix reuse reduces repeated prefill, not the cost to generate new tokens from the existing context. Cache hit granularity depends on engine; some reuse complete blocks.

## 6. PagedAttention
Naive contiguous allocation or reservation for max context wastes memory when request lengths vary. Growing contiguous arrays may require copying or suffer external fragmentation. PagedAttention uses fixed-size blocks inspired by OS virtual memory. A logical block table per sequence maps token ranges to physical blocks. Attention kernel reads the K/V blocks via mapping, while logical order and position remain correct. Blocks are allocated on demand, released/reused and may be shared for compatible prefixes or beam candidates with reference counts/copy-on-write. No need for the entire request cache to be physically contiguous. PagedAttention does NOT remove KV memory, change mathematical attention, quantize weights or invent more GPU RAM. Last block can contain unused token slots; fixed-size block pooling reduces external fragmentation but has internal slack, metadata and scheduling costs.
 
Example block size=16 (illustrative, not universal engine default):
A=37 cached tokens maps to ceil(37/16)=3 logical blocks with physical IDs [7,2,9]. Logical block ranges 0–15,16–31,32–47. The last contains 5 valid tokens, 11 unused slots. A 38th token goes to physical block 9 offset 5; the 49th token needs a fourth block. B=20 tokens needs 2 blocks, with 12 slack. With equal-size block pooling, A/B can allocate independent non-adjacent blocks. Releasing A returns its blocks unless referenced by another request. On branching a shared partial block must not be overwritten; use copy-on-write or immutable full blocks.

## 7. Cache lifetime, privacy and invalidation
KV cache can reflect private prompt content; scope to trusted user/tenant and approved access, clear/release at appropriate boundaries, enforce quotas, never use as authorization. Cross-request prefix timing may reveal shared-prefix information; isolate tenants, scope cache identifiers at trusted gateway, disable cross-tenant reuse if needed, and verify backend isolation. A cache salt mitigates some reuse risks but is not sufficient as a security boundary. Retention/eviction and on-demand recompute affect latency. Cache key includes exact token prefix and all factors affecting activations; hash chains preserve prefix dependence. Distinguish KV caching, prefix caching, semantic retrieval cache, full response cache and CPU/GPU data caching.

## 8. Serving architecture
Admission controller estimates token budget and KV space; scheduler batches active requests, prefill and decode, allocates blocks, releases completed/cancelled ones. Continuous batching is scheduling; PagedAttention is memory layout/kernel, distinct but complementary. Chunked prefill splits long prompts into smaller chunks, reducing interference with decoding but may alter TTFT. Disaggregated prefill/decode uses separate GPU pools and transfers KV; trade compute/memory resource match vs transfer bandwidth/latency and extra operational complexity. Track queue, TTFT, inter-token latency/TPOT, throughputs, actual token budgets, free blocks/evictions, cache hit rate, active requests, OOM, GPU usage and goodput under SLO. Day 18 covers serving further.
