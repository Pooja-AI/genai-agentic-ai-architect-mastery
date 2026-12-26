# Module 04 — Day 03: Chunking Strategies
**GenAI & Agentic AI Architect Mastery | 3/20 learning days prepared | 3 hours**

Learn the bridge from Day 02 parsed records to Day 04 retrieval embeddings: fixed windows, sliding overlap, boundary-prioritized recursive splitting, semantic segmentation, structure-aware chunking, and hierarchical parent-child retrieval. Measure context quality instead of selecting arbitrary parameters.

## Study sequence
1. Read learning-notes.md and mathematical-intuition.md.
2. Run the self-contained notebook or examples.py; inspect sample-chunks.jsonl and the Day 02 synthetic handoff.
3. Work through enterprise-architecture-case.md, revision-cheatsheet.md and interview-questions.md.
4. Complete assessment.md without the key, then record your score and weak areas in daily-tracker.md.

## Run (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples.py
python -m unittest -v test_examples
jupyter notebook
```

No external model, credentials or vector database needed. Offline lab counts whitespace words, NOT LLM tokens; uses actual TF-IDF retrieval and a lexical similarity proxy for semantic segmentation. Sentence boundary recognition is simplified, not a production natural-language parser. The five-query synthetic experiment is illustrative, not a benchmark. Parent expansion uses a simplified role policy; production must enforce current ACLs in storage and service layers. Chunking one canonical Day 02 record at a time is deliberately conservative; group compatible sections under a reviewed policy for cross-record context. No real employer data.

Day 04: embedding models for RAG.
