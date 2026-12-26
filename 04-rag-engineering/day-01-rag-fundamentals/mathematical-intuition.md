# RAG mathematics — Day 01, six worked examples
## 1. Document vector comparison
Manually assigned unit vectors q=[0.8,0.6], D1=[1,0], D2=[0.6,0.8], D3=[0,1]. All norms 1; cosine dot results: 0.8, 0.96, 0.6. Ranking D2>D1>D3. Squared Euclidean distances 0.4, 0.08, 0.8; ascending equivalent ranking. Not neural embeddings; chosen solely for intuition. Similarity 0.96 is not 96% correctness/confidence.
## 2. Non-unit cosine
q=[1,2]; doc=[2,1]. Dot=4; norms sqrt5 each; similarity=4/5=.8. doc multiplied by 3 has same cosine but larger dot. Zero vectors cannot be cosine-normalized.
## 3. TF-IDF teaching formula
Corpus: D1="maven build", D2="maven dependency", D3="build test". Vocabulary alphabetical [build, dependency, maven, test]. N=3. df(build)=2, df(dependency)=1, df(maven)=2, df(test)=1. Smooth idf frequent a=1+ln(4/3)=1.287682; rare b=1+ln(4/2)=1.693147. Query "maven dependency": vector [0,b,a,0]; D2 same -> 1.0; D1 [a,0,a,0] -> a²/(sqrt(a²+b²)*sqrt(2a²)) ≈.4280; D3 no query overlap =>0. Use same vocabulary/IDF; unknown words ignored; query with no matched terms no results. Sparse weights are lexical, not contextual learned vectors.
## 4. Index raw weight size & brute force
N=1,000,000 chunk vectors, d=768, FP32 4B per element -> 3,072,000,000 B≈2.861 GiB raw, excluding metadata, index links, replication, text, allocator and overhead. 3 replicas ≈8.583 GiB raw. Exact dot search performs N*d=768 million component products per query; actual latency depends on hardware, memory and batching. ANN tradeoff later.
## 5. Context sizing
Assume generator window 8192 tokens; reserve 1024 output, 512 instructions/template, 256 query/history, 256 margin -> 6144 available evidence tokens. At 450 tokens/chunk plus 30 metadata tokens, floor(6144/480)=12 full equal-size chunks theoretically fit. Do not fill unnecessarily; choose by quality and use actual tokenizer plus varying sizes; demo uses word-count budget for passage bodies only, not real model tokens.
## 6. Retrieval quality
Gold G={P1,P2,P3,P4}. Retrieved rank [P2,X,P1] (K=3). Hits=2; recall@3=2/4=.5, precision@3=2/3=.6667; reciprocal rank=1/1=1, because first relevant at rank 1. MRR over queries: (1+1/3+0)/3=.4444. If no relevant docs expected, treat separately as unanswerable/abstention, not ordinary recall denominator. In lab precision uses requested k even if fewer returned. Generator correctness/faithfulness are separate.
