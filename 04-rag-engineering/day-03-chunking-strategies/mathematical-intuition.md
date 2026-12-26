# Mathematical intuition — Day 03

## Fixed and overlapping windows

Let T = sequence length, C = maximum chunk length, O = overlap, S = C - O = stride. All lengths use the **same** unit (production: tokenizer tokens; lab: words). Require C > 0, 0 ≤ O < C.

- T = 0: N = 0.
- 0 < T ≤ C: N = 1.
- T > C: N = 1 + ceil((T − C)/(C − O)).

Take T=2,000, C=512, O=64. S=448. N=1+ceil(1,488/448)=5. The starts are 0, 448, 896, 1344, 1792; the final chunk has 208 tokens. Total indexed tokens = T + (N−1)O = 2,256. Exact overhead = 12.8%. For large T, duplication multiplier is approximately C/(C−O)=1.1429; at 25% overlap, 1.3333. This formula only applies to contiguous fixed windows without a redundant final window, not variable-size recursive or semantic chunks.

For a span of L tokens with L ≤ O+1, fixed chunks with integer indexing and O overlap ensure the span fits wholly in at least one chunk (if within the document); longer spans may still straddle boundaries. Overlap does not make irrelevant chunks relevant.

## Cosine similarity and semantic boundaries

For two sentence vectors a and b, cos(a,b) = (a·b)/(||a|| ||b||). Define distance d=1−cos(a,b). Identical direction -> 0 distance. Orthogonal -> 1; antiparallel -> 2 (signed embeddings). Split where d passes threshold, subject to min/max sizes. For a=(1,0), b=(0.8,0.6), cosine=0.8; distance=0.2. For c=(0,1), d(b,c)=0.4. A threshold 0.3 would split between b and c. For nonnegative TF-IDF, d is typically 0..1. Real neural models can return signed values. Percentile thresholds choose unusually large gaps relative to a document; absolute thresholds need calibration and model-version tracking. Blank/zero vectors need handling.

## Capacity

N=1,000,000 chunks, d=768 embedding dimensions, float32=4 bytes: raw vectors = 3,072,000,000 bytes = 3.072 GB ≈ 2.86 GiB. This excludes ANN graph, search replicas, text, metadata and indexes. If overlap increases vector count by 33%, raw vector bytes increase similarly under a fixed dimension. Index count varies with exact document sizes.

If 4M original model tokens become 5M indexed tokens, and hypothetical embedding rate is $0.10 per million tokens, one full embedding run costs $0.50 (excluding requests, storage, processing). Illustrative only; use provider-specific token counting and pricing.

## Generation context budget

W = model context limit, P = system+query+history+format tokens, R = reserved output tokens, H = safety margin.
B = W − P − R − H. For W=8,192, P=1,500, R=1,000, H=500: B=5,192 tokens for evidence. Count source labels, separators and actual model tokenizer; selected raw chunks alone aren't enough. 5 × 1,000 is under 5,192 only if wrapper overhead fits. Smaller chunks permit more varied sources; larger chunks can preserve reasoning context but consume capacity. Parent expansion must be capped and deduplicated.

## Evaluation

Span-hit@k = number of queries with at least one returned chunk containing the complete annotated evidence span / total queries. This is a simplified binary retrieval success metric, not full multi-evidence recall. MRR = (1/Q) sum 1/rank(q) (miss=0). For multi-evidence, annotate all required spans per query, evaluate coverage and answer correctness separately. Record context token volume, p95 latency, index size and ingestion cost. Compare strategies at the same embedding model, data split, retrieval parameters, access policy, and evidence budget (and disclose when top-k has different context sizes).
