# Interview questions and answers

**1. Why positions?**

Unmasked position-free attention is permutation equivariant.

**2. Why RNNs differ?**

Recurrence processes tokens in order.

**3. Equivariance vs invariance?**

Outputs permute vs remain unchanged.

**4. What is positional encoding?**

A mechanism for incorporating token position.

**5. Why sine/cosine?**

Bounded multi-frequency features and linear offset identities.

**6. Why base 10000?**

Sets the frequency range.

**7. Is sinusoidal trainable?**

Standard formulation is fixed.

**8. Learned positions?**

Trainable lookup table.

**9. Absolute vs relative?**

Location vs distance.

**10. What is RoPE?**

Position-dependent rotation of Q/K.

**11. Where applied?**

After Q/K projection, before score calculation.

**12. Rotate V?**

Normally no.

**13. Relative property?**

R(m)^T R(n)=R(n-m).

**14. Norm change?**

Orthogonal rotation preserves norm.

**15. Additive RoPE?**

No.

**16. Multiple frequencies?**

Different positional scales.

**17. ALiBi?**

Head-specific linear distance bias.

**18. RoPE vs ALiBi?**

Rotate vectors vs bias scores.

**19. Interpolation?**

Scale position indices.

**20. RoPE scaling?**

Adapt positions or frequencies.

**21. Change max length only?**

Not reliably.

**22. Unlimited context?**

No; training and infrastructure constrain quality.

**23. Replace RAG?**

No; complementary.

**24. Attention complexity?**

Quadratic in sequence length for dense attention.

**25. Evaluate long context?**

Position sensitivity, retrieval, reasoning, latency and cost.

**26. Remove positions?**

Lose explicit position signals; masks still matter.

**27. FlashAttention linear?**

No; improves memory/data movement.

**28. Learned table limit?**

Untrained or absent entries beyond table.

**29. RoPE relative?**

Absolute rotations yield relative interactions.

**30. Choose context length?**

Benchmark task quality, latency, memory and cost.
