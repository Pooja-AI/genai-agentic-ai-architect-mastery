# Day 07 — ANN mathematics

## Exact distance baseline
Squared L2 = sum_i (q_i−x_i)^2; lower is better. Unit vectors: squared L2=2−2cos. N×d work: 10M×768=7.68B coordinate operations (multiply-adds for dot; L2 also subtracts). N=10M,float32,d=768 ->30.72GB raw decimal. Flat search does not require ANN training.

## HNSW level assignment
Example simple distribution: level=floor(−ln(U)/ln(M)), U uniform in (0,1]. P(level≥l)=M^(−l); expected nodes at layer l=N/M^l. For N=1,000,000 and M=16: base 1M, level1≈62,500, level2≈3,906, level3≈244. Expected, not exact; actual algorithms may use related configurable multiplier. Expected highest level on order log_M N. This doesn't prove logarithmic search time. Neighbor budget/graph quality and intrinsic dimension affect traversals.
Memory illustration: for 32-bit link IDs and base max degree 2M, M=32 -> 2×32×4=256 bytes per vector for fully allocated base links. For 10M points raw base links≈2.56GB plus upper levels/headers/allocator/vector payload; actual engine structures differ. Faiss index factory memory docs provide this type of estimate, not a full sizing plan.

## IVF and k-means
Objective: minimize sum over data points ||x_i−c_{a(i)}||².
Assignment a(i)=argmin_j distance(x_i,c_j). Update centroid=mean of assigned vectors. Iterate to convergence/limit; sensitive to initialization and data distribution. For example, points (1,1),(2,1),(8,8),(9,8) with two groups: centroids (1.5,1),(8.5,8). New q=(7,7) closest to second centroid. With nprobe=1 compare only second list; cross-boundary neighbor can be missed.
N=1M,nlist=1,000, nprobe=10, ideally equal list size=1,000 ->10,000 data candidates, ~1% corpus. Add 1,000 centroid comparisons with flat coarse quantizer. Actual uneven lists can differ widely; nlist too high may add training/centroid cost. No universal sqrt(N) law; tune workload.
If 32 lists and probe all 32, IVF-Flat returns exact neighbors for same metric/eligible set.

## PQ code size and ADC
d=768, m=96 subquantizers =>8 coordinates each. b=8 bits/code →256 centroids/subspace. Code bytes=m*b/8=96 bytes; raw float32 vector=3072 bytes ->32x ideal per-vector code compression. Codebook m*256*(d/m)*4 =256*d*4=786,432 bytes. At 10M points code data≈0.96GB, excluding codebook, IDs (e.g. 8 bytes/vector), coarse centers, raw rerank copies, indexes, metadata/replicas. For b=4,m=96 packed 48 bytes; uint8 storage would be 96 bytes unless packed.
Toy d=4,m=2 codebooks: c0=[[0,0],[2,2]], c1=[[0,0],[1,1]]. x=[2.1,1.9,.9,1.2] encodes [1,1]; xhat=[2,2,1,1]. q=[1,2,1,0]. ADC distance=(1−2)^2+(2−2)^2+(1−1)^2+(0−1)^2=2, equals L2² to reconstructed xhat, not exact to x (2.67). Distance table per subspace: query-to-centroid L2²; look up selected code and sum.
Rerank R candidates via raw distance. Recall cannot exceed coverage of gold in shortlist. For full raw rerank over all N, exact but loses pruning benefit.

## ANN recall vs human relevance
Exact gold=[a,b,c,d,e]; approx=[a,c,d,f,g] => ANN recall@5=3/5=.6. Relevance gold may differ. Mean recall across answerable queries; for empty eligible set measure empty behavior rather than divide by zero. Latency p95 quantile, QPS concurrency, build time and storage separate. Plot recall versus latency on target workload; never compare work counters for codes and full distances as equal operations.
