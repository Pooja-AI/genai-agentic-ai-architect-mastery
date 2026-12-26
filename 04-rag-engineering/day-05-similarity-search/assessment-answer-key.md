# Answer key — Day 05
1. (4) Similarity larger better (2), distance smaller better (2).
2. (4) Sum coordinate products (2), dot=norm product×cos; large document norm can raise score (2).
3. (4) Dot/(norms) (2), zero undefined (1), cosine not calibrated probability (1).
4. (4) L2 sqrt sum squared differences (1), squared L2 same ranking but different threshold (1), L1 abs sum (2).
5. (4) Top-k count cap (2); threshold min similarity/max distance and fewer if no authorized sufficient results (2).
6. (6) A dot .8, cos .8, L2 sqrt(.4)≈.632 (2); B dot 2, cos .7071, L2 sqrt(5)≈2.236 (2); dot B, cosine and L2 A (2).
7. (6) Norm 5, normalized [.6,.8] (3); expand q·q+x·x−2q·x=2−2cos for unit vectors (3).
8. (6) L2²≤.5 (2), L2≤sqrt(.5)≈.7071 (2), both vectors unit norm (2).
9. (6) 2M×768×4=6.144GB raw (2); 1.536B multiply-adds/query (2); excludes ANN, metadata, bandwidth, ranking/filters (2).
10. (6) Precision 1/3 (2), recall 1/2 (2), RR 1/2 (2).
11. (10) Explain norm bias (2), follow model contract/normalize both (2), preserve index/model versions (2), verify normalized metric identity and threshold conversion (2), domain eval/shadow rollout (2).
12. (10) Label positives/negatives on dev (2), choose operating point precision/recall/cost (2), freeze and test separate set/slices (2), score distribution model/corpus dependent (2), abstention and evidence checks (2).
13. (10) Authenticate/current policy (2), compatible query/doc model and metric (2), filter tenant/repo/revision before scoring (2), parent/citation/cache reauthorize (2), audit and negative tests (2).
14. (10) O(Nd) and memory (2), scope filters/partition (2), batched/block exact baseline (2), ANN compare exact recall under same filters plus gold relevance (2), p95/cost/memory/latency SLA (2).
15. (10) Inspect actual evidence/gold and score contract (2), check chunk/embedding/revision (2), lexical/hybrid and metadata filters (2), rerank/threshold and no-answer (2), deterministic Maven build/approval gates (2).
85–100 strong practice; 70–84 revisit gaps; below 70 repeat lab.
