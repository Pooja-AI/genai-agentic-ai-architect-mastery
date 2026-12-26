# Day 17 — Efficient Transformer architectures

## 1. Three independent levers
Day 15 explained KV cache and PagedAttention. Day 16 reduced weight precision. Today:
- MHA/MQA/GQA specify how learned attention projections create and share K/V heads.
- FlashAttention changes how an attention operation is COMPUTED, not its learned architecture or desired exact mathematical result.
- Sparse Mixture of Experts (MoE) changes which feed-forward parameters are activated for each token.
These levers address different bottlenecks and can coexist if model/runtime support them. None by itself guarantees faster end-to-end inference.

## 2. Refresher — Multi-Head Attention (MHA)
Input hidden X∈R^(B×T×d_model). Per head projections Q=XW_Q, K=XW_K, V=XW_V. Often one combined projection per Q/K/V creates all heads; reshape/transposition gives head axis. For d_model=4096, Hq=32, Dh=128 (assume d_model=Hq×Dh). Each head has learned projection subspaces; attention is softmax(QK^T/√Dh+mask)V. Each head can learn different patterns; do not assume fixed semantic roles.
MHA uses Hkv=Hq=32. Q,K,V logical shapes [B,32,T,128]. Head results concatenate to [B,T,4096], then W_O projects to model width. For B=1,T=4: scores [1,32,4,4] conceptually. In many models, Q/K are position-transformed (RoPE etc.) before attention. Causal mask excludes future positions. Learned head projection matrices are not the per-token cached tensors.

## 3. Multi-Query Attention (MQA)
MQA keeps multiple query heads but creates ONLY one key head and one value head, shared across all query heads at that layer (Hkv=1). Q [B,32,T,128]; K,V [B,1,T,128]. Every query head still computes independent attention weights against shared keys and values. Concatenate 32 query-head outputs and project as before. No reduction in query-head count or hidden size.
This reduces K,V projection parameters, cache storage and potential KV bandwidth. Attention dot products still performed for 32 query heads. Model architecture/training changes; cannot simply average arbitrary pretrained MHA weights at inference and assume equivalent quality.

## 4. Grouped-Query Attention (GQA)
GQA uses an intermediate number of KV heads. With Hq=32,Hkv=8, 4 query heads share each KV head. Map query index h→floor(h/group_size) for contiguous equal-sized groups. Hq divisible by Hkv in conventional grouping. 
- Q0,Q1,Q2,Q3 → K0,V0
- Q4,Q5,Q6,Q7 → K1,V1
- ...
- Q28,Q29,Q30,Q31 → K7,V7
Group refers to HEADS, not grouping tokens in sequence. Query heads still have separate projections, scores and output. GQA generalizes MHA (Hkv=Hq) and MQA (Hkv=1). Can be a quality/efficiency compromise; compare checkpoints and benchmark, not universal quality ranking. Original GQA research examined uptraining MHA models into GQA/MQA.

### KV memory
For uniform full attention, M=2×L×Hkv×Dh×S×total cached tokens. For L32,Dh128,BF16, T4096 per independent sequence:
- MHA 32 KV heads: 512 KiB/token, 2 GiB/4096.
- GQA 8 KV heads: 128 KiB/token, 512 MiB/4096.
- MQA 1 KV head: 16 KiB/token, 64 MiB/4096.
K/V can be logically broadcast for head math without storing physically repeated copies; naïve repeat materializes temporary copies and squanders benefit. KV memory isn't total VRAM.

### Projection parameters per layer
Assume square output/query width Hq×Dh=d_model; bias excluded. Q has d×HqDh=d². K,V each d×HkvDh. O has HqDh×d=d². Total P=2d²+2d Hkv Dh. With d=4096,Dh=128,Hq=32: MHA 67,108,864; GQA(8) 41,943,040; MQA 34,603,008. These are attention projection counts, not full-model parameters. FFN, embedding, norms, router and other weights separate.
 
## 5. FlashAttention — IO-aware exact attention
Standard conceptual attention creates scores S=QK^T/√Dh, softmax probabilities P, then PV. Naive GPU implementation may materialize T×T score/probability matrices in HBM and repeatedly read/write. HBM large/fast external GPU memory, on-chip shared memory/registers smaller but faster local access. Actual framework implementations may already fuse or avoid temporary arrays; compare against correct baseline.
At B=1,H=32,T=4096, BF16 score tensor B×H×T×T×2 bytes=1 GiB for ONE logical dense matrix across heads; a same-size probability matrix could add another 1 GiB in a naive representation. Not universal peak memory. At T=32768, one such logical dense matrix=64 GiB. Fused kernels can avoid materializing them.
FlashAttention tiles Q,K,V into blocks, loads appropriate tiles to on-chip memory, calculates partial dot products, performs numerically stable online softmax and accumulates weighted value numerator. Update running max m, denominator l, numerator u when a new tile arrives; previous terms rescale under new max. Store only final output and small row statistics rather than full score/probability arrays. Backward may recompute tile scores rather than store all probabilities. This is exact attention in real arithmetic for same inputs and masks (not approximate/sparse); floating point summation order may differ within tolerances. The original paper calls it IO-aware exact attention.
 
### Complexity
Dense attention pair count per head is T², causal valid pairs T(T+1)/2. Arithmetic remains O(T² Dh) for exact dense attention, not O(T). FlashAttention reduces IO and avoids O(T²) materialized attention intermediates; activations+inputs/outputs/cache remain. Time improvement depends on GPU, dtype, shapes, sequence, batch, kernel selection and mask. No universal speedup. Works particularly well when large attention matrices otherwise materialize; decode one-query case has different bottlenecks. FlashAttention kernel is not PagedAttention cache management, not quantization and not K/V head sharing. Compatible systems can use optimized fused attention kernels on paged data with GQA.
 
## 6. Online softmax intuition
Given score row s and values V, attention output = Σexp(s_i−m)v_i / Σexp(s_i−m). Stream score blocks. Maintain m (max processed), l (sum exp shifted), u (weighted numerator). New block max m_B, m'=max(m,m_B). Rescale existing l,u by exp(m−m'); add Σexp(s_tile−m') and weighted V_tile. Return u/l. No need to store full row, still considers all valid keys. For causal tiles, masked positions contribute zero; fully masked tile for a query row is skipped; globally empty row needs explicit policy. Our NumPy implementation demonstrates the algorithm and equivalence, not actual GPU kernel.

## 7. Dense feed-forward network vs sparse MoE
Standard Transformer layer contains attention and a position-wise FFN. A dense FFN applies same weights to every token, with architecture-specific activation/gate (e.g., two-matrix ReLU/GELU or three-matrix gated SwiGLU).
Sparse MoE replaces selected FFNs with E learned expert FFNs and a router. For hidden token h, router logits r=W_r h (E scores), select top k experts, combine their outputs weighted by selected normalized routing scores (common implementation; details vary). Different tokens can route differently at each MoE layer. Attention normally still runs for each token; MoE is not an attention head design. Expert parameters are learned; they aren't separate prompted agents, manually named domains, tools or external API calls. Router is generally learned during training, not a human-defined category classifier.
Mixtral 8×7B paper describes 8 FFN experts per layer selecting 2 for each token, ~47B total/~13B active parameters cited in paper. Name is not simply 8 standalone 7B LLMs. Total weights need storage/load across deployment, even if only some used per token; each sequence may activate many experts over positions. Active parameter counts are not exact FLOPs or memory footprint.
 
## 8. Routing, weighted combination, load balancing
Router probabilities softmax(r). Select top k indices; renormalize selected gates (or architecture-specific alternative). y=Σ_selected g_e E_e(h). Example logits [2,1,.1,-1], top2 e0,e1, renormalized [.731059,.268941]. If outputs e0=[2,0], e1=[0,4], merged [1.462117,1.075766]. No attention weighting over sequence here; this is expert combination for one token.
Router can collapse onto popular experts; train with auxiliary balancing, router z-loss or other methods. Illustrative Switch-style top1 auxiliary E Σ f_i p_i (f_i fraction tokens routed to i, p_i mean full-router probabilities) scaled by coefficient. For a teaching top-k variant normalize f over all assignment slots. Uniform f,p →1; actual model formulas differ. Capacity factor C can define per-expert assignment budget ceil(C*N*k/E) in a toy equal-share batch. Overflow handling (drop, reroute, padding, dropless kernels) varies. Monitor expert skew, token drops, communication and tail latency. 
## 9. Expert parallelism and compute/storage
Experts can be distributed across devices. Route dispatch pairs to expert ranks (often all-to-all), execute batched expert FFNs, reverse dispatch and weighted reduce. Data/tensor/pipeline/expert parallelism can combine. Network bandwidth, topology and imbalance drive P95 latency; small batches can underutilize experts. Gated expert FFN parameters example 3*d_model*d_ff (bias excluded). E experts total E×expert_params + router. Active k×expert_params plus router (and shared attention/other params); per-layer vs full model count matters. For d=4096,d_ff=11008, E=8,k=2, each 135,266,304 weights; expert bank 1,082,130,432; active per token 270,532,608; router 32,768 additional. All expert weights still need provisioned storage, even when sharded.
 
## 10. Enterprise decisions
MHA/MQA/GQA are checkpoint architecture; don't swap head counts blindly. FlashAttention is kernel choice matching dtype, shape, mask hardware and framework. MoE is checkpoint/model architecture plus expert-serving strategy. Compare same allowed task examples, output settings and load; profile TTFT, TPOT, tokens/s, P95 latency, GPU memory and communication, expert distribution and goodput. Keep task reliability and safety gates. Use KV paging/quantization separately for memory; measure actual runtime bytes, not nominal weights or attention matrix sizes. For an agent, model routing is not application tool selection/authorization. External orchestration retains policy, validation and approval.
