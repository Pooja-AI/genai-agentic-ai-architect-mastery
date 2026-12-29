# Mathematical intuition

## 1. Adjacency matrix
Let A_ij=1 if there is a directed edge i -> j, 0 otherwise. For a simple
untyped graph, (A^k)_ij counts directed walks of length k, not necessarily
simple paths. In parallel-edge graphs use counts or distinguish types.
For S -> M -> L -> V, order [S,M,L,V]:
```
A = [[0,1,0,0],
     [0,0,1,0],
     [0,0,0,1],
     [0,0,0,0]]
```
A^3[S,V]=1 and A^2[S,V]=0. Typed path constraints, valid source scopes and
cycle avoidance still require graph-aware validation.

## 2. BFS and path explosion
Standard reachability BFS visits at most O(V+E) time and O(V) auxiliary
space (adjacency available). Enumerating paths can grow much faster.
In an ideal b-ary tree to depth d, count including root is
$$N=1+b+b^2+...+b^d$$
For b>1: (b^(d+1)-1)/(b-1). For b=1: d+1; b=0: 1.
b=3, d=4 -> 1+3+9+27+81=121 visits. b=10,d=4 -> 11,111.
Real graph degrees vary, repeated nodes reduce simple-path expansion, and
duplicate paths can increase work relative to unique vertex count. Hard caps
are essential; expansion counters do not measure total wall time.

## 3. Personalized PageRank (PPR)
Let P be a row-stochastic transition matrix; v is a restart distribution,
r the column vector of scores, alpha the damping factor (e.g. .85).
$$r_{t+1}=(1-\alpha)v+\alpha P^T r_t$$
Treat dangling rows as distribution v. Iterate until convergence or fixed
steps. For a two-node cycle with restart always at A:
r_A=.15+.85*r_B and r_B=.85*r_A.
Then r_A=1/1.85=.54054, r_B=.45946. Sum=1.
A high score indicates structural proximity under this propagation process,
not truth or advisory occurrence. Our utility runs fixed iterations and only
uses authorized graph nodes/edges.

## 4. Sparse TF-IDF cosine
For N evidence snippets and document frequency df(t),
idf(t)=log((N+1)/(df(t)+1))+1; weighted tf is raw term count times idf.
Cosine(q,d) = q dot d / (||q|| ||d||). Zero denominator -> 0.
The baseline implements this. Sparse similarity may retrieve endpoint
mentions but miss the connecting evidence. Dense cosine has different
representations; neither similarity proves a typed path.

## 5. Hybrid ranking intuition
Use calibrated component scores in comparable ranges, e.g. illustrative
score=.4*semantic+.3*path_relevance+.2*authority+.1*freshness.
For .8,.7,.9,1.0 result=.32+.21+.18+.10=.81. Treat as ranking score, not a
calibrated probability. Policy/ACL constraints are hard gates, not weights.
Alternatively reciprocal rank fusion RRF(d)=sum_m 1/(k+rank_m(d)),
assuming ranks start at 1. Missing list contribution 0. k is tunable.

## 6. Complete evidence metric
For known positive queries, complete path recovery = number for which at
least one independently labeled acceptable path is selected / total.
Sparse 3/8=37.5%; graph 8/8=100%; +62.5 percentage points.
This is existential path recovery, not full path recall, factual correctness
or impact completeness. Negative cases require separately measured precision,
false assertion and appropriate abstention. An offline constructed fixture
cannot establish a generalization rate.

## 7. Context budget
Suppose paths A and B have costs 23 and 25 words but overlap by 10 words.
Selecting both costs 38, not 48, if the repeated edges are deduplicated.
With B=30 only one can fit. Maintain complete paths so no link is lost.
If no valid bundle fits, abstain; never truncate the key evidence link.
Real model context budgets must count tokenizer tokens and all prompt metadata.
