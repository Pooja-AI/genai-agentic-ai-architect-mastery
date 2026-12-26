# Day 10 mock assessment — 100 marks / 20 minutes
Try without notes; grade using separate answer key.
1. (5) Define reranking and contrast with first-stage retrieval.
2. (5) Why can document embeddings be cached for a bi-encoder but not joint cross-encoder states?
3. (5) Describe input formatting and scoring in a BERT-style cross-encoder.
4. (5) Explain token-level interaction.
5. (5) Why is sigmoid(logit) not necessarily calibrated relevance probability?
6. (5) Describe pointwise, pairwise and listwise training.
7. (5) Why are hard negatives useful, and what leakage issue should be avoided?
8. (5) Describe candidate recall ceiling and explain why a reranker cannot fix missing documents.
9. (5) Describe impact of candidate count, token lengths and batching.
10. (5) Why not use the toy pair-feature ranker result as evidence of enterprise quality?
11. (10) q=[1,0], k1=[1,0], k2=[0,1], v1=[1,2], v2=[3,0]. Compute attention logits, softmax and output with d_k=2.
12. (10) Compute sigmoid(2), BCE for positive label, and pairwise loss for positive logit 2 and negative .5. Interpret.
13. (10) Ranked [X,A,B] with A grade 2, B grade 1. Compute Precision@3, Recall@3, MRR@3 and nDCG@3. What improves if reordered [A,B,X]?
14. (10) Design scalable two-stage Maven RAG with exact identity, security, timeout and human approval.
15. (10) Propose a fair reranking evaluation, metrics and serving budget; explain candidate depth tradeoff.
