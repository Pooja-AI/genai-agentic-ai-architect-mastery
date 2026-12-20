# Day 12 — LLM Fine-Tuning, Transfer Learning & PEFT

**Module 03: Transformers & LLMs | 3 hours | GenAI & Agentic AI Architect Mastery**

Today we learn how to adapt a pretrained model without rebuilding the foundation from scratch. Learn SFT, full fine-tuning, LoRA, QLoRA, adapter deployment and enterprise evaluation. Compare each with RAG and tools.

## Learning order
1. Read learning-notes.md and mathematical-intuition.md.
2. Open day-12-fine-tuning-peft.ipynb and run the NumPy labs.
3. Optionally run the PyTorch and Hugging Face demos.
4. Review enterprise architecture, cheat sheet, 50 interview Q&A and assessment.
5. Record actual results in daily-tracker.md. No completion is assumed.

## Setup (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install numpy jupyter ipykernel matplotlib
python examples.py
jupyter notebook
# Optional PyTorch / HF demos:
python -m pip install torch transformers peft accelerate
python pytorch-lora.py
python hf-peft-lora.py
# Optional QLoRA setup: supported accelerator and compatible bitsandbytes build required.
python -m pip install bitsandbytes
```
Core labs are offline and CPU-based. The toy PyTorch / HF scripts require optional dependencies, not model downloads. The QLoRA setup script downloads the specified base model if run; it is configuration only, not a complete SFT job. Confirm hardware compatibility, model license and package versions first. NumPy labs were executed; optional PyTorch/HF demonstrations were syntax-checked only.

## Key sources
- LoRA (Hu et al.): https://arxiv.org/abs/2106.09685
- QLoRA (Dettmers et al.): https://arxiv.org/abs/2305.14314
- PEFT concepts: https://huggingface.co/docs/peft/main/conceptual_guides/lora
- QLoRA configuration: https://huggingface.co/docs/peft/developer_guides/quantization
- SFT masking: https://huggingface.co/docs/trl/main/sft_trainer
