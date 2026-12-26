# Day 11 mock assessment — 100 marks / 20 min
Try before opening answer key.
1. (5) Define query rewriting and distinguish it from generation of the final answer.
2. (5) What is contextualization? Give an unresolved follow-up example.
3. (5) Contrast expansion and decomposition.
4. (5) Explain HyDE including its synthetic probe and real evidence.
5. (5) Explain step-back prompting and how to preserve original constraints.
6. (5) Why can multi-query reduce final ranking quality?
7. (5) How should exact GAV, version, and negation be handled?
8. (5) Why must authorization be enforced outside the planner?
9. (5) Why can MRR=1 hide missing facets?
10. (5) Explain why synthetic rules/queries cannot prove real-world performance.
11. (10) Compute RRF for original [A,B,C], rewrite [B,D,A], c=60.
12. (10) Gold A,B equally grade 2; initial [A,X,Y], final [A,B,X]. Compute recall@3, precision@3, MRR@3, complete coverage and nDCG@3 before/after.
13. (10) Three hybrid tasks each retrieve 20 lexical and 20 dense and keep 15 per task. Give max calls, raw union, outer union; explain parallel latency. If planner=30ms, tasks=20/50/70ms, fusion=5ms, rerank=60ms, give illustrative serial/parallel times.
14. (10) Design secure query routing for exact Maven artifact plus build validation; include missing version and timeout.
15. (10) Design an independent evaluation comparing direct/rewrite/multi/decomp/HyDE, including quality, security, ambiguity, and cost.
