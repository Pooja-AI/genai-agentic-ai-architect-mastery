# Revision cheat sheet

| Concept | Key takeaway |
|---|---|
| Why positions | Unmasked position-free attention is permutation equivariant. |
| Why RNNs differ | Recurrence processes tokens in order. |
| Equivariance vs invariance | Outputs permute vs remain unchanged. |
| What is positional encoding | A mechanism for incorporating token position. |
| Why sine/cosine | Bounded multi-frequency features and linear offset identities. |
| Why base 10000 | Sets the frequency range. |
| Is sinusoidal trainable | Standard formulation is fixed. |
| Learned positions | Trainable lookup table. |
| Absolute vs relative | Location vs distance. |
| What is RoPE | Position-dependent rotation of Q/K. |
| Where applied | After Q/K projection, before score calculation. |
| Rotate V | Normally no. |
| Relative property | R(m)^T R(n)=R(n-m). |
| Norm change | Orthogonal rotation preserves norm. |
| Additive RoPE | No. |
| Multiple frequencies | Different positional scales. |
| ALiBi | Head-specific linear distance bias. |
| RoPE vs ALiBi | Rotate vectors vs bias scores. |
| Interpolation | Scale position indices. |
| RoPE scaling | Adapt positions or frequencies. |
| Change max length only | Not reliably. |
| Unlimited context | No; training and infrastructure constrain quality. |
| Replace RAG | No; complementary. |
| Attention complexity | Quadratic in sequence length for dense attention. |
| Evaluate long context | Position sensitivity, retrieval, reasoning, latency and cost. |
| Remove positions | Lose explicit position signals; masks still matter. |
| FlashAttention linear | No; improves memory/data movement. |
| Learned table limit | Untrained or absent entries beyond table. |
| RoPE relative | Absolute rotations yield relative interactions. |
| Choose context length | Benchmark task quality, latency, memory and cost. |
| KV cache | Stores keys and values for decoding |
| Lost in the middle | Evidence in middle positions may be harder to use |
| Effective context | Length at which task quality remains useful |
| Context budget | Limits input and output consumption |
| YaRN / LongRoPE | Advanced frequency or position scaling |
| Hybrid RAG | Retrieval plus long-context reasoning |

## Formula table
| Concept | Formula |
|---|---|
| Additive | $X=E_t+E_p$ |
| Sinusoidal | $\sin(p/10000^{2i/d}), \cos(p/10000^{2i/d})$ |
| Learned parameters | $L_{max}d$ |
| Relative offset | $i-j$ |
| Rotation | $x'=x\cos a-y\sin a$, $y'=x\sin a+y\cos a$ |
| RoPE frequency | $10000^{-2i/d}$ |
| Relative score | $q^TR((n-m)\theta)k$ |
| ALiBi | $-m_h(i-j)$ |
| Interpolation | $p'=p/s$ |
| Dense attention | $O(L^2d)$ |

## Traps
Causal masking is not the same as explicit positions; RoPE does not normally rotate V; computable positions do not guarantee extrapolation; FlashAttention does not make dense arithmetic linear; large context does not eliminate RAG.
