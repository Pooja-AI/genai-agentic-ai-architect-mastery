# Day 15 — Prefill, Decode, KV Cache & PagedAttention

**Module 03 | GenAI & Agentic AI Architect Mastery | 3 hours**

Explore how causal inference speeds up repeated token generation, what the GPU stores, and how memory allocation determines serving concurrency.

1. Study learning-notes.md and mathematical-intuition.md.
2. Run day-15-prefill-decode-kv-cache.ipynb or python examples.py. No pretrained model, GPU, external API or downloads required.
3. Inspect the optional local Hugging Face example (requires installed packages and model).
4. Review enterprise architecture, 50 interview questions, cheat sheet and assessment; track actual learning.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install numpy matplotlib jupyter ipykernel
python examples.py
jupyter notebook
# Optional: python -m pip install torch transformers
```
Core labs use tiny synthetic weights, toy allocation and analytical—not measured GPU—memory/latency examples. Optional Hugging Face script syntax-checked only. Not production benchmarks.

## Primary references
- HF cache explanation: https://huggingface.co/docs/transformers/main/cache_explanation
- HF cache strategies: https://huggingface.co/docs/transformers/en/kv_cache
- Kwon et al., PagedAttention: https://arxiv.org/abs/2309.06180
- DistServe: https://arxiv.org/abs/2401.09670
- vLLM prefix caching/security: https://docs.vllm.ai/en/latest/usage/security/
