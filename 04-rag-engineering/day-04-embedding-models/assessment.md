# Mock assessment — Day 04
15 questions, 100 marks, 35 minutes. Use answer key afterward.

## Basics (5×4=20)
1. Distinguish token embedding matrix, contextual token state and retrieval embedding. (4)
2. Explain sparse vs dense representation, with examples. (4)
3. Why can “spring” have different contextual states? (4)
4. Explain masked mean pooling and how padding is handled. (4)
5. Explain bi-encoder and cross-encoder, with retrieval use case. (4)

## Mathematics (5×6=30)
6. Vocab 50,000, hidden 768. How many lookup parameters? After pooling and projection to 384, what is shape for 32 chunks? (6)
7. Pool [[1,2],[3,4],[99,99]] with mask [1,1,0]. Compute norm and normalized vector. (6)
8. Unit vectors a=[1,0], b=[0.6,0.8]. Compute dot, cosine and squared Euclidean distance. (6)
9. Contrastive positive similarity 0.8, negatives 0.3 and 0.1, temperature 0.2. Calculate logits, positive softmax probability and CE. (6)
10. 2M vectors, 768 dimensions, float32. Calculate raw decimal GB and compare float16. (6)

## Architect scenarios (5×10=50)
11. Explain how to train a domain-specific retrieval dual encoder using positives, hard and in-batch negatives; address false negatives and leakage. (10)
12. A model returns low training loss but poorer Recall@3 than BM25. Diagnose and decide next steps. (10)
13. Design embedding selection for Java/Maven remediation, including exact artifact IDs and privacy. (10)
14. Migrate an existing 768-dimensional model to another 768-dimensional model. Explain why equal dimensions aren't enough and safe migration. (10)
15. Design a production embedding service for a million chunks, including batching, retries, version/ACL/truncation checks and observability. (10)
