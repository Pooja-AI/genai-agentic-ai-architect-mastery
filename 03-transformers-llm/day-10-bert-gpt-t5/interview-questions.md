# 50 interview prompts
| Concept / question | Answer |
|---|---|
| BERT | Bidirectional Encoder Representations from Transformers |
| Bidirectional attention | Access valid tokens on both sides |
| BERT embeddings | Token, position, segment |
| CLS | Designated sequence representation |
| SEP | Sequence boundary |
| MLM | Predict selected corrupted tokens |
| MLM selection | 15% of eligible tokens |
| 80/10/10 | Mask/random/unchanged selected tokens |
| NSP | Corpus-defined sentence pair classification |
| BERT Base layers | 12 |
| BERT Base width | 768 |
| BERT Base heads | 12 |
| BERT Base parameters | 109,482,240 backbone including pooler |
| NER | Contextual token representations |
| Raw BERT retrieval | Requires suitable pooling and training |
| GPT | Generative Pre-trained Transformer |
| CLM | Next-token prediction |
| Causal mask | Prevents future target leakage |
| LM head | Vocabulary logits |
| GPT2 Small | 124,439,808 parameters |
| Weight tying | Share input and output weights |
| Byte-level BPE | Flexible subword and byte coverage |
| GPT cross-attention | Not in standard decoder-only blocks |
| Document understanding | Output can attend preceding document |
| Llama differences | RoPE, RMSNorm, SwiGLU, sometimes GQA |
| GQA | Multiple query heads share KV heads |
| GQA cache | Fewer stored KV heads |
| SwiGLU | SiLU-gated FFN |
| Parameter distribution | FFN often dominates |
| Tool use | Requires suitable training and integration |
| T5 | Text-to-Text Transfer Transformer |
| T5 architecture | Encoder-decoder |
| Span corruption | Reconstruct missing spans |
| Sentinels | Identify missing spans |
| Cross-attention Q | Decoder states |
| Cross-attention K/V | Encoder states |
| T5 positions | Relative attention bias |
| BART | Denoising encoder-decoder |
| BART vs T5 | Full clean sequence versus missing spans |
| FLAN-T5 | Instruction-tuned T5 |
| Instruction tuning vs RLHF | Distinct methods |
| Text-to-text | Tasks expressed as text input/output |
| Intent classification | Task-trained encoder |
| Retrieval | Retrieval-trained embedding model |
| Reranking | Joint query-document scoring |
| Supervisor | Instruction-tuned generative LLM |
| Larger always better? | No, evaluate task quality |
| GPU sizing | Include runtime memory and concurrency |
| Model selection | Quality, latency, throughput, cost, security, license |
| Hybrid models | Optimize responsibilities independently |
