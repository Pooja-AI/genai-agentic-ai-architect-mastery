# Module 04 — Day 01: RAG Fundamentals and Architecture
**GenAI & Agentic AI Architect Mastery | 1/20 days prepared | 3 hours**

Start here after Module 03. Learn why retrieval grounds generation, how indexing differs from query-time serving, what a vector represents, when to choose RAG vs fine-tuning vs structured APIs/MCP, and how to evaluate and secure a minimal pipeline.

1. Study learning-notes.md and mathematical-intuition.md.
2. Run the self-contained notebook or examples.py, then unit tests.
3. Draw enterprise-architecture-case.md from memory.
4. Use revision-cheatsheet.md and interview-questions.md, attempt assessment.md without the separate key.
5. Record actual activities in daily-tracker.md. module04-roadmap.md preserves the 20-day plan.
6. Optional reading/extension: oreilly-reading-guide.md.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples.py
python -m unittest -v test_examples
jupyter notebook
```

**Scope:** fully offline, synthetic documents, exact sparse TF-IDF cosine search with tenant authorization filtering before retrieval, a transparent hand-designed dense-vector example, and deterministic evidence extraction in place of an LLM. This is intentionally not a real neural embedding benchmark, vector database, production authorization system, or LLM generation. Future days implement neural retrieval, indexing, reranking, real integrations, evaluated production design. The optional dense-model extension may download a checkpoint; not executed. No cloud account or API key needed.

Next: Day 02 — Document Ingestion and Parsing.
