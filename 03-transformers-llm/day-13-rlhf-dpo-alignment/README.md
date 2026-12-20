# Day 13 — LLM Alignment, RLHF, PPO, DPO and GRPO

**Module 03: Transformers & LLMs | 3 hours | GenAI & Agentic AI Architect Mastery**

Day 11: pretraining. Day 12: SFT and PEFT. Day 13: post-training using preferences/rewards.

## Study order
1. Read learning-notes.md and mathematical-intuition.md.
2. Run the notebook or python examples.py. All core NumPy examples run offline, CPU only.
3. Inspect the optional Hugging Face DPO setup script (requires a compatible local model and packages).
4. Review architecture, interview questions, cheat sheet and assessment.
5. Update daily-tracker.md with actual results.

## Windows setup
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install numpy matplotlib jupyter ipykernel
python examples.py
jupyter notebook
# Optional only: pip install torch transformers datasets trl accelerate
```
The synthetic experiments teach objectives and gradients, NOT actual LLM alignment quality. No API key or external weights are required for the core labs. Optional integration is syntax-checked only; do not deploy the tiny illustrative preference dataset.

## Primary references
- InstructGPT: https://arxiv.org/abs/2203.02155
- PPO: https://arxiv.org/abs/1707.06347
- DPO: https://arxiv.org/abs/2305.18290
- GRPO (DeepSeekMath): https://arxiv.org/abs/2402.03300
- TRL DPO trainer: https://huggingface.co/docs/trl/dpo_trainer
