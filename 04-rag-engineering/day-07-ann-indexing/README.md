# Module 04 — Day 07: HNSW, IVF and ANN Algorithms
**GenAI & Agentic AI Architect Mastery | 7/20 days prepared | 3 hours**

Study learning-notes.md and mathematical-intuition.md. Execute notebook or examples.py, run tests, inspect benchmark-results.json, review enterprise case and assessment.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples.py
python -m unittest -v test_examples
jupyter notebook
```

Actual offline lab: exact squared L2, k-means IVF-flat, incremental simplified HNSW-style graph, subspace PQ with lookup-table distance and optional exact reranking. Benchmark 1,200 clustered synthetic vectors (32d), independent 32 queries, k=10. Results and timing are illustrative, workload/machine dependent; no production SLA. Graph uses nearest-only link pruning (no original diversity heuristic), can have directed edges, and does not implement production HNSW deletion/persistence/concurrency. PQ scans global codes; not residual IVF-PQ. Actual NumPy uint8 codes vs ideal packed 4-bit estimates distinguished. Work counters have different units and are not equivalent latency. No production authorization or pretrained model. IVF eligibility mask models filtering; real integrated ANN filtering needs validation. Optional Faiss implementation script (not executed here, package not installed): install faiss-cpu separately and run optional_faiss.py. Review official docs, test production index and version. Day 08: BM25 and sparse retrieval.
