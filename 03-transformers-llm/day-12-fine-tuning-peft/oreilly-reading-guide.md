# O’Reilly reading — Day 12 (25 minutes)
Search your subscription by title. Availability and edition-specific section names are not verified.
| Priority | Book | Read/search for |
|---|---|---|
| Primary | Build a Large Language Model (From Scratch), Sebastian Raschka | Fine-tuning for instruction following; parameter-efficient fine-tuning / LoRA companion material |
| Secondary | Hands-On Large Language Models, Jay Alammar and Maarten Grootendorst | Fine-tuning generation models, instruction tuning and efficient adaptation |
| Architect | AI Engineering, Chip Huyen | Fine-tuning, data quality, adaptation decisions and evaluation |
| NLP | Natural Language Processing with Transformers, Lewis Tunstall et al. | Transfer learning, task fine-tuning and efficient deployment |
| Math | Deep Learning, Goodfellow, Bengio and Courville | Linear algebra, rank, optimization and regularization |

Read 15 minutes from primary; 5 on adaptation selection; 5 on matrix rank. Explain why a low-rank correction can be useful even when the base matrix is full rank.

Original papers and docs:
- Hu et al., LoRA: https://arxiv.org/abs/2106.09685
- Dettmers et al., QLoRA: https://arxiv.org/abs/2305.14314
- https://huggingface.co/docs/peft/main/conceptual_guides/lora
- https://huggingface.co/docs/peft/developer_guides/quantization
- https://huggingface.co/docs/trl/main/sft_trainer
