# Mock assessment — Day 05 (15 questions, 100 marks, 35 minutes)
Use answer key independently after attempting.

## Fundamentals (5×4=20)
1. Distinguish similarity vs distance and ranking direction. (4)
2. Define dot product and effect of vector magnitude. (4)
3. Define cosine; explain zero vectors and why a score is not probability. (4)
4. Compare Euclidean, squared Euclidean and Manhattan. (4)
5. Define top-k and threshold; why might fewer than k results be correct? (4)

## Mathematics (5×6=30)
6. q=[1,0], A=[.8,.6], B=[2,2]. Compute dot, cosine, L2 for each and identify nearest under each metric. (6)
7. Normalize [3,4], state norm, then prove unit-vector L2²=2−2cos. (6)
8. For unit vectors, convert cosine ≥.75 to L2² and L2 thresholds. Explain condition. (6)
9. N=2M, d=768, float32. Estimate raw vector GB and dot-product multiply-adds per exact query; explain exclusions. (6)
10. Gold=[A,D], retrieved=[B,A,C]. Compute precision@3, recall@3 and reciprocal rank. (6)

## Architect scenarios (5×10=50)
11. Model trained for normalized cosine, but storage uses raw dot and uneven vector norms. Diagnose, fix, validate. (10)
12. Build a threshold evaluation plan with no-answer cases. Explain why .8 cannot be universal. (10)
13. Design secure exact retrieval for multi-tenant Java/Maven documentation, including model/version filters and authorization. (10)
14. Analyze scalability of scanning 10M vectors; propose exact baseline, filtering, batching, ANN comparison and measurements. (10)
15. Search returns a high-scoring PR guideline for a build command question. Design troubleshooting, retrieval improvement and deterministic validation. (10)
