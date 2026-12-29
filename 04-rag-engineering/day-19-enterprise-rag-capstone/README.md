# Module 04 — Day 19: Advanced RAG System Design and Enterprise Capstone

GenAI and Agentic AI Architect Mastery | 19/20 days prepared | 180 minutes.

Build a tenant-aware, evidence-grounded Maven remediation knowledge assistant, then defend its architecture as a Lead Engineer. All products and release values are fictional. The offline implementation uses BM25, feature-hash lexical vectors, reciprocal rank fusion, heuristic reranking, bounded query decomposition, structured facts, role/tenant filters and fail-closed abstention. It does NOT use real security feeds, learned embeddings, LLMs, ANN, production databases, real tools or cloud credentials. Metrics are local fixture results; perfect fixture performance does not prove production correctness or security.

## Run (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples.py
python -m unittest -v test_examples
jupyter notebook
```
Open the Day 19 notebook and run all cells. It embeds the implementation and tests, and is standalone. Read the architecture notes, mathematical intuition, enterprise case, ADRs, runbook, revision sheet and interview questions. Attempt the assessment before opening its answer key. Record your actual learning in daily-tracker.md.

## Deliverables
- 15 fictional documents, 20 authored evaluation cases (13 answerable and 7 abstention).
- 5 retrieval/decomposition configurations, source recall, exact task success, abstention and sample access-policy checks.
- 49 local unit tests; four notebook charts; capacity and cost modeling.
- 50 interview Q&As, 70 cheat-sheet rows, 15-question / 100-mark assessment.
- Proposed AWS mapping, no provisioned resources.

Next: Day 20 — Complete RAG revision and architect mock interviews.
