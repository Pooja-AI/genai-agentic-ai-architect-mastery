# Module 04 — Day 13: Agentic RAG
GenAI and Agentic AI Architect Mastery | 13/20 lessons prepared | 180 minutes

## Goals
Move from a fixed RAG pipeline to a bounded, observable retrieval workflow.
Understand routing, decomposition, evidence evaluation, correction, abstention,
approval, durable state, cost/latency tradeoffs and enterprise authorization.

## Run locally (PowerShell)
Open this day folder after extracting the zip into the appropriate repository path.
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples.py
python -m unittest -v test_examples
jupyter notebook
```
Open `module04-day-13-agentic-rag.ipynb`. The notebook contains the entire fixture
and core code, so it also runs independently of the folder.

Optional: install `requirements-optional.txt` and run `python optional_langgraph.py`.
The optional graph was not executed in our offline lab. It demonstrates conditional
routing and a checkpointed interrupt with simulated approval and rejection.

## Files
- learning-notes.md, mathematical-intuition.md, enterprise-architecture-case.md
- examples.py, day12_hierarchy.py, test_examples.py, benchmark-results.json
- notebook, optional_langgraph.py, optional-framework-guide.md
- interview-questions.md (50), revision-cheatsheet.md (70)
- assessment.md, assessment-answer-key.md (100 points)
- daily-tracker.md, parallel-revision.md, oreilly-reading-guide.md

## Scope and limitations
The fixture is synthetic; the planner uses authored regex rules and the evidence
gate uses section metadata and qualifier links. BM25 is real lexical ranking,
but no LLM, external API, real execution, semantic entailment checker or cloud
deployment is used. The 12 cases are authored to exercise these policy types,
not independent or representative production data. Words approximate context
budget, not tokenizer tokens. The baseline is one scoped top-down search; both
use the same gate and budget. Approval is in-memory simulation only; no file
modification, code execution or pull request occurs.
Progress reflects prepared materials, not completed learning.
Next: Day 14 — Graph RAG.
