# Module 04 — Day 17: Production RAG Architecture and Security
GenAI and Agentic AI Architect Mastery | 17/20 lessons prepared | 180 minutes.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples.py
python -m unittest -v test_examples
jupyter notebook
```

Standalone notebook includes core code, charts and tests. Defensive lab uses
12 authored fictional documents, two tenant IDs, typed intent metadata, trusted
mock directory and manifest, exact source-span/claim checks and simulated
approval. No actual identity provider, cloud, vector DB, model, external API,
real secrets, prompt injection model tests or external tool writes. The fake
approval ledger is single-process, non-durable and not concurrent. Scope
counts compare unfiltered metadata candidates (not leaked responses) to
authorized filtered IDs. Corpus and scenarios are handcrafted; passing tests
does not certify production security. Optional AWS architecture is conceptual.
Study documentation, mathematics, 50 questions, 70-point revision sheet,
assessment and tracker. Progress indicates prepared materials.

Next Day 18 — RAG observability, monitoring and LLMOps.
