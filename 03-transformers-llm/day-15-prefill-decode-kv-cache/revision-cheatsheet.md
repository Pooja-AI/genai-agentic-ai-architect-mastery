# Day 15 — 70-concept revision cheat sheet

| Concept | Meaning/formula | Key distinction |
|---|---|---|
| Inference | Compute with fixed weights | No optimizer |
| Prefill | Process prompt tokens | Can create KV; first logits |
| Decode | Process newly selected tokens | Reuses KV |
| First output token | Selected from last prompt logits | Not cached until forwarded |
| Token ID | Discrete vocabulary unit | Not vector |
| Embedding | Lookup learned vector | Not key/value itself |
| Position | Order-dependent signal | Align cache positions |
| RoPE | Rotate Q/K by position | Store appropriate positioned K |
| Causal mask | Block future positions | Enables past invariance |
| Query Q | Current attention lookup vector | Old Q not cached |
| Key K | Similarity projection | Stored per position/layer |
| Value V | Weighted content projection | Stored per position/layer |
| QK dot | Similarity scores | Not final vocab logits |
| Scale | Divide by √Dh | Stability |
| Attention softmax | Normalize over allowed positions | Not vocabulary distribution |
| Attention output | Weighted V | Feeds next operations |
| Output head | Project hidden→vocabulary logits | After layers |
| KV cache | Temporary K,V activations | Not parameters |
| Layer-specific cache | Separate per attention layer | No sharing across layers by default |
| MHA | Hkv=Hq | More KV memory |
| GQA | Fewer KV heads than Q heads | Shared KV per group |
| MQA | One KV head | Small cache |
| Head dimension | Dh per attention head | Often d/Hq |
| Prefill Q | B×Hq×T×Dh | Multiple query positions |
| Decode Q | B×Hq×1×Dh | Single new query |
| KV shape | B×Hkv×T×Dh | Each K and V |
| Prefill scores | B×Hq×T×T | Conceptual matrix |
| Decode scores | B×Hq×1×(past+1) | History still read |
| Append KV | New token's K and V | Position offset must match |
| No-cache forward | Recompute growing prefix | Repeated old work |
| Cached forward | Process new chunk | Must still run layers |
| Attention complexity | Full O(T²d), cached step O(Td) | Not total measured latency |
| Prefill workload | Often compute-heavy | Profile |
| Decode workload | Often bandwidth-heavy | Profile |
| KV formula | 2 L Hkv Dh S × tokens | Full homogeneous cache |
| Bytes per element | BF16/FP16 =2 | KV dtype separate |
| MiB/GiB | Binary 2^20/2^30 | Not decimal MB/GB |
| MHA example | 512 KiB/token | 32 layer,32 KV,128,BF16 |
| GQA example | 128 KiB/token | 8 KV heads |
| 4096 MHA | 2 GiB per request | Raw cache only |
| 4096 GQA | .5 GiB per request | Raw cache only |
| Variable lengths | Σ cached tokens | Not always padded max |
| Weights memory | Persistent model weights | Not KV |
| Runtime reserve | Activations/workspace/overhead | Measure |
| Capacity estimate | Remaining KV budget / request | Upper bound |
| Dynamic cache | Grow with token count | Allocation/copy tradeoffs |
| Static cache | Preallocate capacity | Idle slots vs compile |
| Paged cache | Fixed token blocks | Noncontiguous physical |
| PagedAttention | Read mapped blocks in attention | No new math/quantization |
| Logical block | Sequence-relative token range | Ordered |
| Physical block | Pool location | May not be contiguous |
| Block table | Logical→physical map | Correct order |
| Block size | Tokens per block | Engine-specific |
| Tail slack | Last partial block slots | Internal fragmentation |
| External fragmentation | Free memory gaps | Pooling helps |
| Copy-on-write | Copy before shared block mutation | Protect branches |
| Refcount | Track block users | Free when no references unless retained |
| Prefix cache | Reuse compatible exact prefixes | Reduce repeat prefill |
| Cache key | Token prefix + model/config metadata | No semantic approximate reuse |
| Invalidation | Changed prefix/weights/position | Recompute affected suffix |
| Cache privacy | Contains context information | Isolation and retention |
| Offload | Move state to CPU/other tier | Transfer cost |
| Quantized KV | Compress activation storage | Quality/kernel overhead |
| Sliding window | Keep architecture-permitted history | Not arbitrary truncation |
| Continuous batching | Schedule active requests | Not layout |
| Chunked prefill | Split long prompt processing | TTFT/ITL tradeoff |
| Disaggregation | Separate prefill/decode pools | Transfer KV |
| TTFT | Request to first token | Queue and prefill |
| TPOT/ITL | Subsequent timing | Define metric |
| Goodput | Requests meeting SLO | Not raw throughput |

## Formula cards
| Formula | Worked result |
|---|---|
| Attention | softmax(QKᵀ/√Dh + M)V |
| Single query example | output [3.51047,4.51047] |
| KV bytes/token | 2×L×Hkv×Dh×S |
| 32-layer MHA BF16 | 512 KiB/token, 2 GiB/4096 |
| 32-layer GQA Hkv=8 | 128 KiB/token, .5 GiB/4096 |
| MQA Hkv=1 | 16 KiB/token, 64 MiB/4096 |
| Cache positions P=4,G=4 | 7 vs 22 uncached |
| Logical attention pairs | 28 vs 74 uncached |
| Block count | ceil(37/16)=3, slack 11 |
| Latency example | 200+99×20=2180 ms |
