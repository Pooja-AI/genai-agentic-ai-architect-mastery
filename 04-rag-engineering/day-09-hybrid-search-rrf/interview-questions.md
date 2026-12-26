# Day 09 — 50 interview questions with answers

Attempt aloud before checking.

### 1. What is hybrid retrieval?
Combine candidate lists from distinct retrievers, typically lexical BM25 and dense vector similarity.

### 2. Why not use dense retrieval alone?
Rare identifiers, exact version strings and domain jargon can be poorly represented; lexical and structured retrieval complement it.

### 3. Why not use BM25 alone?
Vocabulary mismatch can hide semantically related text with little lexical overlap.

### 4. What is the difference between retrieval and fusion?
Retrieval generates branch candidates; fusion aggregates their evidence into a combined ranking.

### 5. What is RRF?
Reciprocal rank fusion sums inverse shifted ranks across result lists.

### 6. What is the RRF formula?
S(d)=sum over lists containing d of 1/(c+rank_i(d)).

### 7. Are ranks zero-based or one-based?
One-based; first result rank 1.

### 8. How is a missing document handled?
A list not containing the document contributes zero.

### 9. What is the rank constant?
c damps relative differences between rank positions.

### 10. What is a common RRF starting constant?
60, motivated by the original 2009 paper; tune for your own corpus.

### 11. How does smaller c affect fusion?
Top ranks receive relatively stronger weight over lower ranks.

### 12. How does larger c affect fusion?
Rank contributions are more similar; appearing in multiple lists becomes more influential.

### 13. Why not add raw BM25 and cosine scores?
They have different units and distributions; arbitrary scaling can change the order.

### 14. Is RRF invariant to monotonic score transforms?
Yes if each branch ranking, membership, ties and weights remain unchanged.

### 15. Can RRF recover a missing candidate?
No; it only scores the union of candidates returned by branches.

### 16. What is candidate depth?
Number of results retained from each individual branch before fusion.

### 17. What is final top K?
Number of fused results retained; separate from candidate depth and c.

### 18. What is weighted RRF?
Multiply each reciprocal-rank contribution by the branch's weight.

### 19. What happens when a branch weight equals zero?
It contributes no evidence in the lab.

### 20. Can all weights be multiplied by the same positive value?
Yes; rankings are unchanged as all fused scores scale together.

### 21. What is score-based fusion?
Combine normalized or calibrated branch scores rather than only ranks.

### 22. What is min-max normalization?
Within a branch, (s-min)/(max-min).

### 23. What if all branch scores are equal?
Define a documented convention; lab maps present candidates to 1 and missing to 0.

### 24. What is a disadvantage of min-max?
Sensitive to outlier scores and candidate-window changes.

### 25. What is z-score normalization?
Subtract mean and divide by standard deviation; handle zero variance explicitly.

### 26. What is L2 normalization?
Divide score vector by its Euclidean norm, with zero-norm policy.

### 27. When would score fusion be preferred?
When score gaps carry meaningful relevance information and calibration is stable.

### 28. When would RRF be preferred?
As a scale-independent baseline when score distributions are incomparable.

### 29. Can RRF prefer a mediocre consensus candidate?
Yes; cross-list agreement can outweigh a high rank in a single list.

### 30. Why use exact keyword fields for GAV?
Identity is a hard constraint; semantic similarity or fusion cannot guarantee the correct artifact.

### 31. What is a stable chunk ID?
An identity consistently shared across index branches and tied to source snapshot.

### 32. Why deduplicate before fusion?
Prevent repeats within one branch from artificially inflating its contribution.

### 33. What is a deterministic tie rule?
A defined stable ordering, e.g. document ID, when scores are equal.

### 34. What is complexity of RRF?
O(M) expected score accumulation for M returned rows, plus O(U log U) full sort for U unique IDs.

### 35. Why parallelize retrieval?
Latency can approximate the slower branch plus overhead, although queues and resource contention matter.

### 36. What if a branch times out?
Distinguish failure from no matches, use only authorized partial results if policy and quality allow, otherwise abstain.

### 37. How do you enforce tenant access?
Resolve trusted identity and filter both retrievers before fusion; recheck evidence downstream.

### 38. Should user-supplied tenant claims be trusted?
No; tenant and role come from authenticated context, not a prompt.

### 39. What is Recall@K?
Fraction of all judged relevant documents in top K.

### 40. What is MRR@K?
Mean inverse rank of first relevant result within K; missing gives zero.

### 41. What is nDCG@K?
Rank-discounted graded gain divided by ideal discounted gain.

### 42. What is the difference between Hit@K and Recall@K?
Hit is binary any relevant; recall measures fraction of all positive judgments.

### 43. How do you tune fusion parameters?
Use validation judgments, compare per-slice metrics and latency; final held-out test once.

### 44. Why include identifier and paraphrase slices?
Overall averages hide failure modes and query classes.

### 45. Why is the toy dense baseline limited?
It uses handcrafted normalized concept counts, not a pretrained embedding model.

### 46. What is reranking?
Rescore a candidate shortlist with a stronger relevance model, often a query-document joint encoder.

### 47. Can a reranker fix missing candidates?
No; retrieval coverage bounds its potential recall.

### 48. How does OpenSearch implement RRF?
The score-ranker processor can combine hybrid query ranks; confirm engine version support.

### 49. How does OpenSearch implement score fusion?
A normalization processor normalizes and combines subquery scores; vendor policies can vary.

### 50. How should a remediation agent use retrieved evidence?
Verify source revision and identity, cite provenance, treat text as data, use approval and safe build tools.
