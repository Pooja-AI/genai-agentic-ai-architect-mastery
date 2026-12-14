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

Run `pip install numpy jupyter ipykernel matplotlib`; optional `pip install torch`. Open the notebook and run cells. Optional examples are commented out. No previous days are overwritten.
