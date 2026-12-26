# Answer key — 100 marks
1. (5) Reorder bounded candidates (3); initial retrieval optimizes coverage/scalable search (2).
2. (5) Independent encodings (3); query-dependent joint token states (2).
3. (5) [CLS] query [SEP] doc [SEP] (2); joint Transformer (2); pooled relevance head (1).
4. (5) Query/document token attention over combined sequence (3); context-specific relationships (2).
5. (5) Monotonic mapping (2); calibration must be measured against independent labels (3).
6. (5) Individual label (2); relative positive-negative (2); list-level objective (1).
7. (5) Confusable negatives teach discrimination (3); split by query/source/time to avoid leakage (2).
8. (5) Candidate coverage upper bound (3); absent evidence outside reorder set (2).
9. (5) Compute grows with pair count (2); vanilla attention quadratic in length (2); batching affects throughput/latency (1).
10. (5) Handcrafted features and shared synthetic corpus/labels (3); independent real frozen evaluation and pretrained baseline needed (2).
11. (10) logits [.7071,0] (3), softmax [.66976,.33024] (3), output [1.66048,1.33952] (4).
12. (10) .8808 (3), .1269 (3), ln(1+exp(-1.5))=.2014 (3), low loss for correct margin (1).
13. (10) 2/3 (2), 1 (2), 1/2 (2), [3/log2(3)+1/2]/[3+1/log2(3)]≈.659 (2); reordered MRR and nDCG increase to 1 (2).
14. (10) Exact GAV structured lookup (2), scoped parallel retrieval/fusion (2), bounded model scoring with validated scope (2), safe fallback/abstain (2), provenance and approval (2).
15. (10) Same shortlist comparisons (2), validation/test split (2), ranking+coverage+system metrics (3), depth and truncation cost/latency tradeoff (3).
90–100 strong topic readiness; 80–89 revise; 65–79 repeat lab; below 65 revisit fundamentals. Not a hiring prediction.
