# Mathematical intuition — similarity and distance

## Definitions
Let q=(q1,...,qd), x=(x1,...,xd). Dot = sum_i qi xi (higher better; unbounded). Norm ||x||₂=sqrt(sum_i xi²). Cosine = dot/(||q||₂||x||₂), [-1,1] for nonzero real vectors. Cosine distance =1−cos (lower better, [0,2]); it is not a metric in general because triangle inequality can fail. Angular distance arccos(cos) on unit vectors is a metric. L2 distance = sqrt(sum_i(qi−xi)²), nonnegative; squared L2 omits sqrt and gives same ranking, but is not itself a metric. L1 = sum_i |qi−xi|, nonnegative. Euclidean and Manhattan satisfy nonnegativity, identity of indiscernibles, symmetry and triangle inequality.

## Work through by hand
q=(1,0), A=(.8,.6), B=(2,2), C=(.4,0), D=(-1,0).
| Candidate | Dot ↑ | Cos ↑ | L2 ↓ | L2² ↓ | L1 ↓ |
|---|---:|---:|---:|---:|---:|
| A | .8 | .8 | .6325 | .40 | .8 |
| B | 2 | .7071 | 2.2361 | 5 | 3 |
| C | .4 | 1 | .6 | .36 | .6 |
| D | -1 | -1 | 2 | 4 | 2 |

B has large magnitude, so wins raw dot even though its direction differs. C parallel to q, so wins cosine. C is also closest L2 in this example. For positive scaling x→ax, a>0, cosine unchanged but dot scales by a; L2 can change. Negative scaling reverses direction. Zero vectors have undefined cosine. Never score them as valid cosine evidence; reject zero query or omit invalid rows.

## Ranking equivalence with normalized vectors
For unit q,x, expand:
||q−x||² = q·q + x·x − 2q·x = 2−2cos(q,x).
Hence maximum cosine = maximum dot = minimum L2² = minimum L2, exact ranking including ties mathematically. Floating-point roundoff can perturb nearly tied items; choose stable tie-break and tolerance for comparisons. Example cosine .8 -> L2²=.4 -> L2=sqrt(.4)≈.63246; cosine threshold ≥.8 becomes squared distance ≤.4 **only for unit q and x**. Ranking equivalence does not imply identical score scale. Manhattan is not generally equivalent, even on unit vectors (it depends on coordinate axes). If only document norms are equal, dot/cos/L2 rankings agree for a fixed nonzero query (constant terms), but raw thresholds differ.

## High-dimensional geometry
For independent isotropic random unit vectors in d dimensions: E[cos]=0 and Var(cos)=1/d; typical spread ≈1/sqrt(d). For d=768, std≈.0361. This is not a general embedding distribution; real learned embeddings may be anisotropic, clustered or hub-like. The notebook simulates these random unit vectors to illustrate increasing concentration. Cosine scores cannot be interpreted as probability or with universal thresholds.

## Exact top-k complexity
q times D^T with D shape [N,d] is N dot products; O(Nd) arithmetic; a dense full score vector O(N) space. At N=1,000,000,d=768: 768M multiply-adds per query, roughly 1.536G floating-point operations if counted as separate multiply and add, excluding filtering/normalization/selection/memory. Float32 raw matrix 3.072GB decimal. Full sort O(N log N); heap top-k O(N log k); selection can avoid full sorting. Lab block search scores bounded blocks (O(Bd) scoring scratch plus O(B+k) candidate bookkeeping, actual full matrix remains resident; Python sorts each block O(B log B)). Merge block top-k is exact: if candidate not top-k in its own block, k better candidates already exist globally. Stable ID tie-break makes this statement deterministic. Batched queries: Q×d times d×N -> Q×N score matrix, block queries and docs to avoid memory growth. Real BLAS/GPU behavior depends on memory bandwidth, batching and hardware; no SLA implied.

## Retrieval evaluation and threshold
Recall@k = number of truly relevant items in top k divided by number of relevant items, averaged across answerable queries. Precision@k = relevant count / k when k results expected; if fewer allowed, disclose convention. MRR averages inverse rank of first judged relevant result (miss=0). ANN recall@k compares approximate results with exact top-k under same filters/metric; different from relevance recall. For multi-gold q, retrieved [A,B,C], gold [A,D], recall=.5, precision@3=1/3, MRR=1. Unanswerable cases require separate rejection metrics.
Threshold ↑ for higher-is-better similarity, ↓ cap distance. Calibrate on development set, freeze and evaluate held-out. Precision=TP/(TP+FP); recall=TP/(TP+FN); F1=2PR/(P+R). Lab uses synthetic top-candidate labels only: threshold .58 yields dev TP4 FP2 FN0 TN2 -> P=.667 R=1 F1=.8; held-out TP3 FP2 FN0 TN3 -> P=.6 R=1 F1=.75. This is illustration, not universal cosine threshold. In enterprise choose cost/risk-sensitive target (e.g. precision floor and recall), plus context/generation evidence checks, not F1 alone.
