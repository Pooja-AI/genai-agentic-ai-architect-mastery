# Revision cheat sheet

| Concept | Key takeaway |
|---|---|
| What is attention | Content-dependent weighted aggregation. |
| Why introduced | Avoid fixed-length source bottleneck. |
| Query | Matching request vector. |
| Key | Matching representation. |
| Value | Information aggregated. |
| Score | Unnormalized compatibility. |
| Weight | Normalized coefficient. |
| Why softmax | Differentiable normalized weights. |
| Why subtract max | Prevent overflow. |
| Dot attention | QK transpose scores. |
| Scaled attention | Divide scores by sqrt(dk). |
| Why sqrt(dk) | Controls variance and saturation. |
| Why not model dimension | Use participating dot-product dimension. |
| Bahdanau | Nonlinear additive scoring. |
| Luong | Dot/general multiplicative scoring. |
| Additive vs dot | Nonlinear scoring vs multiplication. |
| Soft attention | Weighted combination. |
| Hard attention | Discrete selection. |
| Self-attention | Same source for Q,K,V. |
| Cross-attention | Different query source. |
| Causal mask | Blocks future positions. |
| Padding mask | Excludes padding. |
| Score shape | Lq by Lk. |
| Output shape | Lq by dv. |
| Must K,V dimensions match | No, lengths must match. |
| Weights learned directly | No, computed from learned projections. |
| Complexity | Dense self-attention O(L²d). |
| FlashAttention approximate | Exact dense attention up to floating-point differences. |
| Attention vs RAG | Internal aggregation vs external retrieval. |
| Weights explain decisions | Not definitive causal evidence. |
| Without positions | Unmasked attention lacks explicit order. |
| Why GPUs | Parallel matrix operations. |
| Always one token | No, multiple values contribute. |
| Equal scores | Uniform over valid keys. |
| All masked | Naive softmax undefined; handle explicitly. |

# Mathematical intuition
- Scores: S = Q K^T.
- Stable softmax: exp(z-max(z))/sum(exp(z-max(z))). Subtracting a common constant cancels from numerator and denominator.
- Output: A V, where A = softmax(S/sqrt(dk) + mask).
- For independent zero-mean unit-variance q_i,k_i, E[q_i k_i]=0 and E[(q_i k_i)^2]=1. Independent terms give Var(sum q_i k_i)=dk; dividing by sqrt(dk) yields variance 1. Real learned activations need not satisfy these assumptions.
- Softmax derivative: ∂a_i/∂z_j = a_i(δ_ij-a_j); saturated probabilities can produce small gradients.
- Materialized score bytes = B H Lq Lk bytes_per_element.

## Traps
Scores are not probabilities; Q/K/V are activations; weights are not directly trained; scaling uses head dimension; output shape differs from score shape; attention is not external retrieval; larger context is not always better; FlashAttention does not make dense arithmetic linear.
