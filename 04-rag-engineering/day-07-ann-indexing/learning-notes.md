# Day 07 — HNSW, IVF, Product Quantization and ANN
## 1. Why approximate nearest neighbors?
Day 05 compared vectors exactly; Day 06 persisted vector records. Today we learn the structures that avoid exhaustive comparisons. Exact KNN scores all eligible vectors under the chosen metric. ANN retrieves a set that may not contain every exact neighbor, usually reducing retrieval work. Do not confuse ANN recall (agreement with exact neighbors) with relevance recall (human-judged evidence). An exact top-k can be irrelevant if embedding/chunking are poor. ANN is not a different embedding model or a generator.

```mermaid
flowchart LR
 Q[Query embedding] --> I[ANN index]
 I --> C[Candidate IDs + distances]
 C --> R[Optional exact re-score / reranker]
 R --> E[Authorized evidence]
 E --> L[LLM]
 D[Same snapshot + metric] --> X[Exact flat baseline]
 X --> M[Measure ANN recall]
 I --> M
```

## 2. Flat exact search
Given D with shape [N,d], score all eligible vectors (O(Nd) arithmetic), select smallest distance/highest similarity, stable tie-break by ID. An index flat stores all vectors; SIMD/GPU/batching may be efficient. Exact is often sensible on small tenant partitions or highly selective filters. Use as ground truth for ANN comparisons. L2 squared and L2 give equivalent ranking; cosine and dot equivalent only under normalization conditions (Day 05). Match training/metric/embedding contract; same dimension is not compatibility.

## 3. HNSW intuition (Hierarchical Navigable Small World)
Think of a layered road network: high layers have fewer nodes, longer-range shortcuts; lower layers contain denser detailed routes. All points live in layer 0; random exponentially decreasing levels create nested sets. Each node holds neighbor links, not a cluster centroid. Query starts from entry node at highest layer; greedily improve at upper layers, descend with best entry; explore a larger candidate list at bottom. Graph construction and search operate on vector distances, not geography or semantic labels. A graph can have local minima, so approximate recall can be below 100%.
```text
Layer 2:    A -------------------- H
            |                      |
Layer 1:    A ----- D ----- F ---- H
            |       |       |      |
Layer 0:    A--B--C--D--E--F--G--H--I (many links not shown)
```
Original HNSW paper: Malkov & Yashunin, https://arxiv.org/abs/1603.09320. Full algorithm uses proximity graph layers and neighbor selection heuristics to maintain navigation/diversity. Course lab intentionally uses simplified nearest-only pruning; no claim of production HNSW parity.

## 4. HNSW insertion/build
1. Sample max level for new point (higher levels rarer).
2. Start at current top entry; descend greedily on layers above point's sampled level.
3. At overlapping layers, run bounded best-first candidate search using efConstruction, choose up to M neighbors (real algorithms may select by diversity, not just closest).
4. Connect new point and offer reciprocal edges; prune neighbor lists to configured capacity.
5. Update entry if point reaches new highest layer.
Higher layers capture long-range routes. Insertion order, random seed, intrinsic dimension, metric and graph connectivity affect quality. The lab proposes reciprocal links but nearest-only pruning can make graph directed, unlike an idealized undirected diagram. Actual implementations cap degrees and choose heuristics differently at level 0 vs higher. Building indexes can take significant time/RAM; don't assume incremental writes are instantly visible to all queries.

## 5. HNSW query algorithm
For each upper layer, follow improving neighbor distances to a local minimum (ef=1). Pass candidate down. At base, use best-first:
- frontier min-heap nearest first, visited IDs;
- retained best max-heap capped at efSearch;
- expand neighbors of closest frontier point, compute unseen distances;
- if retained heap full and frontier worse than worst retained, stop;
- return k closest retained.
efSearch is a search breadth parameter, not an exact count of distance evaluations; many neighbors can be visited across layers. Require efSearch≥k in learning code. Production APIs may clamp or configure differently. Larger ef can improve recall but cost more work; no universal guarantee of perfect recall or logarithmic worst-case. Disconnected graphs or poor construction can limit recall.

## 6. HNSW parameters
| Parameter | When | Meaning | Typical trade-off |
|---|---|---|---|
| M | build | neighbor connection budget; implementation-specific degree caps | higher often better connectivity, more memory/build |
| efConstruction | build | exploration breadth while adding points | higher potentially better graph, longer build |
| efSearch / ef | query | retained candidate breadth | higher potentially better recall, slower queries |
| k | query | returned neighbors | larger context candidate set and more retrieval work |
Change efSearch without rebuilding in many implementations; M and efConstruction affect built graph and normally require rebuilding to apply to existing data consistently. Production example hnswlib docs: https://github.com/nmslib/hnswlib/blob/master/ALGO_PARAMS.md. Test a grid rather than copy magic values. In-memory graph often suitable for high-recall low-latency search when memory fits; evaluate disk options, filters and updates. HNSW complexity is workload-dependent; empirical sublinear/log-like behavior is not a strict bound.

## 7. IVF (Inverted File Index)
Think of university departments: classify candidates into departments, search likely departments rather than every student. In vector space, train a coarse k-means codebook of nlist centroids, assign each document to nearest centroid (in symbolic example, one list per doc). At query score centroids, probe nprobe closest lists, gather candidates and score exact vectors (IVF-Flat).
```mermaid
flowchart TD
 D[Training vectors] --> K[k-means centroids]
 D --> A[Assign each vector]
 K --> A
 A --> L1[List 1]
 A --> L2[List 2]
 A --> L3[List 3]
 Q[Query] --> C[Nearest centroids]
 C --> L1
 C --> L3
 L1 --> S[Exact scores within selected lists]
 L3 --> S
 S --> T[Top-k]
```
nlist sets partition count/build configuration; nprobe controls search breadth. IVF can miss true near neighbors on opposite side of cluster boundary. Increasing nprobe expands candidate coverage. If all lists probed, IVF-Flat scans all actual eligible vectors and is exact (ignoring numeric tie effects). List balance, distribution drift and centroid quality matter. Training data ideally representative; stale centroids degrade efficiency. Query centroid comparisons also cost work. IVF usually useful with large corpus/batched compute and product quantization; benchmark against HNSW.

## 8. Product quantization (PQ)
PQ reduces memory by approximating a vector with codebook centroids for independent subspaces:
1. Split d-dimensional x into m disjoint subvectors (d divisible by m in demo).
2. Train 2^b centroids per subspace using k-means.
3. Encode vector as m integer codes selecting nearest centroid in each subspace.
4. For query, compute each subspace distance table against centroids once.
5. Approximate squared L2 by sum of looked-up distances (asymmetric distance computation / ADC).
Original query stays uncompressed; stored codes approximate documents. Distortion can change ranking, use exact rerank if raw vectors retained. Scalar quantization reduces each coordinate precision; PQ encodes groups jointly. Binary/OPQ/residual variants exist. The lab uses uint8 for codes (even 4-bit logical codes), not bit packing, and a global PQ-flat scan. It is not a residual IVF-PQ implementation.

## 9. IVF-PQ and reranking
IVF reduces candidate lists; PQ compresses the vectors inside lists. Common variant encodes residual x−coarse centroid; query-to-residual scoring uses appropriate coarse centroid. IVF-PQ trades memory and precision; nprobe controls coarse coverage, m and bits/codebook control compression. Rerank top-R compressed candidates by original vectors (R≥k); cannot recover candidate omitted by coarse search or PQ shortlist. Keeping raw vectors elsewhere adds storage and I/O. Exact vector reranking differs from cross-encoder semantic reranking (Day 10). Faiss index overview: https://github.com/facebookresearch/faiss/wiki/Faiss-indexes.

## 10. Selecting ANN algorithm
| Option | Advantages | Limitations |
|---|---|---|
| Flat | exact, easy baseline, no training | scan cost O(Nd) |
| HNSW | graph search, high recall possible, tune ef | graph memory/build, updates/filtering engine-specific |
| IVF-Flat | coarse clusters, tunable candidate breadth | retain raw vectors, training, cluster imbalance |
| PQ flat | code compression, table scoring | still scans all codes, distortion |
| IVF-PQ | compress + prune candidates | training, approximate scoring, recall trade-off |
Compare hardware, dimension, N, insertion/deletion rate, filter selectivity, data skew, latency/throughput and recall. Build memory/time, compressed index size, raw store, replicas, DR and reindexing add cost. No universally superior index.

## 11. ANN evaluation and access control
For each held-out query, compute exact filtered top-k under same embedding snapshot, metric, precision convention and authorization. ANN recall@k=|ANN∩exact|/|exact|. If eligible rows fewer than k, denominator actual eligible exact result count; no eligible evaluate empty separately. Relevance metrics use human gold evidence. Measure recall distribution (not just mean), latency p50/p95/p99 under target concurrency, ingestion/build time, memory, QPS, source freshness, filter selectivity, costs. Don't compare Python work counter units as identical runtime. Sweep one query knob with fixed build; rebuild for graph M/efConstruction or nlist changes. Use held-out query set and separate tuning/test.
Do not issue global search then rely on postfilter safety: recall can be lost and unauthorized metadata must never escape. Use trusted tenant/repo/role/commit policy, tenant-isolated index or engine integrated filter semantics verified. HNSW filtered traversal may need to navigate noneligible nodes internally (depends on engine); security policy governs storage/access, and don't expose scores/IDs. Exact fallback for small allowed subset. IVF toy mask filters inside selected lists; it may still miss eligible neighbors outside probed clusters. Example no global authorization claims.

## 12. Practical lab and limitations
1,200 synthetic clustered vectors, 32 dimensions, 32 independent queries, k=10. Actual exact L2² baseline, trained KMeans IVF-Flat, simplified incremental HNSW graph, trained PQ codebooks, optional exact rerank. benchmark-results.json gives per-configuration recall, average work (different units), p50/p95 wall time and build times; no production SLA. KMeans trained on index corpus (normal indexing, queries held out); not a semantic embedding benchmark. High cluster separability makes IVF very strong here. No actual proprietary data. For more robust evaluation test random and realistic corpora, difficult boundary cases and filter slices. Use production engines on target hardware. Optional Faiss script not run because package absent.
