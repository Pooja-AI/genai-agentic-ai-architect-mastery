# Day 12 mathematical intuition

## 1. Chunk count, overlap and vector storage
For fixed-length token sequence N, chunk capacity C and overlap O, stride=C-O>0. With nonempty text, count=1+ceil(max(0,N-C)/(C-O)). Example N=1600, C=200, O=50: stride150, chunks=11. Parents C=800 O=0: 2 parents. At float32 and 768 dimensions, child vector payload=11*768*4=33,792 bytes; 2 parent vectors=6,144 bytes; indexing both=39,936 bytes, excludes metadata, ANN structures, storage overhead and compression. The formula assumes final partial chunk retained, not structure-aware splitting.
## 2. Representation dilution
Illustrative 2D query u=[1,0], precise leaf v=[1,0], unrelated sibling w=[0,1]. Normalized average of v,w=[.7071,.7071]. Cosine(u,v)=1, cosine(u,average)=.7071. Large chunk representation may blend unrelated topics. Real encoders are nonlinear; this is intuition, not a universal law.
## 3. Parent scoring and deduplication
Child hits P1/spanA=.9, P1/spanB=.8, P2/spanC=.95. Max aggregation gives P1=.9 and P2=.95 (P2 first); sum gives P1=1.7 and P2=.95 (P1 first). Sum can reward more corroborating evidence or simply many redundant chunks; use calibrated grouping, stable tie breaks and deduplication. Three hits map to two unique parents. Rerank source passages and keep original evidence IDs.
## 4. Context budget
W=8192 tokens, system/tools=800, user/history=1000, output reserve=1200, safety margin=192. Evidence budget=8192-800-1000-1200-192=5000 tokens. Include source headers/separators, actual model tokenizer, tool messages and schema. If each parent is 800 tokens, at most floor(5000/800)=6 whole parents ignoring headers. Compression 1200 -> 450 tokens saves 750 (62.5%, compression ratio 2.667x). Token savings alone are not quality.
## 5. Coverage and evidence density
Gold anchor A plus qualifier B. Context [A,X] gives evidence recall=1/2, precision=1/2, complete=0. Context [A,B,X] gives recall1, precision2/3, complete1. If A and B each 20 words and X 60 words, density=40/100=.4. Compression to [A,B] has density1 and same recall. If B is omitted, answer may reverse the policy; a guarded context builder rejects incomplete bundle.
## 6. Packing problem and atomicity
Groups g have word/token costs c_g and value v_g. Maximize utility under sum of costs <= budget, preserving required facets and dependencies, dedupe overlaps and source spans. Greedy ranked packing not optimal: capacity 10, group costs [8,5,5], values [9,6,6]; simple ranking picks value9, knapsack could choose two groups totaling value12. Actual value is not known at runtime, approximate with relevance/facet scores (never gold labels). Atomic qualifier bundles cannot be split to meet budget.
## 7. Exercise
For N=10000, child C=500, overlap=100, calculate count. Answer 1+ceil(9500/400)=25. For three parents with independent sizes 1400,1200,900 and evidence budget 2500, greedy rank order picks first+third (2300), skips second; relevance and mandatory coverage may justify different selection. Calculate complete evidence rate for individual queries [1,0,1,0,1] -> .6. Run lab budget sweep to inspect all-parent failure under strict budgets and top-down root pruning on multi-root queries.
