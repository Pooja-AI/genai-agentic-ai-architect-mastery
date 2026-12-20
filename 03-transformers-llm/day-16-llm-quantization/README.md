# Day 16 — LLM Quantization: FP32, FP16, BF16, INT8, INT4, GPTQ, AWQ, GGUF

**Module 03 | GenAI & Agentic AI Architect Mastery | 3 hours**

Learn how lower numerical precision changes weight, activation and KV-cache storage, how quantization works mathematically, and how to benchmark format/kernel choices.

## Study order
1. Read learning-notes.md and mathematical-intuition.md.
2. Run day-16-llm-quantization.ipynb or python examples.py.
3. Experiment with bit widths, outliers, integer accumulation, group sizes, nibble packing and calibration.
4. Review enterprise architecture, 50 interview questions, 70-concept cheat sheet and assessment.
5. Record actual progress in daily-tracker.md.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install numpy matplotlib jupyter ipykernel
python examples.py
jupyter notebook
# Optional local supported model loading:
python -m pip install torch transformers accelerate bitsandbytes
```
All core labs use NumPy on synthetic arrays. The GPTQ/AWQ-inspired examples teach objectives/scaling, not full implementations or performance claims. The optional local Hugging Face script was syntax-checked only, requires compatible hardware/packages and a local checkpoint. No downloads or API keys needed for core labs.

## References
- GPTQ: https://arxiv.org/abs/2210.17323
- AWQ: https://arxiv.org/abs/2306.00978
- LLM.int8(): https://arxiv.org/abs/2208.07339
- QLoRA: https://arxiv.org/abs/2305.14314
- HF quantization: https://huggingface.co/docs/transformers/main/quantization/overview
- GGUF specification: https://github.com/ggml-org/ggml/blob/master/docs/gguf.md
