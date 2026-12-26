# Day 18 — LLM Serving and Inference Architecture
**Module 03 | 3 hours | day 18 of 20 (90% of module learning materials prepared)**

## Study sequence
1. Read learning-notes.md and mathematical-intuition.md.
2. Run day-18-llm-serving.ipynb or python examples.py; then python -m unittest -v test_examples.
3. Review enterprise-serving-architecture.md and optional-vllm-lab.md.
4. Follow O'Reilly reading guide, revision cheatsheet, 50 interview Q&A and mock assessment.
5. Record actual work in daily-tracker.md; do not mark complete before study.

Windows PowerShell (CPU labs):
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples.py
python -m unittest -v test_examples
jupyter notebook
```
Core exercises are offline deterministic teaching simulations and sizing calculations, not live model benchmarks. Optional vLLM lab runs on a compatible Linux GPU environment/WSL2 and requires model download. Follow installed-version documentation; the live serving lab has not been exercised here.

Next: Day 19 — Production LLM architecture and scalability; Day 20 — Module review and architect assessment.
