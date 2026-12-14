# Interview questions

1. **What is an embedding?** — A learned numerical representation.
2. **Why not token IDs?** — IDs are arbitrary.
3. **Why not one-hot?** — Sparse and no inherent semantic geometry.
4. **Matrix shape?** — V by d.
5. **Lookup?** — Select rows by ID.
6. **Initialization?** — Typically random from scratch.
7. **Learning?** — Backpropagation from objective.
8. **Word2Vec?** — Static context-trained vectors.
9. **CBOW?** — Context predicts target.
10. **Skip-gram?** — Target predicts context.
11. **Negative sampling?** — Distinguish observed and sampled pairs.
12. **Static vs contextual?** — Fixed per ID versus context-dependent.
13. **Initial Transformer embeddings contextual?** — No, later layers contextualize.
14. **Cosine?** — Normalized dot product.
15. **Dot vs cosine?** — Dot includes magnitude.
16. **Normalization?** — Divide by nonzero norm.
17. **Pooling?** — Aggregate token states.
18. **Mask pooling?** — Exclude padding.
19. **Contrastive learning?** — Rank positives above negatives.
20. **Dedicated RAG encoders?** — Retrieval-specific objectives.
21. **Higher dimension always better?** — No, benchmark quality and cost.
22. **Same dimension compatible?** — Not necessarily.
23. **Weight tying?** — Share input and output weights.
24. **Evaluation?** — Recall@K, MRR, nDCG and operational metrics.
25. **Migration?** — Re-embed in new index, validate and switch.