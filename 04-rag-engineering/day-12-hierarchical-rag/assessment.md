# Day 12 mock assessment — 100 marks / 20 minutes
Try before opening separate answer key.
1. (5) What problem does small-to-large retrieval solve?
2. (5) Explain document root, parent section and child span with IDs.
3. (5) Compare parent retrieval with child retrieval followed by parent expansion.
4. (5) Why deduplicate parents and preserve child references?
5. (5) Contrast structural hierarchy with RAPTOR.
6. (5) Compare top-down and bottom-up retrieval; describe one failure each.
7. (5) Contrast reranking, extractive compression and abstractive compression.
8. (5) Why must a parent fetch repeat authorization and freshness checks?
9. (5) Why protect qualifiers and source offsets under compression?
10. (5) Explain why the synthetic word-budget benchmark does not establish production quality.
11. (10) N=1600 tokens, child C=200 overlap=50, parent C=800 no overlap. Calculate child and parent counts and raw float32 payload for 768-dim vectors indexed at both levels.
12. (10) W=8192, system/tools=800, user/history=1000, reserve=1200, margin=192. Calculate evidence budget and number of 800-token parents (ignore markup). Compression 1200->450 tokens: percentage saved.
13. (10) Gold A+B (20 words each); context [A,X] with X=60 words, then [A,B,X], then [A,B]. Calculate recall, precision, complete and word density each.
14. (10) Design hierarchical Maven RAG supporting mixed-ACL parent, exact source and mandatory build qualifier; describe fallback when group too large or qualifier forbidden.
15. (10) Propose independent evaluation across equal budgets, hierarchy levels, compression, multi-root queries, citation/grounding, safety and cost/latency.
