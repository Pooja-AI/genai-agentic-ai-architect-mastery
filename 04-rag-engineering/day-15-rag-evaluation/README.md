# Module 04 — Day 15: RAG Evaluation
GenAI and Agentic AI Architect Mastery | 15/20 lessons prepared | 180 minutes

Run the lab in your Day 15 directory:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples.py
python -m unittest -v test_examples
jupyter notebook
```

Open the standalone notebook; all core code is embedded. Complete learning
notes, mathematics, enterprise scenario, 50 interview questions, 70-point
cheat sheet, 100-point assessment and daily tracker.

Actual offline TF-IDF, BM25, query expansion and reciprocal rank fusion (RRF);
13 synthetic documents (10 authorized by default), 14 authored questions
(10 answerable, 4 safety/ambiguity/stale/unknown); separate 9 authored response
traces. The retrieval benchmark compares top 3 for both systems. Atomic claim-ID
scoring is a deterministic ground-truth proxy, not live semantic entailment,
Ragas, dense embedding retrieval or LLM evaluation. No model calls, external
services, real CVEs or latency measurements. Aliases and fixture share a
domain; paired bootstrap describes these cases only. No production release
is authorized by the sample gate. Optional Ragas integration is not executed.
Progress means materials prepared, not study completed.

Next: Day 16 — RAG optimization, latency and cost.
