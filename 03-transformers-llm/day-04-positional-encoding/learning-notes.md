# Day 04 — Positional encoding and RoPE
Target: GenAI Lead Engineer / Architect. Duration: 180 minutes. Mastery: 85%.

Day 02 tokenization → Day 03 embeddings → Day 04 positions → Day 05 attention → Day 06 Q/K/V.

## Fundamentals
“Dog bites man” and “Man bites dog” contain the same words but different relationships. RNN recurrence incorporates order; unmasked position-free self-attention is permutation equivariant: $A(PX)=PA(X)$. It is not invariant. Causal masking introduces order-dependent constraints but is not equivalent to an explicit position representation.

Absolute position answers where a token is; relative position answers how far apart tokens are. Adding raw position numbers can dominate embeddings at large indices. Additive methods instead use vectors of the same width as token embeddings: $X=E_{token}+E_{position}$.

| Method | Position signal | Location | Example |
|---|---|---|---|
| Sinusoidal | Fixed absolute | Input | Original Transformer |
| Learned absolute | Trainable lookup | Input | GPT-2, BERT |
| Relative bias | Distance-dependent | Scores | T5 |
| RoPE | Relative-aware rotations | Q and K | Llama family |
| ALiBi | Linear distance penalty | Scores | BLOOM |


## Sinusoidal encoding
$$PE(p,2i)=\sin(p/10000^{2i/d}),\quad PE(p,2i+1)=\cos(p/10000^{2i/d})$$
For $d=4$, frequencies are 1 and 0.01. Position 0 is [0,1,0,1]; position 1 is approximately [.8415,.5403,.01,.99995]. Low-index dimensions oscillate quickly; high-index dimensions slowly. Sine/cosine are bounded and deterministic. For a fixed offset k, the angle addition identities give a linear transformation of each sine/cosine pair: sin(a+b)=sin(a)cos(b)+cos(a)sin(b), cos(a+b)=cos(a)cos(b)-sin(a)sin(b). Computability beyond training length does not guarantee generalization.

## Learned and relative positions
A learned position table has shape $L_{max}\times d$. For 4096 positions and width 4096 it adds 16,777,216 parameters (33.55 MB FP16 weights). Unlike sinusoidal encoding, new positions outside the table need adaptation. Relative attention bias can be written $s_{ij}=q_i k_j^T/\sqrt{d_k}+b_{i-j}$. T5 buckets distances.

## Rotary Position Embedding (RoPE)
RoPE rotates projected queries and keys, normally not values. It does not add position vectors to input embeddings. Pairwise rotation uses
$$R(\theta)=\begin{bmatrix}\cos\theta&-\sin\theta\\\sin\theta&\cos\theta\end{bmatrix}$$
For [1,0] at 90 degrees the result is [0,1]. Orthogonal rotations preserve norms. Frequencies are $\theta_i=10000^{-2i/d}$ and angles are $p\theta_i$.

### Relative position derivation
$$q'_m=R(m\theta)q,\quad k'_n=R(n\theta)k$$
$$ (q'_m)^Tk'_n=q^TR(m\theta)^TR(n\theta)k=q^TR((n-m)\theta)k$$
The positional interaction depends on relative offset, while content vectors still determine the score. This holds for fixed content vectors and a consistent rotary frequency schedule. Production implementations may use split-half pairing or partial rotary dimensions.

## ALiBi
For causal attention, $s_{ij}=q_i k_j^T/\sqrt{d_k}-m_h(i-j)$ for $j\le i$. A positive head-specific slope penalizes distant past tokens; strong content scores can overcome the penalty. Future positions are masked separately. Unlike RoPE, ALiBi changes scores rather than rotating vectors.

## Context extension
Extending 4096 to 32768 tokens gives scale 8. Position interpolation uses $p'=p/8$, mapping position 32000 to 4000. It reduces position distribution shift but compresses resolution. Linear scaling, NTK-aware frequency adjustments, dynamic scaling, YaRN and LongRoPE are alternative approaches; use model-specific configuration and validation. Simply changing maximum length is insufficient. Dense attention has $O(L^2d)$ arithmetic; 8x length implies 64x score interactions. FlashAttention avoids materializing the full score matrix but does not eliminate quadratic dense arithmetic. KV cache also grows with sequence length.
