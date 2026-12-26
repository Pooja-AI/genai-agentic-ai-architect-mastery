# Day 17 — mock assessment (100 marks)
Attempt first; target ≥85. Full exam ~45 minutes.
| # | Question | Marks |
|---:|---|---:|
| 1 | Explain MHA inputs, projections, head outputs and concatenation. | 7 |
| 2 | Compare MHA, GQA and MQA for 32 query heads. | 7 |
| 3 | Give shapes for B1,T4,d4096, Hq32, Hkv8, Dh128. | 6 |
| 4 | Compute groups and map h=11 for Hq32,Hkv8. | 5 |
| 5 | Derive attention projection parameter count and calculate MHA/GQA/MQA. | 8 |
| 6 | Compute raw KV cache for L32,Dh128,T4096 BF16 and Hkv=32,8,1. | 8 |
| 7 | Calculate logical BF16 score matrix bytes for B1,H32,T4096 and T32768. | 6 |
| 8 | Explain FlashAttention tile IO and arithmetic vs memory. | 8 |
| 9 | Derive online max/denominator/numerator updates. | 8 |
| 10 | Explain FlashAttention vs PagedAttention vs GQA. | 6 |
| 11 | Explain sparse MoE router, top-k gates and weighted output. | 7 |
| 12 | Compute MoE output for logits [2,1,.1,-1], selected outputs [2,0],[0,4], k2. | 6 |
| 13 | Calculate per-expert, bank, active and router weights for d4096,ff11008,E8,k2 gated FFN. | 8 |
| 14 | Explain expert capacity, imbalance, dispatch and communication. | 6 |
| 15 | Design an enterprise efficient LLM and evaluation plan. | 4 |
| | Total | 100 |

<details><summary>Answer key — reveal after attempting</summary>

1. X→Q,K,V per learned projection, scaled masked head attention, concatenation and W_O.
2. 32 Q for all; Hkv32 MHA, 8 illustrative GQA, 1 MQA.
3. Q=[1,32,4,128], K,V=[1,8,4,128], scores [1,32,4,4], output [1,4,4096] after concat/project.
4. Four query heads per KV head; 11//4=2.
5. 2d²+2dHkvDh; 67,108,864; 41,943,040; 34,603,008.
6. 2, .5, .0625 GiB raw per request respectively.
7. 1GiB and 64GiB for one logical dense matrix, not peak VRAM claim.
8. Tile Q/K/V in local memory, update online softmax, fused output avoids full score/prob matrices; dense arithmetic quadratic.
9. m'=max(m,max tile), a=e^(m−m'), l'=al+Σe^(s−m'), u'=au+Σe^(s−m')v; output u/l.
10. Exact attention compute/IO, KV block management, and model head-sharing architecture respectively.
11. Router projects token hidden to E logits, picks k, normalize selected gates as applicable, dispatch and weighted combine learned FFNs.
12. [.731059,.268941] weights, combined [1.462117,1.075766].
13. 135,266,304 per expert; 1,082,130,432 bank; 270,532,608 active experts; 32,768 router, no shared params/bias.
14. Budget example ceil(CNk/E), imbalance can overflow, implementation-specific behavior; cross-rank dispatch and return costs.
15. Checkpoint + geometry + compatible fused backend + KV budgeting + expert topology; compare quality, latency/memory/goodput/traffic, governance and rollback.
</details>
