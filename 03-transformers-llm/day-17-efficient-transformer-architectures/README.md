# Day 17 — MHA, MQA, GQA, FlashAttention & Mixture of Experts

**Module 03 | GenAI & Agentic AI Architect Mastery | 3 hours**

Understand three different efficiency levers: attention head sharing, memory-efficient exact attention computation, and sparsely activated feed-forward experts.

1. Read learning-notes.md and mathematical-intuition.md.
2. Run day-17-efficient-transformer-architectures.ipynb or python examples.py.
3. Verify head sharing shapes, KV/weight sizing, tiled online softmax and top-k routing.
4. Review enterprise architecture, 50 interview questions, 70-concept cheat sheet and assessment.
5. Record actual completion in daily-tracker.md.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install numpy matplotlib jupyter ipykernel
python examples.py
jupyter notebook
# Optional: python -m pip install torch
```
Core labs are CPU-only NumPy simulations on synthetic data, not trained LLMs, production FlashAttention GPU kernels, or benchmarks. Optional PyTorch SDPA example is syntax-checked only; it needs compatible packages/hardware for FlashAttention.

## Primary references
- MQA: https://arxiv.org/abs/1911.02150
- GQA: https://arxiv.org/abs/2305.13245
- FlashAttention: https://arxiv.org/abs/2205.14135
- Switch Transformer: https://arxiv.org/abs/2101.03961
- Mixtral: https://arxiv.org/abs/2401.04088
- PyTorch SDPA: https://docs.pytorch.org/docs/main/generated/torch.nn.functional.scaled_dot_product_attention.html
