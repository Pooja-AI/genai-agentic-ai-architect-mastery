# Module 04 — Day 04: Embedding Models for RAG
**GenAI & Agentic AI Architect Mastery | 4/20 learning days prepared | 3 hours**

## Study sequence
1. Read learning-notes.md and mathematical-intuition.md.
2. Run the self-contained notebook or examples.py, then test_examples.py.
3. Inspect the Day 03 chunk handoff, sample-embeddings.npz and embedding-manifest.json.
4. Review enterprise-architecture-case.md, interview-questions.md and revision-cheatsheet.md.
5. Attempt assessment.md before the separate key; update daily-tracker.md.

## Run in Windows PowerShell
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples.py
python -m unittest -v test_examples
jupyter notebook
```
The offline lab trains an actual **tiny linear dual encoder** on synthetic pairs, with TF-IDF features, NumPy contrastive gradient descent, and normalized dot product retrieval. Compare actual sparse TF-IDF and trained SVD dense LSA. This is not a Transformer or pretrained semantic model. Held-out synthetic query wording/corpus text use overlapping vocabulary/topics; eight questions do not establish real model quality. The vector artifact is a demonstration, not a portable production embedding checkpoint; regenerate with the lab and verify signature. Policy checks use static role metadata, not a production auth service.

Optional pretrained Transformer example (separate, not executed here):
```powershell
python -m pip install -U sentence-transformers
python optional_sentence_transformer.py
```
This may download model weights; pin an approved revision and review model license/data handling or use local-only with an approved cached snapshot. No external calls or model downloads required for the core notebook.
Next Day 05: Similarity search mathematics.
