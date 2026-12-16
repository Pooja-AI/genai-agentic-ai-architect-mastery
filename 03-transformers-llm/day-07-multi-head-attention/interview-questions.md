# 45 interview questions

| # | Question | Answer |
|---|---|---|
| 1 | What is MHA? | Parallel attention in learned subspaces. |
| 2 | Why multiple heads? | Multiple simultaneous distributions. |
| 3 | What is a head? | One attention computation. |
| 4 | Head width? | D/H conventionally. |
| 5 | Does a head see only an input slice? | No, full input via projection. |
| 6 | Assigned linguistic roles? | No, learned behavior. |
| 7 | Parallel heads? | Yes, before output mixing. |
| 8 | Why concatenate? | Preserve features for learned mixing. |
| 9 | Purpose of W_O? | Mix and transform head outputs. |
| 10 | Fused QKV? | One combined projection. |
| 11 | Fusion reduces parameters? | No. |
| 12 | More heads always more parameters? | No, fixed total width. |
| 13 | MHA parameter count? | 4D² without biases. |
| 14 | Score shape? | B,H,Lq,Lk. |
| 15 | Why transpose K? | Pairwise dot products. |
| 16 | Why transpose split heads? | Arrange per-head computation. |
| 17 | Padding mask? | Exclude padding keys. |
| 18 | Causal mask? | Exclude future keys. |
| 19 | Mask before softmax? | Exclude logits from normalization. |
| 20 | Fully masked row? | Naive softmax can yield NaN. |
| 21 | Parallel causal training? | Yes, with masking. |
| 22 | Sliding window? | Restrict recent positions. |
| 23 | Local mask reduces FLOPs automatically? | No, needs efficient kernel. |
| 24 | MHA KV layout? | Independent KV per query head. |
| 25 | MQA? | One shared KV head. |
| 26 | GQA? | KV shared within groups. |
| 27 | Why MQA? | Reduce cache and bandwidth. |
| 28 | Why GQA? | Balance flexibility and efficiency. |
| 29 | MQA KV count? | One key and one value head. |
| 30 | GQA group size? | Hq/Hkv. |
| 31 | GQA reduces query heads? | Not inherently. |
| 32 | GQA reduces parameters? | Smaller KV projections. |
| 33 | GQA reduces cache? | Proportional to KV heads. |
| 34 | 4x cache savings means 4x speed? | No. |
| 35 | Cache trainable? | No, runtime activations. |
| 36 | FlashAttention? | Memory-efficient exact dense attention. |
| 37 | GQA plus FlashAttention? | Yes with compatible kernels. |
| 38 | Dense complexity? | O(L²D) excluding projections. |
| 39 | Local complexity? | O(Lwd) with efficient implementation. |
| 40 | Redundant heads? | Possible. |
| 41 | Head pruning? | Remove selected heads, validate quality. |
| 42 | Masks trainable? | Standard masks are not. |
| 43 | Weights next-token probabilities? | No, aggregation coefficients. |
| 44 | KV heads deployment impact? | Memory, bandwidth, concurrency. |
| 45 | Architecture selection? | Benchmark quality, latency, throughput, memory and cost. |
