# Module 04 — Day 06: Vector Databases
**GenAI & Agentic AI Architect Mastery | 6/20 days prepared | 3 hours**

Study learning-notes.md and mathematical-intuition.md. Execute the self-contained notebook or examples.py; run tests; review enterprise case, 50 Q&A, 70 cheat sheet, assessment, and tracker.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples.py
python -m unittest -v test_examples
jupyter notebook
```
Core lab: actual persistent SQLite database with vector BLOBs and NumPy exact cosine search. Demonstrates schema, transaction, atomic source snapshot replacement, monotonic event sequencing/tombstones, tenant/role/revision filtering, persistence, backup and Day 04 vector handoff. SQLite is not a dedicated vector database here; no ANN, distributed cluster, production authentication or cross-store atomicity. Scope assumed server-derived. Equal event sequence is ignored; in production validate immutable event identity/digest and alert conflicting payloads. Local backup restore is not permission to resurrect deleted evidence. Four zero vectors from tiny encoder excluded.

Optional examples, NOT executed in this environment: install qdrant-client and run optional_qdrant.py (local development mode, temporary directory); execute optional_pgvector.sql in a disposable PostgreSQL database with pgvector available. No vendor keys/remote calls required. For production use official deployment docs, secure credentials and tested versions. Day 07: HNSW, IVF and ANN.
