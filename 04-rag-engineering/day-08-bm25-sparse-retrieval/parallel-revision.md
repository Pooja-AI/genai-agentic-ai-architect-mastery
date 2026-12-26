# Parallel revision — 15 minutes (optional)
| Prior skill | Recall question | Connection |
|---|---|---|
| ML | What is a held-out test set? | tune k1,b on validation only |
| NLP | Tokenization vs normalization? | analyzer controls term identity |
| Transformers | Why are subword tokens not search terms? | model tokenizer and lexical analyzer serve different objectives |
| Day 03 | Why chunk? | length normalization and contextual matching |
| Day 04 | Bi-encoder retrieval? | lexical complement to dense vectors |
| Day 05 | Cosine/dot? | normalized TF-IDF uses cosine |
| Day 06 | Vector database metadata? | authorization and version constraints |
| Day 07 | ANN recall vs relevance recall? | index approximation differs from gold answer relevance |
Practice: without notes draw both indexes, explain a query that favors each, then calculate MRR from [1,2,missing,4].
Answer: .4375. Schedule spaced recall D+1, D+3, D+7.
