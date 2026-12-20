# Day 15 — mock assessment (100 marks)
Attempt before opening answers. Target ≥85. Suggested full exam 40–50 minutes.
| # | Question | Marks |
|---:|---|---:|
| 1 | Explain full prefill pipeline from token IDs to first selected token. | 8 |
| 2 | With two prompt tokens and output "is an architect", trace cache after each forward. | 7 |
| 3 | Why cache K/V, not Q? Why is causal reuse valid? | 7 |
| 4 | State prefill/decode Q,K,V and score shapes for 32-head MHA and T=2→3. | 7 |
| 5 | Calculate attention for q=[1,1], K=[[1,0],[0,1],[1,1]], V=[[1,2],[3,4],[5,6]], Dh=2. | 8 |
| 6 | Derive logical cached vs naive position/attention pair counts for P=4,G=4. | 7 |
| 7 | Compute MHA BF16 KV bytes/token and GiB/4096 at L=32,H=32,Dh=128. | 7 |
| 8 | Compute GQA Hkv=8 and MQA Hkv=1 sizes. | 6 |
| 9 | Size raw independent 4096-token request capacity with 24GiB, 16GiB model reservation, 4GiB overhead. | 7 |
| 10 | Explain paged allocation, block table, slack for 37 tokens and page size 16. | 7 |
| 11 | Compare dynamic, static, paged and quantized/offloaded cache. | 6 |
| 12 | Explain compatible prefix reuse plus privacy and invalidation. | 6 |
| 13 | Compare prefill/decode bottlenecks and TTFT/TPOT. | 5 |
| 14 | Explain chunked prefill and disaggregated serving tradeoffs. | 5 |
| 15 | Design enterprise inference budget/scheduler/monitoring/authorization. | 7 |
| | Total | 100 |

<details><summary>Answer key — open after completing</summary>

1. Template, tokenize, embed/position, each layer's causal attention/FFN, store K/V, final last valid hidden → logits → select.
2. After prefill cache 2 prompt tokens, emit is; process is cache 3, emit an; process an cache 4, emit architect; selected architect not yet cached.
3. Old hidden states causal invariant under same config; future Q attends stored K,V; old Q unused.
4. Prefill [1,32,2,128] Q/K/V, scores [1,32,2,2]; decode Q [1,32,1,128], cache K/V [1,32,3,128], scores [1,32,1,3].
5. Scores [.707107,.707107,1.414214], probs [.248255,.248255,.503490], output [3.510470,4.510470].
6. Cached positions 7, naive 22; cached logical pairs 28, naive 74.
7. 524288 B/token=512KiB; 2GiB per 4096.
8. 128KiB/token, .5GiB for GQA; 16KiB/token, .0625GiB MQA.
9. 4GiB budget, MHA 2, GQA 8 analytical upper bounds (no allocator/extra overhead or SLO).
10. 3 logical mapped physical blocks, 48 slots, 11 unused; allocate/release on demand, correct logical order.
11. Dynamic grows, static preallocates, paged blocks, quantized compresses, offload moves; memory/latency/quality constraints.
12. Exact compatible prefix and metadata, invalidate on changed earlier tokens/model/adapters/etc; tenant isolation, authorized scoping and retention, timing risks.
13. Prefill often compute-heavy, decode bandwidth-heavy; workload-dependent; TTFT first token, TPOT subsequent per output.
14. Chunked prefill interleaves work, TTFT/ITL tradeoff; separate GPU pools need KV transfer, extra complexity.
15. Token quotas/admission, block allocation, scheduling/eviction/cancellation, metrics and load tests, secure scope, independent tool auth/approval, rollback.
</details>
