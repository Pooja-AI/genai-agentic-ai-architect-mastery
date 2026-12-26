# Mathematical intuition (Day 09)
## One-based RRF ranking
Given lexical A,B,C and dense B,D,A, c=60:
| ID | lexical rank | dense rank | calculation | score |
|---|---:|---:|---|---:|
| A | 1 | 3 | 1/61+1/63 | .03226646 |
| B | 2 | 1 | 1/62+1/61 | .03252247 |
| C | 3 | absent | 1/63 | .01587302 |
| D | absent | 2 | 1/62 | .01612903 |
Final B,A,D,C. A document with rank 1 in one list scores .01639, whereas rank 10 in both scores 2/70=.02857. Repeated agreement can beat single-list dominance.
## Why c matters
Define f(r)=1/(c+r). df/dr=-1/(c+r)^2; the magnitude decreases at larger ranks or larger c. Ratio f(1)/f(10)=(c+10)/(c+1): c=1 -> 5.5, c=60 -> 70/61≈1.1475. For one rank-1 doc vs a doc at rank r in two equally weighted lists: 2/(c+r)>1/(c+1) iff r<c+2. Thus two rank-10 hits beat one rank-1 when c>8; at c=8 tie. c=60 is a starting point, not a law.
## Weighted RRF
S(d)=sum_i w_i/(c+r_i(d)). Example lexical weight .7, dense .3: A=.7/61+.3/63; B=.7/62+.3/61. The chosen weights reflect validation and query intent; changing c and candidate windows can alter ranking. Weight zero disables a branch. In a production engine check its weight constraints; lab permits any finite nonnegative weights with positive sum.
## Score normalization example
Lexical scores A=10, B=8, C=2; dense B=.95, D=.90, A=.60. Min-max lexical A=1,B=.75,C=0. Dense B=1,D=.857143,A=0. Equal-weight scores A=.5, B=.875, C=0,D=.428571. Output B,A,D,C. Missing is zero; returned minimum also normalizes to zero in this chosen lab convention. Some engines use a small positive floor. When all scores tie, lab normalizes all present candidates to 1; document this choice.
## Metric example
Ranked [A,X,B], gold grades A=2,B=1. Recall@1=.5, Recall@3=1, MRR@3=1. DCG@3=3+1/log2(4)=3.5. IDCG@3=3+1/log2(3)=3.63093; nDCG@3≈.96394. A false positive at rank 2 harms ordering but not recall at 3.
## Candidate complexity
For B lists with depths D_i, count returned items M=sum D_i, unique IDs U<=M. Hash accumulation is O(M) expected; sorting all fused IDs O(U log U); a heap for top K O(U log K). Retrieval/index cost is separate. Candidate generation generally dominates fusion. Dedupe within branches, preserve rank after canonicalization, and use stable tie rules. If the same parent has many chunks, perform parent-level diversification carefully without losing citations.
## Exercise
Compute RRF for the first example with c=1; compare weighted scores .7/.3 and rank depths 2/3. Reproduce in examples.py; plot rank contributions and sensitivity. Check why a raw-sum of BM25 and cosine can change after multiplying BM25 scores by 100 while RRF does not.
