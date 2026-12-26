# Mock assessment — 15 questions, 100 marks, 35 minutes
Try independently. Use the answer key only afterward.

## Fundamentals (5 × 4 = 20)
1. Define chunking and distinguish from tokenization. (4)
2. What happens to retrieval if chunks are too small or too large? (4)
3. Why add overlap? Name two costs. (4)
4. Explain recursive splitting in three steps. (4)
5. Distinguish semantic chunking from semantic retrieval. (4)

## Mathematics and implementation (5 × 6 = 30)
6. T=3,000, C=500, O=100 tokens. Find stride, number of chunks and total indexed tokens using fixed windows. (6)
7. For long documents, calculate duplication multiplier for O/C=25%; give limitation of approximation. (6)
8. a=(1,0), b=(0.6,0.8), c=(0,1). Compute cosine distances a/b and b/c; with threshold 0.3 decide where to split. (6)
9. 500,000 vectors, 1,536 dimensions, float32. Estimate raw GB and list costs excluded. (6)
10. W=16,384, P=3,000, R=1,500, H=500. Find evidence budget and decide whether six 1,800-token chunks plus 600 tokens citation wrappers fit. (6)

## Architect scenarios (5 × 10 = 50)
11. Design chunk policies for Java source, POM XML and a PDF runbook. Include metadata and fallback. (10)
12. A child hit's parent belongs to a different role or revision. Design safe expansion and deduplication. (10)
13. Retrieval returns many overlapping duplicate windows; propose a diagnosis and tuning/evaluation plan. (10)
14. Define a fair experiment comparing fixed, recursive and parent-child methods for real enterprise RAG. Include retrieval and generation metrics, latency/cost, and a held-out split. (10)
15. Design a safe migration from 512-token fixed chunks to structure-aware hierarchy across one million indexed vectors. Include versioning, ACL, validation, cutover and rollback. (10)
