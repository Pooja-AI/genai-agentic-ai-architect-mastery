# Day 05 — 70-point revision cheat sheet

| # | Topic | Quick answer |
|---:|---|---|
| 1 | What is similarity search? | Rank vectors in a compatible space by a similarity or distance function, subject to authorized candidate constraints. |
| 2 | Where does similarity search fit in RAG? | After query/document encoding, before reranking and context assembly. |
| 3 | What is dot product? | Sum of coordinate products; measures magnitude-weighted alignment. |
| 4 | What is cosine similarity? | Dot divided by product of vector norms; angle alignment for nonzero vectors. |
| 5 | What is the cosine range? | Between −1 and 1 for real nonzero vectors; not a probability. |
| 6 | Does cosine 1 mean two vectors are identical? | No, positive multiples have the same direction; unit-normalized vectors with cosine 1 coincide. |
| 7 | Does cosine 0 mean completely unrelated documents? | Not necessarily; it means geometric orthogonality, semantics depend on representation. |
| 8 | Does cosine −1 mean logical contradiction? | No; opposite direction is geometric and not guaranteed entailment or contradiction. |
| 9 | What is Euclidean distance? | Square root of summed squared coordinate differences; lower is closer. |
| 10 | What is squared L2 distance? | Sum squared differences; same order as L2, different score/threshold and not itself a metric. |
| 11 | What is Manhattan distance? | Sum of absolute coordinate differences; axis-aligned L1 distance. |
| 12 | What is Minkowski distance? | For p≥1, p-th root of sum absolute differences to power p; L1 and L2 are special cases. |
| 13 | What is cosine distance? | 1−cosine, lower better; triangle inequality need not hold. |
| 14 | What is a true metric? | Nonnegative, symmetric, zero iff equal, obeys triangle inequality. |
| 15 | What is L2 normalization? | Divide nonzero vector by its L2 norm to produce unit length. |
| 16 | Why does raw dot sometimes rank large vectors higher? | Dot includes product of norms as well as cosine angle. |
| 17 | Does scaling query by positive scalar affect raw dot rank? | Not mathematically for fixed documents, but scales raw scores/threshold and may affect numerical issues. |
| 18 | When do cosine and dot produce same ranking? | When document norms are equal for a fixed nonzero query; unit normalize both for equality of scores. |
| 19 | Derive relationship between unit L2 and cosine? | Expand squared distance=2−2q·x=2−2cos. |
| 20 | Convert cosine threshold .8 to squared L2 for unit vectors? | L2²≤.4, L2≤sqrt(.4); both query and doc must be unit. |
| 21 | Is Manhattan equivalent to cosine for unit vectors? | No; L1 depends on coordinate axes and can rank differently. |
| 22 | What if a query is zero? | Reject or explicit fallback for cosine; undefined angle, never report confident match. |
| 23 | What if an indexed document vector is zero? | Flag invalid for cosine, skip or regenerate under a declared policy. |
| 24 | What if embeddings have different dimensions? | Reject incompatible shapes; equal dimension alone also doesn't guarantee same space. |
| 25 | Why store embedding version with index? | Ensure matching encoder/preprocessing/metric; model migrations often require re-embedding. |
| 26 | What is top-k? | A result count cap for highest similarity or lowest distance, not a confidence cutoff. |
| 27 | What is a similarity threshold? | Minimum raw similarity or maximum allowed distance under the selected score contract. |
| 28 | Can top-k return fewer than k? | Yes: filtered corpus, threshold, invalid vectors or no relevant evidence. |
| 29 | Is a cosine of .9 90% confidence? | No; relevance and answer truth require calibration/evidence evaluation. |
| 30 | How calibrate a threshold? | Label dev candidates including no-answer queries; tune operating point, freeze and evaluate held-out. |
| 31 | What is precision vs recall trade-off? | Higher similarity threshold can increase precision but lose positives; measure actual curves and choose risk-sensitive target. |
| 32 | What is exact nearest-neighbor search? | Evaluate all eligible vectors under metric and select top-k deterministically. |
| 33 | What is brute-force exact complexity? | O(Nd) metric work for N d-dimensional candidates, plus top-k selection and metadata/filter work. |
| 34 | How optimize top-k selection? | Use heap or partial selection, or block top-k merge; avoid full global sort when appropriate. |
| 35 | Why can block top-k merge be exact? | Any candidate outside its block's top k already has k better in that block; merge stable local winners. |
| 36 | How handle equal scores? | Define consistent secondary tie-break (e.g., chunk ID); allow tolerance for floating-point comparisons in testing. |
| 37 | What is batched vector scoring? | Matrix product [Q,d]×[d,N] gives [Q,N] scores; block for memory. |
| 38 | How estimate raw vector memory? | N×d×bytes per scalar; add index structures/metadata/replicas separately. |
| 39 | What is high-dimensional distance concentration? | For isotropic random unit vectors cos variance 1/d; real embeddings may have hubs and anisotropy. |
| 40 | What is ANN? | Approximate nearest-neighbor search trades exhaustive scan for efficiency; measure recall vs exact. |
| 41 | What is ANN recall@k? | Overlap with exact top-k under same filters, snapshot and metric, divided by exact eligible top-k size. |
| 42 | What is relevance recall@k? | Fraction of judged relevant documents retrieved in top k, average across answerable queries. |
| 43 | What is MRR? | Mean reciprocal rank of first relevant item, zero for misses. |
| 44 | Why use both ANN and relevance recall? | An index may reproduce exact geometric neighbors that are semantically wrong. |
| 45 | What happens when global top-k is post-filtered? | Eligible matches may be missed; unauthorized IDs/scores must never escape; enforce secure filters. |
| 46 | What is the proper filter strategy? | Trusted tenant, ACL, repo/revision filters before/during search and canonical reauthorization for context/citations. |
| 47 | Why do vector DB scores sometimes look different? | Engine metric convention or score transformation; inspect actual docs, thresholds and directions. |
| 48 | What metric does Faiss L2 report? | Squared Euclidean rather than square root; same ordering, different numerical values. |
| 49 | How choose metrics for Maven RAG? | Follow trained encoder, evaluate domain relevance, add lexical/metadata exact matching, secure filtering and deterministic validation. |
| 50 | What is your production recommendation? | Use exact baseline, measure filtered relevance/latency/cost, calibrate abstention, version metric+model, then scale with ANN and reranking if justified. |
| 51 | Dot formula | Sum q_i x_i. |
| 52 | L2 norm formula | sqrt(sum x_i²). |
| 53 | Cosine formula | dot/(norm(q)×norm(x)). |
| 54 | Cos distance range | 0..2 for nonzero real vectors. |
| 55 | L2² formula | sum (q_i−x_i)². |
| 56 | L1 formula | sum absolute coordinate differences. |
| 57 | Angular distance | arccos(cosine) on unit vectors. |
| 58 | Unit normalization example | [3,4] -> [.6,.8]. |
| 59 | Positive scaling | Cosine invariant, raw dot changes. |
| 60 | Score direction | Cosine/dot ↑; L2/L2²/L1 ↓. |
| 61 | Unit-vector relation | Squared L2 = 2−2cos. |
| 62 | Float32 bytes | 4 bytes/scalar. |
| 63 | One million 768-d vectors | 3.072 GB raw float32 decimal. |
| 64 | Dot computation cost | N×d multiply-adds per exact query. |
| 65 | Tie-break | Stable secondary chunk ID for equal computed scores. |
| 66 | Threshold direction | Minimum similarity or maximum distance. |
| 67 | Precision | Relevant returned divided by returned count (state convention). |
| 68 | Recall | Relevant returned divided by total gold. |
| 69 | F1 | 2PR/(P+R) if P+R>0. |
| 70 | Random unit cosine std | 1/sqrt(d), under isotropic independent model. |
