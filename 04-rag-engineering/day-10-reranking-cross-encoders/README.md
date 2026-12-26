# Module 04 — Day 10: Reranking and cross-encoders
GenAI & Agentic AI Architect Mastery | 10/20 days prepared | 180 minutes
Read notes and math, run examples and tests, study notebook and enterprise design, attempt mock before opening answer key. 
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples.py
python -m unittest -v test_examples
jupyter notebook
```
Offline: real BM25 + toy concept vectors + RRF reused from Day09; logistic pair-feature ranker (not pretrained Transformer); single hand-built attention head for intuition only. Shared synthetic corpus with distinct training/evaluation queries, no production benchmark. Optional real cross-encoder code and AWS/Cohere architecture are not executed. Next: Day 11 — query rewriting and expansion.
