# Day 17 — 50 interview questions
| # | Question | Interview-ready answer |
|---:|---|---|
| 1 | What is MHA? | Multiple learned Q/K/V subspaces, attention independently per head, concatenate and project. |
| 2 | Why multi-head? | Flexible multiple learned interaction patterns; semantics of heads not predetermined. |
| 3 | Head dimension formula? | Often d_model/Hq with conventional equal head widths. |
| 4 | 4096 width and 32 query heads? | Dh=128. |
| 5 | QKV tensor shape for MHA? | Conceptually [B,Hq,T,Dh] each. |
| 6 | Why cache K/V only? | Future Q uses previous K,V; old Q no longer needed in standard causal inference. |
| 7 | What is MQA? | Multiple Q heads share single K and V head per layer. |
| 8 | Does MQA have one query head? | No, all query heads remain; number of KV heads is one. |
| 9 | What is GQA? | Groups of Q heads share corresponding K,V heads. |
| 10 | 32 Q heads & 8 KV heads? | Four Q heads per KV head. |
| 11 | Which KV head serves Q index 11 in 32/8? | floor(11/4)=2, zero-based contiguous grouping. |
| 12 | GQA groups sequence tokens? | No, it groups attention heads. |
| 13 | MHA and MQA special cases of GQA? | Hkv=Hq and Hkv=1 respectively. |
| 14 | Does GQA reduce logical score head count? | No: attention scores still per Q head, K/V cache smaller. |
| 15 | Can convert MHA to GQA by averaging and deploy unchanged? | Not quality-equivalent generally; architecture and checkpoint adaptation/evaluation needed. |
| 16 | Q/K/V/O projection parameters? | Under d=HqDh, 2d²+2dHkvDh, excluding bias. |
| 17 | KV formula? | 2×L×Hkv×Dh×stored bytes×total cached tokens. |
| 18 | MHA32 vs GQA8 at 4096 BF16, L32,Dh128? | 2GiB vs .5GiB raw per request. |
| 19 | What is physical vs logical head repetition? | K/V logically shared; naive expanded repeat may create copies, efficient kernels avoid. |
| 20 | What bottleneck motivates MQA/GQA? | KV storage and repeated history reads, especially incremental decoding. |
| 21 | What is FlashAttention? | IO-aware tiled exact attention avoids full materialized score/probability matrices. |
| 22 | Does FlashAttention change model weights? | No, kernel algorithm computes same attention definition. |
| 23 | HBM vs on-chip memory? | Large external accelerator memory vs smaller fast local storage/registers/shared memory. |
| 24 | Why avoid T² scores? | Large writes/reads and storage; tile and accumulate. |
| 25 | B1,H32,T4096 BF16 naive score size? | One logical dense matrix across heads = 1GiB. |
| 26 | Is FlashAttention O(T) arithmetic? | No, standard dense exact arithmetic still O(T²Dh) per head; storage/IO improves. |
| 27 | Why online softmax? | Normalize across blocks while tracking global max/denominator/numerator, without full row. |
| 28 | What happens when larger max found? | Rescale earlier denominator/numerator by exp(old max−new max). |
| 29 | How handle causal tile? | Mask future scores; skip fully masked tile rows, avoid invalid all-masked softmax. |
| 30 | Exact means bitwise identical? | Exact real-arithmetic operation; finite-precision order may differ. |
| 31 | FlashAttention vs PagedAttention? | Tiled attention compute/IO vs paged KV allocation/access; complementary. |
| 32 | FlashAttention vs GQA? | Kernel implementation vs learned head geometry. |
| 33 | How choose kernel? | Match GPU, dtype, head dim, mask, shapes and runtime version; profile. |
| 34 | What is MoE? | Sparse routing among learned experts, commonly replacing selected FFNs. |
| 35 | MoE vs dense architecture? | Dense same FFN per token; MoE selects subset of expert FFNs. |
| 36 | MoE expert = independent LLM/agent? | No, internal learned module (often FFN), not full model or external agent. |
| 37 | What is router? | Learned projection of hidden token into expert scores; selects top-k. |
| 38 | Top-k routing gates? | Often normalize selected scores then weighted sum expert outputs; variants differ. |
| 39 | Active vs total params? | Active per token subset; total includes all expert weights plus shared model. |
| 40 | Mixtral example? | Paper reports 8 FFN experts/top2, ~47B total/~13B active per token. |
| 41 | Does k/E reduce all model compute by same ratio? | No, shared attention/router, actual expert dimensions, dispatch and kernels matter. |
| 42 | What is expert capacity? | Token assignment budget for a batch/expert; formula/overflow policy varies. |
| 43 | Why load balancing? | Prevent hotspots/collapse/underutilization, train/use experts more evenly. |
| 44 | What is auxiliary balancing loss? | Encourage balanced routing, e.g. align dispatch fractions and avg router probabilities. |
| 45 | What is expert parallelism? | Distribute experts across devices, route activations to assigned experts, combine outputs. |
| 46 | Why all-to-all? | Different tokens select experts on different ranks; exchange activations/results. |
| 47 | How capacity limits affect quality? | Dropped/rerouted assignments can affect output/training; test actual policy. |
| 48 | Does MoE always need less GPU memory? | No: total expert weights typically provisioned; shard/quantize if supported. |
| 49 | How choose enterprise efficient model? | Benchmark checkpoint quality + KV memory + kernel + expert load/communication at SLO. |
| 50 | MoE router vs agent orchestrator? | Router selects internal neural FFNs; orchestrator handles explicitly authorized external tools, validation and approval. |
