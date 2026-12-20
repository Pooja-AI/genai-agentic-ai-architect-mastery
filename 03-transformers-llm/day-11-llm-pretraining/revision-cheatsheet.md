# Day 11 — revision cheat sheet

| Concept | Meaning / formula | Interview trap or key distinction |
|---|---|---|
| Pretraining | Broad foundation learning | Usually causal LM loss |
| Self-supervised | Text supplies label | No separate human label |
| Parameter | Learnable model weight | Not a vocabulary token |
| Activation | Per-input intermediate | Saved/recomputed for backward |
| Vocabulary | Set of token IDs | V controls output dimension |
| Tokenizer | Text → IDs | Version with model |
| Character tokenizer | One char per ID | Toy, unknown chars error |
| Subword tokenizer | Text split into pieces | More practical for LLMs |
| Embedding | ID → d-dimensional vector | Learned during training |
| Position embedding | Position signal | Needed because attention alone lacks order |
| Causal mask | Blocks future tokens | GPT next-token objective |
| Shifted label | Target at t is token t+1 | Not same position ID |
| Teacher forcing | Ground-truth prefix | Parallel training positions |
| Corpus | Approved training documents | Rights and provenance |
| Data filtering | Remove low quality / unsafe / unwanted content | Audit distributions |
| PII handling | Identify/redact/exclude sensitive data | Policy and review |
| Exact dedup | Normalized hash | Does not catch paraphrase |
| Near dedup | Shingles + MinHash/LSH | Verify matches |
| Contamination | Training/eval overlap | Benchmark integrity |
| Group splitting | Keep related docs in one split | Before repeating/windowing |
| Mixture | Sampling proportions | Tune by eval |
| Sequence packing | Concatenate examples into blocks | Manage EOS and masks |
| Stride | Window start advance | Overlap affects sampling |
| Context length | Maximum positions | Not hidden dimension |
| Batch | Sequences per microstep | B×T tokens before masks |
| Logits | Unnormalized vocabulary scores | Shape B×T×V |
| Softmax | Probability normalization | Subtract max for stability |
| Cross entropy | Negative log target probability | Lower is better |
| Masked mean CE | Sum valid losses / valid count | Ignore pad |
| CE gradient | p-y for one token | Average over valid tokens |
| Forward pass | Inputs → logits → loss | Activations computed |
| Backward pass | Loss → gradients | Chain rule |
| Gradient descent | w←w-ηg | Direction opposite gradient |
| Learning rate | Step-size multiplier | Too high may diverge |
| Epoch | Nominal pass through data | Token budget often used |
| Optimizer step | One parameter update | Not necessarily one microbatch |
| SGD | Scaled gradient update | Optional momentum |
| Adam | Adaptive moment estimates | Bias correct |
| AdamW | Adam + decoupled decay | Not L2 inside adaptive gradient |
| Warmup | Increase initial LR | Early stability |
| Cosine decay | Smooth later LR decrease | Floor configurable |
| Gradient clipping | Cap gradient norm | Scale globally |
| Accumulation | Collect microbatch grads | Normalize by valid tokens |
| Effective batch | Micro × accumulation × DP | 256 in example |
| Perplexity | exp(mean NLL) | Like-for-like only |
| Overfitting | Train improves, holdout worsens | Check leakage/representativeness |
| Validation | Independent non-training data | Do not train on test |
| Scaling law | Fit loss vs N,D | Not universal |
| Chinchilla ratio | Historical ~20 tokens/param | Depends on objectives |
| FLOPs approximation | 6ND dense transformer | Approx, not exact |
| Compute utilization | Achieved / assumed peak | Measure on real workload |
| Training cost | GPU-hours × rate + overhead | Hypothetical estimates |
| State memory | Weights + grads + optimizer etc. | 16 B/param illustrative |
| DDP | Replicas + gradient sync | Model state replicated |
| Tensor parallel | Split operations | Collectives |
| Pipeline parallel | Split layers | Pipeline bubbles |
| ZeRO-1 | Shard optimizer | Reduce replication |
| ZeRO-2 | Also shard grads | Reduce replication |
| ZeRO-3 | Also shard weights | Gather overhead |
| FSDP | Fully shard state | Communication trade-off |
| Expert parallel | Shard MoE experts | Routing imbalance |
| Context parallel | Split context axis | Attention communication |
| BF16 | Wider exponent range | Less mantissa than FP16 |
| FP16 | Half precision | Often loss scaling |
| FP8 | Lower precision formats | Hardware/scaling checks |
| Activation checkpointing | Recompute intermediates | Memory vs compute |
| Weight tying | Share embedding/head weights | Reduce parameter count |
| Checkpoint | Save resumable state | Test recovery |
| KV cache | Store past key/value activations | Inference optimization |
| Continued pretraining | Domain LM training | Forgetting risk |
| SFT | Instruction/response adaptation | Behavior change |
| RAG | Ground on retrieved evidence | Fresh facts, no weight update |
| Agent tool | External live action or query | Authorization and validation |
| Release gate | Evidence-based model promotion | Metrics, privacy, safety, cost |

## Formula flash cards

| Formula | Worked answer |
|---|---|
| Softmax(z) | exp(z-max z) / Σ exp(z-max z) |
| CE | -ln(p_true); p=.1 → 2.302585 |
| CE gradient | p-y; divide by valid token count for mean |
| Chain rule | dL/dw=2(wx-y)x |
| SGD | 3-.1(-16)=4.6; new loss .64 |
| AdamW | (1-ηλ)w-η m_hat/(sqrt(v_hat)+ε) |
| Clip norm | [3,4] → [.6,.8] at max norm 1 |
| Global tokens | 2×8×16×4096=1,048,576 |
| Perplexity | exp(2)=7.389 |
| Dense FLOPs | 6×8e9×1e12=4.8e22 |
| Wall time | 4.8e22/(128×1e15×.4)=937,500 s |
| Rental example | 33,333 GPU-hours×$3=$100,000 |
| Model state | 8e9×16=128 GB, overhead excluded |

## 60-second answer

Pretraining starts with approved tokenized text and typically random model weights. A causal decoder predicts the next token at each position, masked to prevent future information. Cross entropy compares logits with shifted labels. Backpropagation computes gradients, AdamW updates weights, and data/model sharding makes large-scale training feasible. I would evaluate held-out loss, task capability, safety, privacy and cost, and use RAG or SFT instead of full training unless evidence justifies it.
