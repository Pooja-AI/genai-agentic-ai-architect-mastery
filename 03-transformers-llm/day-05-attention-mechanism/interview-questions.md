# Interview questions and answers

| # | Question | Answer |
|---|---|---|
| 1 | What is attention? | Content-dependent weighted aggregation. |
| 2 | Why introduced? | Avoid fixed-length source bottleneck. |
| 3 | Query? | Matching request vector. |
| 4 | Key? | Matching representation. |
| 5 | Value? | Information aggregated. |
| 6 | Score? | Unnormalized compatibility. |
| 7 | Weight? | Normalized coefficient. |
| 8 | Why softmax? | Differentiable normalized weights. |
| 9 | Why subtract max? | Prevent overflow. |
| 10 | Dot attention? | QK transpose scores. |
| 11 | Scaled attention? | Divide scores by sqrt(dk). |
| 12 | Why sqrt(dk)? | Controls variance and saturation. |
| 13 | Why not model dimension? | Use participating dot-product dimension. |
| 14 | Bahdanau? | Nonlinear additive scoring. |
| 15 | Luong? | Dot/general multiplicative scoring. |
| 16 | Additive vs dot? | Nonlinear scoring vs multiplication. |
| 17 | Soft attention? | Weighted combination. |
| 18 | Hard attention? | Discrete selection. |
| 19 | Self-attention? | Same source for Q,K,V. |
| 20 | Cross-attention? | Different query source. |
| 21 | Causal mask? | Blocks future positions. |
| 22 | Padding mask? | Excludes padding. |
| 23 | Score shape? | Lq by Lk. |
| 24 | Output shape? | Lq by dv. |
| 25 | Must K,V dimensions match? | No, lengths must match. |
| 26 | Weights learned directly? | No, computed from learned projections. |
| 27 | Complexity? | Dense self-attention O(L²d). |
| 28 | FlashAttention approximate? | Exact dense attention up to floating-point differences. |
| 29 | Attention vs RAG? | Internal aggregation vs external retrieval. |
| 30 | Weights explain decisions? | Not definitive causal evidence. |
| 31 | Without positions? | Unmasked attention lacks explicit order. |
| 32 | Why GPUs? | Parallel matrix operations. |
| 33 | Always one token? | No, multiple values contribute. |
| 34 | Equal scores? | Uniform over valid keys. |
| 35 | All masked? | Naive softmax undefined; handle explicitly. |
