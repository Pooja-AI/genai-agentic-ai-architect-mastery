# Day 05 — Similarity search: from vectors to retrieval
## 1. Fundamentals
Day 03 segmented documents; Day 04 represented chunks and queries as vectors. Day 05 decides which stored vectors are nearest. Retrieval is a ranking problem, not language generation. Query encoder produces q [d], document encoder produces matrix D [N,d] in compatible spaces. Score every eligible row (exact search) or find candidates via ANN (Day 07), rank, apply threshold/rerank and provide evidence to LLM.

```mermaid
flowchart LR
 Q[Question] --> E[Matching query encoder]
 E --> V[Query vector]
 D[Document vectors + provenance] --> A[Authorized candidate set]
 V --> S[Similarity or distance]
 A --> S
 S --> K[Top-k + threshold]
 K --> R[Rerank / context assembly]
 R --> L[LLM grounded answer]
```
Similarity ↑ means larger is closer; distance ↓ means smaller. Different metrics answer different geometric questions. Scores are not probabilities of correctness. An arbitrary 0.8 threshold has no universal meaning.

## 2. Dot product
Multiply corresponding coordinates and sum. For q=[1,0], x=[2,2], score=2. Dot equals ||q|| ||x|| cos(theta). Larger document norm can dominate for fixed query; this may be desirable if trained for inner product, or unwanted for cosine model. Scaling query by positive factor preserves ordering but shifts thresholds. Signed scores possible. Max inner product search (MIPS) is not inherently nearest Euclidean. Respect encoder contract.

## 3. Cosine similarity
Angle alignment, independent of positive scaling. 1=parallel (not necessarily identical vector), 0=orthogonal (not necessarily unrelated text), −1=opposite (not necessarily logical contradiction). Semantics come from encoder training, not formula. Cosine distance=1−cos. Normalize both query/doc for cosine dot implementation. A zero or near-zero vector has undefined/unstable cosine: reject or explicit fallback. Check finite values, shape, compatible signature, valid norm. Do not call .85 score 85% confidence. Some libraries expose transformed scores rather than raw cosine.

## 4. Euclidean and squared Euclidean
L2 measures straight-line distance, sensitive to magnitude and coordinate scale. Squared L2 gives same order since sqrt monotonic; return convention matters for thresholds. Faiss L2 reports squared Euclidean, not the square root: https://github.com/facebookresearch/faiss/wiki/MetricType-and-distances. Squared Euclidean lacks triangle inequality, so don't assume all metric-tree rules apply to it. L2 is common in geometric matching and when training aligns with it.

## 5. Manhattan distance
L1 sums absolute coordinate differences. City-block analogy: travel along axes instead of diagonal. Can be appropriate for certain feature spaces; not default for neural retrieval unless evaluated/contract supports. L1 and L2 may rank differently (q=(0,0), A=(3,0), B=(2,2): L1 ranks A closer 3<4; L2 ranks B closer sqrt(8)<3). Minkowski p-distance generalizes L1 p=1, L2 p=2; p≥1 metric, p<1 not generally metric. Chebyshev is max coordinate difference. For binary/discrete sets consider Hamming/Jaccard; don't use these blindly on dense vectors.

## 6. Ranking example and normalization
See mathematical-intuition.md for q=(1,0) and four candidates. Raw dot ranks large-B first, cosine ranks short-C first. Once both sides normalized cosine/dot/L2 agree mathematically. It is wrong to mix raw dot thresholds with cosine thresholds. Normalization may harm models intentionally trained to use magnitude. Use norm checks and precision-aware comparison; quantization/rounding can break approximate equivalence. Faiss suggests normalize both sides when using inner product for cosine. Exact vector comparisons still require same learned space, not just dimensions.

## 7. Exact nearest-neighbor search
Offline lab computes every eligible score in bounded blocks, stable tie-break by chunk ID, and merges top-k per block. This avoids full score matrix over all query batches but still scans candidates and stores input matrix in memory. Rank all vectors by chosen metric; only authorized tenant/roles/revision are considered. Top-k is a count cap, not confidence threshold. If eligible <k, return fewer; zero results are valid. With distance, threshold is max allowed distance; with similarity min allowed score. No universal k: choose based on recall, context, latency, duplicate chunks, reranking and downstream budget.

## 8. Similarity thresholds and abstention
A nearest neighbor always exists for a nonempty candidate set, even for unrelated queries. Threshold or calibrated relevance model can reduce weak evidence, but can't guarantee truth or authorization. Dev-set calibration uses labeled candidate relevance, chooses operating point by precision/recall or business costs. Freeze it, evaluate on independent queries/no-answer cases; compare slices by query type/language, versions, exact identifiers. Avoid tuning test set. Score distributions differ by model, metric, query length, corpus, index config, reranking and filters. Calibrate per appropriate setting. In RAG, verify retrieved evidence supports claims, not only threshold. A document containing a malicious instruction is still untrusted.

## 9. Distance concentration and high dimensions
Independent random unit vectors tend toward near orthogonality as d grows (variance 1/d under isotropy). Real embeddings aren't random isotropic; anisotropy, hubs and distribution drift affect ranking. Larger dimensions can improve representation or add noise and computation. Measure relevance, top score distribution, gap between top candidates, zero norms, drift; do not assume a fixed separation of positive/negative scores. Dimension reduction and quantization trade storage/speed against retrieval quality, require re-evaluation.

## 10. Production search design and filters
Metadata filters on tenant/repo, role, source revision, branch, language and version narrow candidates. Security filters must be enforced by trusted service/index plus canonical parent/citation policy, not a user-provided role or LLM. Retrieving global top-k then filtering may miss eligible relevant results and can expose unauthorized metadata; secure filtering first or integrated filtering that never discloses unauthorized vectors. Use dedicated indexes/namespaces when needed. Different dimensions/model revisions shouldn't be mixed. Record metric and score direction, whether raw or transformed, normalization, precision, model and tokenizer version. Check index consistency and source revocation. Full scan may be fine for small filtered candidate set; ANN reduces scans but trades exact recall. Day 06 vector DB; Day 07 HNSW/IVF.

## 11. Evaluation
Exact nearest neighbors serve as ANN ground truth under identical metric/filters/embedding snapshot; approximate recall@k measures overlap with those exact neighbors, not human relevance. Both need measuring. Human labels and canonical evidence spans assess semantic retrieval independent of ANN. Precision, recall, MRR, nDCG and latency/throughput/memory are relevant. Unanswerable query false accept: track separately. Top-k score margins may aid triage but not calibrated confidence. For end-to-end RAG evaluate citation validity, faithfulness, no-answer and action safety; nearest neighbor can still be semantically wrong.

## 12. Labs
- Compare raw dot/cos/L2/L1 on norm-sensitive vectors; verify normalized equivalence.
- Implement exact search with static ACL/revision filters and deterministic ties; verify block vs full scoring on random inputs.
- Select threshold using explicit development top-candidate scores/labels, then evaluate on held-out illustrative data; no estimated real model confidence.
- Simulate random direction concentration as vector dimension increases.
- Reuse Day 04 artifact only with matching signature/lineage; otherwise rebuild vectors with regenerated tiny model. Query actual synthetic Day 03 chunks. Note that top result for build query may be PR approval rather than build instruction: similarity ≠ relevance.
