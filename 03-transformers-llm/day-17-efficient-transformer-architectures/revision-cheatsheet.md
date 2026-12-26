# Day 17 — 70-concept revision cheat sheet

| Concept | Meaning | Key distinction |
|---|---|---|
| MHA | One K/V head per Q head | Learned architecture |
| MQA | One shared K/V head | Many distinct Q heads |
| GQA | Groups of Q share K/V | Intermediate number |
| Query heads Hq | Number of attention outputs | Not necessarily KV heads |
| KV heads Hkv | Stored distinct K,V | Use for memory |
| Head width | Dh=d/Hq often | Model-specific |
| Group size | Hq/Hkv | Requires divisibility |
| Head map | floor(h/group size) | Zero-based contiguous |
| Q projection | d×HqDh | Distinct Q heads |
| K/V projection | d×HkvDh each | Reduced for GQA/MQA |
| O projection | HqDh×d | Concatenate heads |
| Attention param count | 2d²+2dHkvDh | Bias excluded |
| Q shape | B,Hq,T,Dh | Q remains |
| K/V shape | B,Hkv,T,Dh | Compact storage |
| Score shape | B,Hq,T,T | Logical, not materialized always |
| Causal mask | Block future keys | Position aligned |
| KV cache | Past K/V activations | Per-layer |
| KV bytes | 2 L Hkv Dh S × tokens | Raw cache |
| MHA example | 2 GiB per 4096 tokens | L32,Dh128,BF16 |
| GQA8 example | .5 GiB per 4096 | 4× raw KV reduction |
| MQA example | 64 MiB per 4096 | 1 KV head |
| Broadcast K/V | Share values across head math | Avoid physical copies |
| Head conversion | Checkpoint adaptation | No arbitrary swap |
| FlashAttention | IO-aware exact attention | Kernel not new model |
| HBM | GPU external high bandwidth memory | Larger slower vs local |
| SRAM/registers | On-chip storage | Small, fast |
| Tiling | Compute score blocks | Reduce IO |
| Naive materialization | Store T×T matrices | Avoid via tiling |
| Online softmax | Stream row statistics | Stable global normalization |
| Running maximum | m | Update per block |
| Denominator | l | Sum exps under m |
| Weighted numerator | u | Value weighted sum |
| Rescaling | exp(m_old−m_new) | Preserve previous contributions |
| Fully masked tile | No valid keys for row | Skip |
| Exact attention | Same math | Not bitwise necessarily |
| Quadratic arithmetic | O(T²Dh) per head | Dense exact still quadratic |
| Intermediate storage | Avoid full T² scores/probs | Other memory remains |
| Backward recompute | Recalculate tiles | Memory vs compute |
| Prefill | Many prompt positions | Potentially benefits fused kernel |
| Decode | New Q + KV history | Different bottleneck |
| PagedAttention | KV block mapping/access | Not FlashAttention |
| Kernel support | dtype, mask, dim, HW | Benchmark |
| FFN | Position-wise learned network | Often dense |
| Dense FFN | Same weights applied all tokens | All dense channels used |
| Sparse MoE | Select subset of experts | Usually FFN replacement |
| Expert | Learned neural module | Not full standalone agent |
| Router | Predict expert scores | Per token/layer |
| Router logits | E scores | Not vocabulary logits |
| Top-k experts | Select k choices | Not text Top-K |
| Gate weights | Selected normalized scores | Implementation specific |
| Weighted combine | Σ g_e E_e(h) | Output same model width |
| Total params | All experts plus shared | Storage provisioning |
| Active params | Selected per token plus shared | Not exact FLOPs |
| Gated FFN | 3d×d_ff weights | Bias excluded |
| Router params | d×E | Small but dispatch overhead |
| Mixtral | 8 experts top2 per token | ~47B total/~13B active paper |
| Shared parameters | Attention etc. | Active regardless of expert k |
| Expert capacity | Max assignments per expert | Policy variant |
| Capacity factor | Budget multiplier | Toy ceil(CNk/E) |
| Load imbalance | Expert assignment skew | Hotspots |
| Auxiliary balancing | Encourage balanced use | Formula varies |
| Overflow | Exceeded capacity | Drop/reroute/pad/dropless |
| Expert parallelism | Experts across devices | Scales storage |
| All-to-all | Dispatch and return activations | Network bottleneck |
| Tensor parallelism | Shard matrices | Can combine with EP |
| Active token batch | Many tokens routed | May reach all experts collectively |
| Quantization | Lower precision storage | Independent lever |
| Serving metrics | TTFT, TPOT, goodput, VRAM | Measure real workload |
| Quality gates | Task/safety correctness | No universal winner |
| Agent orchestrator | External tools and policy | Not MoE router |

## Formula cards
| Formula | Worked result |
|---|---|
| Group mapping | 32/8=4 Q/KV, h=11→2 |
| Attention params | 2d²+2dHkvDh |
| MHA/GQA/MQA projection params | 67,108,864 / 41,943,040 / 34,603,008 |
| KV 4096 BF16 | 2 / .5 / .0625 GiB |
| Logical score bytes | BH T² S; 4096 BF16/H32=1GiB |
| Online softmax | m'=max(m,tilemax), rescale l,u, output u/l |
| MoE top2 | logits 2,1→gates .731059,.268941 |
| Bank params | E×3d d_ff + router |
| Active/token | k×3d d_ff + router + other shared params |
| Toy capacity | ceil(1.25×64×2/8)=20 |
