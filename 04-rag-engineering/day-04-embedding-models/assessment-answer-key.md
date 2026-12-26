# Answer key — Day 04
1. (4) Learned lookup matrix (1); context-dependent activations (1); pooled/learned retrieval vector and matching objective (2).
2. (4) Sparse many zeros, TF-IDF or learned sparse (2); dense continuous vector with learned/co-occurrence geometry e.g. sentence model/SVD (2).
3. (4) Same token lookup can differ in context (2); attention/positions/layers produce different contextual states (2).
4. (4) Sum valid states divided by valid count (2), ignore padding mask and handle empty input (2).
5. (4) Separate query/document with precomputed documents for fast retrieval (2); joint pair relevance score for reranking (2).
6. (6) 50,000×768=38.4M (3); [32,384] (3).
7. (6) z=[2,3] (2), norm sqrt(13)≈3.606 (2), [0.555,0.832] (2).
8. (6) Dot=.6 (2), cosine=.6 (2), squared distance=2−1.2=.8 (2).
9. (6) [4,1.5,.5] (2), p≈.899 (2), −ln(p)≈.1064 (2).
10. (6) 2M×768×4=6.144 GB (3); float16 3.072 GB raw (2), excludes index/text etc (1).
11. (10) Domain paired query/evidence (2), genuine hard negatives (2), in-batch contrastive CE (2), avoid/mask false negatives (2), source/time split and held-out eval (2).
12. (10) Overfit/domain mismatch or narrow training features (2), compare fair held-out slices (2), inspect negatives/tokenization/truncation (2), improve training/hybrid candidates (2), choose using quality/latency/cost not loss (2).
13. (10) Domain query slices and baseline (2), lexical/metadata exact artifact filters (2), compare candidate models and dimensions (2), ACL/data residency/license (2), latency/fidelity/cost (2).
14. (10) Different learned spaces even same d (2), parallel versioned re-embedding and query version (2), ACL/filter/deletes preserved (2), shadow evaluation (2), atomic routing and rollback (2).
15. (10) Batch by token budget plus separate online SLA (2), idempotency/retry/DLQ (2), shape/finite/length contract (2), current ACL and lineage (2), monitor p95, lag, quality and cost (2).
Score ≥85: strong practice result; 70–84 revisit gaps; below 70 rerun lab and explain concepts aloud.
