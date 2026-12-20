# Revision cheat sheet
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
| WordPiece | BERT tokenizer |
| PAD | Padding token |
| UNK | Unknown token |
| MASK | Corruption token |
| Position embedding | Absolute position representation |
| Segment embedding | Sentence identity |
| Post-LayerNorm | Normalize after residual |
| Pre-LayerNorm | Normalize before sublayer |
| RoBERTa | Removes NSP, improves training |
| DistilBERT | Knowledge distillation |
| ALBERT | Factorization and sharing |
| DeBERTa | Disentangled attention |
| Sentence-BERT | Sentence similarity training |
| RoPE | Rotates Q and K |
| RMSNorm | Root mean square normalization |
| MQA | One shared KV head |
| KV cache | Stored K/V activations |
| SentencePiece | T5 tokenizer |
| T5 Small | 60,506,624 parameters |
| Raw weight memory | Parameters times bytes |
| Activation memory | Runtime intermediate tensors |
| Transfer learning | Adapt pretrained knowledge |
| Bi-encoder | Independent query and document encoding |
# Mathematical reference
| Concept | Formula |
|---|---|
| BERT input | E_token + E_position + E_segment |
| Head dimension | d/H |
| Embeddings | V*d |
| Absolute positions | Lmax*d |
| Segment embeddings | S*d |
| MHA weights | 4*d² |
| MHA with bias | 4*d²+4*d |
| FFN weights | 2*d*f |
| FFN with bias | 2*d*f+f+d |
| Two LayerNorms | 4*d |
| Two RMSNorms | 2*d |
| BERT block | 4*d²+2*d*f+f+9*d |
| MLM loss | -sum selected log P(original token given corrupted input) |
| BERT loss | MLM + NSP |
| CLM loss | -sum log P(x_t given x_<t) |
| Vocabulary logits | H @ W_LM |
| Tying | W_LM = E transpose |
| GQA weights | 2*d²+2*d*Hkv*dh |
| SwiGLU weights | 3*d*f |
| SwiGLU | (SiLU(XWg) * XWu) @ Wd |
| Conditional generation | product P(y_t given y_<t, X) |
| Cross attention | softmax(QK transpose / sqrt(dk)) V |
| Raw memory | parameters * bytes |
| KV cache | 2*B*N*L*Hkv*dh*bytes |

Assumptions: conventional projections for BERT/GPT2, bias-free modern example and original T5. See executable calculators for exact counts. T5 relative bias is added to scores; original T5 does not explicitly scale by sqrt(dk).

## Interview traps
BERT is not decoder-only; not every token is masked; selected tokens are not all replaced with MASK; NSP is not similarity; RoBERTa has no NSP; CLS is not automatically a retrieval embedding; GPT can understand preceding documents; training is parallel across known positions; GPT2 and Llama differ; GQA, RoPE and tying are not universal; FFNs often dominate parameters; T5 is encoder-decoder; T5 is not BERT MLM; BART and T5 targets differ; FLAN is not decoder-only; instruction tuning is not RLHF; random weights do not produce useful predictions; size is not quality; raw weights are not total GPU memory; not every task needs a generative LLM.
