# Day 14 — LLM Inference, Text Generation and Decoding Strategies
**Module 03: Transformers & LLMs | 3 hours | GenAI & Agentic AI Architect Mastery**

Learn how a fixed-weight causal LLM generates tokens, how decoding changes output, and how to select a generation policy for enterprise workloads.

## Study order
1. Read learning-notes.md and mathematical-intuition.md.
2. Open day-14-llm-inference-decoding.ipynb. Run the offline NumPy labs.
3. Run individual scripts or python examples.py; compare deterministic and stochastic outputs.
4. Review enterprise-inference-architecture.md, revision cheat sheet and 50 questions.
5. Complete assessment and daily-tracker.md.

## Setup (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install numpy matplotlib jupyter ipykernel
python examples.py
jupyter notebook
# optional: python -m pip install torch transformers
```
The core examples use synthetic logits and a toy finite language model, not real LLM weights. No network, GPU or API key required. The optional script hf-generation.py requires a compatible local causal model, tokenizer and packages; no model download by default. Syntax-checked only in preparation environment. The number of beams, candidates, sampling settings and output limits are workload-specific; evaluate rather than treating examples as production defaults.

## Reading references
- Holtzman et al., The Curious Case of Neural Text Degeneration: https://arxiv.org/abs/1904.09751
- HF generation controls: https://huggingface.co/docs/transformers/main_classes/text_generation
- HF generation strategies: https://huggingface.co/docs/transformers/main/en/generation_strategies
