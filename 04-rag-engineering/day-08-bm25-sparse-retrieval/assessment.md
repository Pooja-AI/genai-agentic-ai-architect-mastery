# Day 08 mock — 100 points / 20 minutes
Attempt without notes. Use assessment-answer-key.md only afterward.
1. (5) Define sparse retrieval; contrast with dense retrieval.
2. (5) For D1 "maven dependency tree", D2 "maven build", list postings of maven and dependency with positions.
3. (5) What do TF and DF measure? Which appears in IDF?
4. (5) Why does BM25 saturate term frequency?
5. (5) Explain k1=0 and b=0 independently.
6. (5) Explain why BM25 scores are not calibrated probabilities.
7. (5) Give a real query favoring keyword equality and one favoring semantic retrieval.
8. (5) Explain text vs keyword fields for Maven artifact coordinates.
9. (5) Show AND vs OR and why positional information matters for phrases.
10. (5) Explain why a tiny lexical-friendly benchmark cannot establish production superiority.
11. (10) Calculate IDF and BM25 for N=100, df=5, f=2, dl=80, avgdl=100, k1=1.2, b=.75.
12. (10) Ranks for four single-gold queries are 1, 3, missing, 2. Calculate Recall@1, Recall@3, MRR.
13. (10) Design retrieval for Maven vulnerabilities with exact ID and semantic search; include tenant/role/revision.
14. (10) A new index returns old-branch results and a forbidden tenant document. Explain how to prevent and validate this, including fallback.
15. (10) Design evaluation comparing BM25, TF-IDF, dense and hybrid. Include metrics, validation protocol and realistic latency.
