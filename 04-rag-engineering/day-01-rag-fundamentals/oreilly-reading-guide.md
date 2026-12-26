# Focused reading — 15 min
Search these within your O'Reilly subscription; title availability not verified.
| Book | Author(s) | Search target |
|---|---|---|
| AI Engineering | Chip Huyen | RAG architecture, context construction, evaluation |
| Hands-On Large Language Models | Jay Alammar, Maarten Grootendorst | Semantic search and retrieval-augmented generation |
| Designing Machine Learning Systems | Chip Huyen | Data pipelines and production evaluation |
Read abstract/intro of Lewis et al. https://arxiv.org/abs/2005.11401. Distinguish original trainable RAG from common modular pattern. Read Sentence Transformers semantic search https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html. Search OWASP GenAI for embedding risks, indirect injection. Make five flashcards: RAG, embedding vs token vector, lexical vs dense, RAG vs tuning vs tools, retrieval vs generation evaluation.

## Optional next lab (not run)
After separately installing sentence-transformers and obtaining an approved checkpoint (e.g. all-MiniLM-L6-v2) in an isolated environment, encode synthetic allowed passages and a query with compatible model instructions and compare cosine to lexical ranking. Check actual dimension, normalization and model card. Do not send internal documents to unapproved model endpoints; local download may need network. Day 04 will cover actual embedding models in depth. The core Day 01 lab makes no download.

Optional script: `optional-neural-retrieval.py` (syntax-checked, not executed; requires approved checkpoint and sentence-transformers). Run separately: `python optional-neural-retrieval.py --model <approved-local-model-path>`. Compare candidate rankings and note that a dense score alone does not prove answer quality. Replace example only with approved non-sensitive dataset and evaluate.
