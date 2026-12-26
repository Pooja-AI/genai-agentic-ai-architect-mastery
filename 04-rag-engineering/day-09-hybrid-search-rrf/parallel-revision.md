# Parallel revision (15 minutes optional)
| Earlier topic | Active recall | Connection |
|---|---|---|
| Module 03 | Query/key dot product vs cosine? | Different notions of relevance; attention is not search |
| Day 03 | Why preserve document/chunk IDs? | Join results, cite source |
| Day 04 | Bi-encoder training and embedding limitations? | Semantic retrieval is model-dependent |
| Day 05 | Cosine similarity and normalization? | Raw score scale mismatch |
| Day 06 | Vector database metadata filters? | Consistent authorization |
| Day 07 | ANN recall vs relevance recall? | Candidate truncation limits fusion |
| Day 08 | What do k1,b and IDF do? | Lexical score is query-dependent |
Exercise: calculate RRF for lexical [A,B,C], dense [D,B,A], c=10. A comes first (1/11+1/13 ≈ .16783), B second (2/12≈.16667), D=.09091, C=.07692. Explain why A marginally wins: rank 1 and 3 have slightly more reciprocal weight than two rank 2. 
