# Day 07 — 70 revision points

| # | Topic | Quick answer |
|---:|---|---|
| 1 | What is ANN? | Approximate nearest-neighbor search finds likely close vectors without exhaustive scoring; may miss exact neighbors. |
| 2 | What is exact KNN? | Score all eligible vectors under the metric and take true top-k with tie rules. |
| 3 | Why use ANN? | Reduce query work at scale while meeting measured recall/latency targets. |
| 4 | What is ANN recall@k? | Intersection of ANN result with exact filtered top-k divided by actual exact result count. |
| 5 | ANN recall vs relevance recall? | ANN measures agreement with geometry; relevance measures judged evidence; both matter. |
| 6 | What is HNSW? | Hierarchical Navigable Small World graph index with nested proximity graphs and long-range shortcuts. |
| 7 | Why use multiple layers? | Sparse upper layers navigate broadly; dense base refines local candidates. |
| 8 | Which layer contains every point? | Layer 0, the base graph. |
| 9 | How are HNSW levels assigned? | Random exponentially decaying distribution, higher levels increasingly rare. |
| 10 | What is HNSW entry point? | A node in highest available level from which search starts. |
| 11 | Explain HNSW query. | Greedy descent in upper layers, bounded best-first exploration at base, return best k. |
| 12 | What is M? | Link connection budget during build; degree caps implementation-specific. |
| 13 | What is efConstruction? | Candidate exploration breadth during insertion; impacts construction quality and time. |
| 14 | What is efSearch? | Breadth of retained search candidates; impacts recall and query work, not exact number visited. |
| 15 | Should efSearch be less than k? | No in typical usage; ensure adequate breadth for requested k and check implementation. |
| 16 | What happens if M increases? | Often stronger connectivity and recall, with larger graph and build cost; measure. |
| 17 | Can efSearch be changed without rebuilding? | In many engines yes; M and efConstruction affect graph build. |
| 18 | Why is HNSW approximate? | Greedy/limited exploration and graph connectivity may miss closer nodes. |
| 19 | Is HNSW guaranteed O(log N)? | No blanket worst-case guarantee; practical performance depends on graph/data/configuration. |
| 20 | What is a neighbor diversity heuristic? | Select links to cover different directions rather than only nearest points, improving navigability. |
| 21 | Why use visited set? | Avoid repeated evaluation/cycles during traversal. |
| 22 | What is a candidate heap? | Priority structure to explore nearest frontier and retain best bounded results. |
| 23 | What is IVF? | Inverted file index groups vectors into coarse centroid lists and scans selected lists. |
| 24 | What is nlist? | Number of coarse clusters/lists, build configuration. |
| 25 | What is nprobe? | Number of lists searched at query time. |
| 26 | What trains IVF centroids? | Often k-means minimizing within-cluster squared distance, representative vectors. |
| 27 | What if nprobe increases? | More candidate lists, usually improved recall at higher scoring work. |
| 28 | When is IVF-Flat exact? | When every eligible vector is scored (e.g. all lists probed) under same metric and snapshot. |
| 29 | Why can IVF miss nearest neighbors? | The nearest document's assigned list may not be among closest probed centroids. |
| 30 | How estimate IVF candidate count? | Uniform approximation N×nprobe/nlist plus centroid search; skew matters. |
| 31 | What is PQ? | Product quantization represents subvectors with indices into independent trained codebooks. |
| 32 | What is a subquantizer? | A codebook for one group of vector coordinates. |
| 33 | What is the number of centroids for b bits? | 2^b per subspace. |
| 34 | How many code bytes per vector? | Ideal packed ceil(m×b/8); actual formats may pad, add IDs or use uint8. |
| 35 | What is ADC? | Asymmetric distance computation compares raw query against quantized stored codes via lookup tables. |
| 36 | Is PQ distance exact? | Exact to reconstructed quantized vector under squared L2, approximate to raw vector. |
| 37 | What is IVF-PQ? | Use coarse IVF to prune candidates and PQ (often residual) for compact approximate scoring. |
| 38 | Scalar quantization vs PQ? | Scalar approximates individual coordinates; PQ encodes subvectors jointly. |
| 39 | Why rerank PQ candidates? | Exact raw scores can repair ordering among shortlisted candidates, but can't recover omitted items. |
| 40 | Exact vector reranking vs cross-encoder reranking? | Raw distance restores metric order; cross-encoder evaluates semantic pair relevance. |
| 41 | How choose HNSW vs IVF? | Evaluate recall, data size/dimension, latency/QPS, memory/build, filters, updates and operations. |
| 42 | How compare ANN indexes fairly? | Same corpus/model/metric/authorized filters and exact baseline, independent queries, target hardware. |
| 43 | What is the impact of filtering on ANN? | May reduce recall/available candidates depending on integration and selectivity; test and exact fallback. |
| 44 | Why avoid postfilter-only multi-tenancy? | Global top-k may omit authorized hits and unauthorized metadata must never escape. |
| 45 | What is a production recall-latency curve? | Measure mean/tail recall and p95/p99 as query breadth changes, select operating point. |
| 46 | What if corpus distribution changes? | Monitor centroid imbalance/graph quality/relevance; consider retrain/rebuild and versioned migration. |
| 47 | How estimate graph memory? | Raw vector bytes plus link budgets/levels/IDs/allocator and metadata; implementation-specific. |
| 48 | How handle deletions? | Use engine-supported deletion/reindex/compaction, tombstone current source and revoke caches/citations. |
| 49 | What role does ANN play in Maven remediation? | Find candidate evidence; use metadata/lexical exact artifact matching and deterministic tools for actual versions. |
| 50 | What is your architect-level approach? | Exact baseline, tune index under held-out workload and security constraints, version deployment, monitor recall/freshness/latency and rollback. |
| 51 | Exact scoring complexity | O(Nd) arithmetic plus selection. |
| 52 | HNSW level probability | Illustrative P(L>=l)=M^-l, expected N/M^l. |
| 53 | HNSW base degree | Often larger than upper layer; implementation-specific (demo 2M). |
| 54 | efSearch vs visits | Candidate breadth; total evaluations may exceed ef. |
| 55 | Build-time parameters | M/efConstruction/nlist/PQ codebooks; rebuild to change existing index. |
| 56 | Query-time parameters | efSearch/nprobe/shortlist size k or R. |
| 57 | Graph traversal | Greedy upper descent, bounded best-first base. |
| 58 | K-means objective | Minimize within-cluster squared distance. |
| 59 | Centroid assignment | Choose closest centroid for each vector. |
| 60 | IVF candidates | Approximately N×nprobe/nlist for balanced lists. |
| 61 | IVF all probes | Exact IVF-flat under same filters and metric. |
| 62 | PQ subspace width | d/m when equal-sized groups. |
| 63 | PQ codebook centers | 2^b per group. |
| 64 | PQ packed bytes | ceil(m×b/8). |
| 65 | 768d float32 | 3072 bytes/vector. |
| 66 | 96×8-bit PQ | 96 logical bytes/vector, 32x ideal raw/code ratio. |
| 67 | PQ codebook bytes | 2^b×d×4 for float32 centroids. |
| 68 | Exact rerank | Rescore shortlist only, raw vectors needed. |
| 69 | ANN recall denominator | Size of actual exact eligible top-k, empty handled separately. |
| 70 | Security contract | Same tenant/revision/model scope for exact baseline and ANN; trusted authorization. |
