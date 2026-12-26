# Day 09 mock assessment — 100 marks / 20 minutes
Try without notes; use separate answer key afterward.
1. (5) Define hybrid retrieval and give two complementary query types.
2. (5) Why not directly add raw BM25 and cosine scores?
3. (5) Explain one-based rank and absent-candidate contribution in RRF.
4. (5) Explain rank constant c vs per-branch depth vs final top K.
5. (5) What changes if c increases substantially?
6. (5) Why might RRF demote an exact artifact match?
7. (5) Describe min-max normalization and a zero-range rule.
8. (5) Why is an eligible document missing in both candidate lists unrecoverable by fusion?
9. (5) Explain the difference between hit rate and recall for multi-gold queries.
10. (5) Explain why the synthetic toy benchmark is not representative.
11. (10) Lexical [A,B,C], dense [B,D,A], c=60: compute all four scores and rank.
12. (10) Lexical score A=10, B=8, C=2; dense B=.95,D=.90,A=.60. Equal min-max weights: compute final order, missing=0.
13. (10) Rank [A,X,B], gold A grade 2 and B grade 1. Compute Recall@1/3, MRR@3, nDCG@3.
14. (10) Design hybrid retrieval for exact Maven coordinates plus natural-language guidance, tenant/role/revision, and one branch timeout.
15. (10) Propose evaluation from lexical/dense baselines to hybrid including validation/test split, metrics, security and P95.
