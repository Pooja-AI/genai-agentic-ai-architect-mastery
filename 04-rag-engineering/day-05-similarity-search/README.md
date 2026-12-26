# Module 04 — Day 05: Similarity Search Mathematics
**GenAI & Agentic AI Architect Mastery | 5/20 learning days prepared | 3 hours**

Learn cosine, dot, L2/squared L2, L1, normalization, exact top-k, filters, score direction, threshold calibration, memory and approximate-search ground truth.

## Windows PowerShell
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples.py
python -m unittest -v test_examples
jupyter notebook
```

Start learning-notes.md and mathematical-intuition.md; run the self-contained notebook with executed examples or examples.py; review scenario, interviews and cheat sheet; do the mock assessment and record actual progress.

Day 04 handoff: copied synthetic vectors/manifest/chunks and original tiny encoder code (day04_encoder.py). Rebuild the model deterministically, verify lineage and fingerprint, reuse saved vectors only when compatible; otherwise regenerate in memory from the same synthetic chunks. The example is not a pretrained model. The exact search uses NumPy block scoring with stable ties, pre-scoring ACL/revision filters and raw thresholds; it is not a production database/authorization service or ANN implementation. Calibration scores and labels are deliberately illustrative, not trained or measured enterprise confidence. No real data, remote APIs, or network calls.
Day 06: Vector databases.
