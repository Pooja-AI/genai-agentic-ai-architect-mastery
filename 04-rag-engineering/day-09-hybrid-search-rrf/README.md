# Module 04 — Day 09: hybrid search and reciprocal rank fusion
GenAI and Agentic AI Architect Mastery | 9/20 days prepared | 180 minutes

Read learning-notes.md and mathematical-intuition.md. Execute examples.py, check benchmark-results.json, run the tests, then open the standalone notebook. Read enterprise architecture, answer interview questions, attempt mock assessment without key and update tracker. 
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples.py
python -m unittest -v test_examples
jupyter notebook
```
No API keys or search service required. Lab uses real BM25 and normalized 12-dimensional hand-built semantic features, not pretrained embeddings. 15 synthetic eligible docs, 15 fixture queries; compare ranking methods, not real production quality. Optional OpenSearch integration is documented but not run. No actual tenant auth, distributed index, neural reranking, or deployment. Next: Day 10 — reranking and cross-encoders.
