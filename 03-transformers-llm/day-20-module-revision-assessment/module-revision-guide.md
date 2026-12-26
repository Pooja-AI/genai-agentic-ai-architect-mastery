# Module 03 — from token to production
## Roadmap recap
| Day | Focus | Must explain |
|---:|---|---|
| 1 | LLM/transformer foundations | Parameters vs vocabulary, language modeling |
| 2 | Tokenization | BPE/subwords, IDs, special tokens, context |
| 3 | Embeddings | Lookup, dimensions, cosine, token vs sentence |
| 4 | Positional encoding | Sinusoidal positions, learned positions, RoPE |
| 5 | Attention | Q/K/V, scaled scores, softmax, weighted output |
| 6 | Self-attention | Causal/padding mask, contextualization |
| 7 | Multi-head attention | Split/project heads, concatenate, output projection |
| 8 | Transformer block | Attention, FFN, residuals, normalization |
| 9 | Encoder/decoder architectures | Bidirectional, causal, cross-attention |
| 10 | BERT, GPT, T5 | Objectives and application selection |
| 11 | Pretraining | Shifted labels, cross-entropy, optimizers, scaling |
| 12 | Fine-tuning, PEFT | SFT, LoRA, QLoRA, tradeoffs |
| 13 | Alignment | Preference pairs, reward models, RLHF/PPO, DPO, GRPO |
| 14 | Decoding | Greedy, beam, temperature, top-k, top-p, stops |
| 15 | Prefill/decode, KV | Token lifecycle, cache sizing, PagedAttention |
| 16 | Quantization | Precision, scales, PTQ/QAT, weight vs KV |
| 17 | Efficient architectures | MQA/GQA, FlashAttention, MoE |
| 18 | Serving | vLLM, batching, prefix cache, TTFT/TPOT/goodput |
| 19 | Production | Capacity, scaling, reliability, security, cost |
| 20 | Synthesis | Whiteboard, integrated decoder, final assessment |

## 1. Language modeling, tokens and embedding
LLM learns parameters during training; inference does not update them. A vocabulary maps known tokens to integer IDs; BPE commonly merges frequent symbol pairs, not necessarily words; tokenizer and chat template are model-specific. A prompt becomes token IDs, then embedding lookup E[token_id], shape [B,T,d]. With V=32,000 and d=4096, the input table has 131,072,000 learned scalar parameters. Vocabulary size is not parameter count. A token embedding is a fixed initial learned vector for that ID; contextual hidden representations change with neighboring tokens across layers. Retrieval embeddings usually represent chunks/queries and are trained for similarity, not equivalent to internal token embeddings. Cosine similarity is dot divided by norms, undefined for zero vectors.
Position matters: attention alone without position signal is permutation equivariant under suitable masks. Absolute sinusoidal/learned vectors are added to embedding stream; RoPE rotates Q/K in coordinate pairs at each position so dot products depend on relative rotation. RoPE is not simply vector addition. Position schemes and training context constrain practical long-context behavior; no guaranteed extrapolation.

## 2. Attention and block mechanics
For Hq heads, head dimension Dh=d/Hq (typical geometry), project Q, K and V with learned matrices. With batch B=1,T=4,d=4096,Hq=32,Hkv=8,Dh=128: Q [1,32,4,128], K/V [1,8,4,128], each group of four Q heads maps to one KV head. Score per head [Tq,Tk], divide dot product by sqrt(Dh) to stabilize variance assuming independent unit-variance components. Apply causal mask to future keys (logit -inf), padding mask if appropriate, then softmax along key axis. Multiply weights by values, concatenate heads, output projection. Softmax weights sum to one per query; not probabilities of next tokens, not proof of explanation.
MHA uses distinct KV heads per Q head, MQA one shared KV head, GQA groups. Decoder self-attention causally attends to history. Encoder self-attention commonly accesses all unmasked source positions. Cross-attention uses target queries and encoder K/V. Causal mask enforces training-time no-future-token leakage.
Block: pre-norm variant x=x+Attention(Norm(x)); then x=x+FFN(Norm(x)). Original transformer uses post-norm; architectures vary. LayerNorm centers and normalizes; RMSNorm scales by RMS without centering. FFN expands hidden size and applies nonlinear transformation independently per token position (while attention mixes positions). Gated FFN often 3 weight matrices. Residual paths help gradient flow; output projection to vocabulary produces logits (LM head may tie token embeddings). Attention does not search the entire parameter set like a database: dense operations use learned weights; sparse MoE activates selected expert weights.

## 3. Architecture and model choice
| Family | Mask / objective | Best-fit examples |
|---|---|---|
| Encoder-only (BERT) | Bidirectional; masked-token training | Classification, tagging, embedding/reranking if fine-tuned appropriately |
| Decoder-only (GPT-like) | Causal next-token prediction | Open-ended generation and tool calls |
| Encoder-decoder (T5) | Source encoder and autoregressive decoder cross-attention | Text-to-text, translation, summarization |
Objective alone does not guarantee suitability; evaluate checkpoint. Training processes many shifted labels in parallel with masks, but generation sequentially depends on previous sampled outputs. Vocabulary logits are generated via LM head; probabilities via softmax; temperature/sampling influence outputs without changing weights.

## 4. Training, adaptation and alignment
Pretraining is self-supervised: predict next tokens, loss -log p(target), average over valid targets. Shift inputs/labels, mask padding; training updates parameters with backprop and optimizer (AdamW decoupled weight decay). Check held-out data, contamination, data provenance, compute/memory scaling. Perplexity = exp(mean NLL); compare same tokenization/data, lower doesn't prove task correctness.
SFT trains on demonstrations/instruction-response data; often mask prompt tokens in loss depending on design. Full fine-tuning updates all parameters. LoRA keeps W frozen while learning low-rank delta BA (with alpha/r scaling); trainable parameters r(din+dout). QLoRA uses frozen low-bit base plus trainable adapters (e.g., NF4), not all-4-bit training; gradients flow through base operations to adapter. Evaluate adaptation against baseline and regressions. RAG retrieves authorized current evidence at inference; it does not update model parameters; fine-tuning changes behavior/knowledge tendencies but is not a reliable dynamic facts store. Often combine both.
Preference tuning: RLHF often collects chosen/rejected comparisons, learns reward model, optimizes policy with KL to reference using PPO or another method. DPO directly trains policy on pairs relative to fixed reference using a logistic preference objective. GRPO is a group-relative policy optimization family using sampled rewards and relative advantages, commonly without learned value critic (implementation details vary); rewards can be rule-based, model-based or mixed. Alignment is not a guarantee against errors or policy violations; validate independently.

## 5. Decoding and request lifecycle
Greedy argmax, beam search tracks top sequence hypotheses (length bias tradeoff), temperature divides logits (T>0; lower sharper), top-k keeps k high probabilities, top-p keeps smallest descending prefix reaching mass p and renormalizes. Generation stops on EOS, configured sequences, max tokens, cancellation. Sampling produces variability, not new factual knowledge or training. Use schema-constrained decoding when appropriate, but validate semantics and authorization outside LLM; temperature zero/greedy doesn't guarantee deterministic distributed floating point or factuality.
Prefill: tokenize + embed prompt, causal parallel forward over prompt, create layer K/V and last-position logits. First new token can be sampled directly. Decode: feed sampled token with prior cache and correct position, append its K/V, compute next logits. Attention still reads relevant past keys/values; cache avoids earlier K/V recomputation. Outputs stream as text chunks not always one token/event. Reaching max context requires accounting for prompt + generation; don't silently drop critical evidence. Cache is ephemeral state per runtime, not model weight or long-term agent memory.

## 6. Efficiency: solve the right problem
| Lever | Target | Does not guarantee |
|---|---|---|
| MQA/GQA | Smaller raw K/V, sharing K/V head projections | Same quality as original MHA checkpoint without adaptation |
| FlashAttention | Tiled IO-aware exact attention, avoids full attention score materialization | Linear dense attention arithmetic, universal speedup |
| PagedAttention | Block tables and on-demand KV memory allocation | Zero tail waste or weight compression |
| Quantization | Lower precision weights and/or KV and/or activation | 4x speed or equal quality, all tensors same dtype |
| MoE | Sparse per-token expert activation, expanded capacity | Small total weight storage, no routing cost |
| Continuous batching | Admit/finish sequences at iteration boundaries | Lower tail latency at every load |
| Chunked prefill | Mix prompt chunks and decode | Always lower TTFT |
| Prefix caching | Avoid redundant compatible prefix calculations | Semantic response caching or eliminate new suffix/decode |
| Speculative decoding | Propose multiple tokens and verify | Faster on every model/load |
Weights stored separately from cache. BF16 halves raw FP32 bytes, wider exponent than FP16. INT8/INT4 often scales/group metadata, dequant or fused kernels. PTQ calibrates/tranforms weights after training; QAT exposes training to quantization effects. GPTQ/AWQ are weight quantization methods; GGUF is file format, not precision. KV dtype independent. Dense attention prefill arithmetic ~T² per head; cached decode ~T per new token, excluding other layers. FlashAttention computes dense result with tiles/online softmax (floating point tolerances); GQA changes model geometry; PagedAttention organizes cache blocks. MoE router selects neural expert FFNs, not separate autonomous agents. Total params provision, active params per-token compute, load balance and cross-device dispatch matter.

## 7. Serving architecture and metrics
Runtime vLLM loads supported checkpoint, scheduler batches live sequences, handles cache blocks, kernels, sampler and streaming. It is neither an LLM nor agent framework. Tensor/PP/EP shard a replica; data-parallel independent replicas scale serving. Size weight+KV+workspace+graphs+metadata+margin. Block rounding and shared prefix refs affect cache occupancy. Schedule tokens and sequences; cap context/queued work, use admission, deadlines, fairness, abort and overload shedding. Distinct pool for interactive and long jobs. Prefix-cache trust boundaries and invalidation remain crucial.
TTFT=send to first streamed content; ITL=gaps between streamed outputs; TPOT=(last−first)/(N−1) for N>1 using consistent measurement; E2E includes queue, transport, generation/tail. Throughput = completed tokens or requests/time, goodput = successful on-SLO requests/time. Do not optimize raw throughput alone or sum p95 components. Stable Little's law L=λW is mean in-flight, not max. Benchmark workload, cache warm/cold, hardware, versions, arrival process and tails, errors and task eval.

## 8. Production architecture and interview structure
Clarify workload and traffic (tasks→calls→tokens), quality/latency/security and budget first. Choose model/runtime based on evidence. Gateway auth/quota -> orchestrator -> authorized retrieval -> model gateway/router -> private warm serving replicas by zone. Tool policy/approval separate, scoped credentials, validated output; durable workflow + idempotency ledger, no replay unsafe actions on timeout. Use readiness, HPA plus GPU node scaling, bounded queues, deadlines, telemetry, canary + rollback and fault tests. Define cost per verified successful task (not just tokens); SLI/SLO/error budget, RTO/RPO. Protect data and metrics endpoints, tenant cache isolation, no raw sensitive prompt logs, injection treat all external text untrusted. Do not infer model trust from instruction-following. Use shadow read-only or simulated tools.
Whiteboard: state assumptions -> size raw memory -> measured goodput and zone reserve -> design plane and failure isolation -> eval with workload and security -> cost/rollout tradeoffs -> answer followups.

## 9. References (primary and official)
- Transformers https://arxiv.org/abs/1706.03762
- RoPE https://arxiv.org/abs/2104.09864
- BERT https://arxiv.org/abs/1810.04805 ; GPT-3 https://arxiv.org/abs/2005.14165 ; T5 https://arxiv.org/abs/1910.10683
- LoRA https://arxiv.org/abs/2106.09685 ; QLoRA https://arxiv.org/abs/2305.14314
- InstructGPT https://arxiv.org/abs/2203.02155 ; DPO https://arxiv.org/abs/2305.18290 ; DeepSeekMath (GRPO) https://arxiv.org/abs/2402.03300
- GQA https://arxiv.org/abs/2305.13245 ; FlashAttention https://arxiv.org/abs/2205.14135
- Mixtral https://arxiv.org/abs/2401.04088 ; PagedAttention https://arxiv.org/abs/2309.06180
- vLLM docs https://docs.vllm.ai/
- AWS Generative AI Lens https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/generative-ai-lens.html
- OWASP GenAI https://genai.owasp.org/
