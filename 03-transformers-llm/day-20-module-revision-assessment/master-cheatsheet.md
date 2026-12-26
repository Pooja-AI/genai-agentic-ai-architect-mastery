# Module 03 master cheat sheet — 100 concepts
| # | Term | Interview-ready definition |
|---:|---|---|
| 1 | AI | Broad field of systems performing tasks that require intelligence. |
| 2 | ML | Learn patterns/parameters from data rather than explicit task rules alone. |
| 3 | Deep learning | Multi-layer neural representation learning. |
| 4 | Generative AI | Models generate new samples from learned distributions. |
| 5 | LLM | Large neural language model, often transformer-based. |
| 6 | Parameter | Learned scalar in weight matrices, embeddings, norms etc. |
| 7 | Hyperparameter | Config choice such as learning rate or head count, not learned by normal gradient step. |
| 8 | Vocabulary | Token-to-ID inventory, not model parameter count. |
| 9 | Token | Model-specific subword, byte or other unit, not necessarily word. |
| 10 | BPE | Iteratively merges frequent symbol pairs to build subwords. |
| 11 | Special tokens | Model-defined BOS/EOS/padding/control markers. |
| 12 | Chat template | Formats role messages into input tokens compatible with model. |
| 13 | Token embedding | Initial learned vector looked up by token ID. |
| 14 | Embedding dimension | Vector width, e.g., 4096 coordinates. |
| 15 | Contextual embedding | Hidden representation after context-aware layers. |
| 16 | Cosine similarity | Normalized dot product; scale-invariant for positive scale. |
| 17 | Retrieval embedding | Query/chunk representation for similarity, distinct from raw token table. |
| 18 | Context window | Maximum supported sequence length including output budget. |
| 19 | Position encoding | Supplies order/position information to attention network. |
| 20 | Sinusoidal encoding | Fixed sine/cosine absolute position features. |
| 21 | Learned positions | Trainable absolute position vectors. |
| 22 | RoPE | Position-dependent rotation of Q/K with relative dot-product structure. |
| 23 | Query | Projected request-specific vector describing what attends. |
| 24 | Key | Projected vector compared against query. |
| 25 | Value | Projected content combined via attention coefficients. |
| 26 | Scaled dot product | QKᵀ/sqrt(Dh), mask and softmax then multiply V. |
| 27 | Attention softmax | Normalizes scores across allowed keys per query. |
| 28 | Causal mask | Prevents access to future positions. |
| 29 | Padding mask | Excludes artificial padding keys/loss positions as appropriate. |
| 30 | Self-attention | Q/K/V from same sequence. |
| 31 | Cross-attention | Q from target, K/V from another sequence such as encoder output. |
| 32 | MHA | Multiple query heads with corresponding separate key/value heads. |
| 33 | Head dimension | Usually d_model/Hq. |
| 34 | Output projection | Mix concatenated attended heads into hidden width. |
| 35 | Residual connection | Add sublayer result back to input stream. |
| 36 | LayerNorm | Center/scale features per position, then learned affine as configured. |
| 37 | RMSNorm | Scale by root mean square without centering. |
| 38 | FFN | Position-wise nonlinear transform, often expanded hidden width. |
| 39 | Gated FFN | Uses multiplicative gate and usually three learned projections. |
| 40 | LM head | Projects hidden vectors to vocabulary logits, may tie embeddings. |
| 41 | Encoder | Typically bidirectional source representation. |
| 42 | Decoder | Typically autoregressive masked generation. |
| 43 | BERT | Encoder model pretrained with masked language modeling among objectives. |
| 44 | GPT | Decoder-only autoregressive model family. |
| 45 | T5 | Encoder-decoder text-to-text model with span corruption pretraining. |
| 46 | Pretraining | Learn general parameters from large objective-driven data. |
| 47 | Next-token objective | Predict shifted target token conditional on preceding context. |
| 48 | Cross-entropy | Negative log probability of correct target, averaged over valid tokens. |
| 49 | Perplexity | exp(mean NLL); compare same tokens/data. |
| 50 | Backpropagation | Chain rule gradients through neural computation. |
| 51 | AdamW | Adaptive optimizer with decoupled weight decay. |
| 52 | Learning rate | Step-size control in optimization. |
| 53 | Data contamination | Evaluation samples or close equivalents leak into training. |
| 54 | SFT | Supervised adaptation using examples of desired responses. |
| 55 | Full fine-tuning | Update all or most pretrained weights as configured. |
| 56 | PEFT | Parameter-efficient adaptation with limited trainable weights. |
| 57 | LoRA | Frozen base plus learned low-rank weight update. |
| 58 | QLoRA | Frozen quantized base, gradients update low-rank adapters. |
| 59 | RAG | Retrieve authorized context at inference; no parameter update required. |
| 60 | Preference pair | Chosen and rejected responses under same prompt. |
| 61 | Reward model | Learned score for preference, quality or task outcome. |
| 62 | RLHF | Human preferences/rewards guide policy post-training. |
| 63 | PPO | Policy optimization with clipped ratio objective, often KL controls in RLHF. |
| 64 | DPO | Direct logistic preference objective relative to reference policy. |
| 65 | GRPO | Group-relative reward/advantage policy optimization, often no learned critic. |
| 66 | Logits | Unnormalized output scores, not probabilities. |
| 67 | Temperature | Divide logits by positive T before sampling. |
| 68 | Greedy | Choose highest-scored token each step. |
| 69 | Beam search | Maintain high-scoring sequence hypotheses, not globally exhaustive. |
| 70 | Top-k | Restrict sampling to k highest-ranked tokens. |
| 71 | Top-p | Smallest descending candidate set reaching cumulative mass p. |
| 72 | EOS | End-of-sequence token; other stop rules may apply. |
| 73 | Prefill | Process input positions, create cache, produce first-output logits. |
| 74 | Decode | Step on new token using prior cache to predict subsequent token. |
| 75 | KV cache | Layer-level K/V states of processed sequence positions. |
| 76 | KV memory | 2*L*cached positions*Hkv*Dh*bytes before sharing/block overhead. |
| 77 | BF16 | 16-bit float with 8 exponent and 7 fraction bits. |
| 78 | FP16 | 16-bit float with 5 exponent and 10 fraction bits. |
| 79 | Quantization | Approximate numeric values with lower precision representation. |
| 80 | PTQ | Quantize after training, often using calibration. |
| 81 | QAT | Expose training to quantization effects. |
| 82 | GPTQ/AWQ | Weight quantization methods with different approaches. |
| 83 | GGUF | Model serialization format; can hold diverse tensor types. |
| 84 | MQA | Multiple Q heads share a single KV head. |
| 85 | GQA | Groups of Q heads share KV heads. |
| 86 | FlashAttention | Tiled exact dense attention avoiding full score materialization. |
| 87 | MoE | Sparsely activate selected expert networks per token/layer. |
| 88 | Expert routing | Learned expert selection; not agent orchestration. |
| 89 | Active vs total params | Used per token vs all model weights requiring provisioning. |
| 90 | PagedAttention | Logical-to-physical KV block layout. |
| 91 | Continuous batching | Replace/adjust active sequences at scheduling iterations. |
| 92 | Prefix cache | Reuse resident compatible full prefix blocks subject to policy. |
| 93 | Chunked prefill | Schedule prompt chunks alongside decode requests. |
| 94 | Speculative decode | Draft proposals plus target verification/correction. |
| 95 | vLLM | Inference engine/runtime with scheduling and KV management. |
| 96 | TTFT / TPOT | First output delay / mean subsequent per-token time. |
| 97 | Goodput | Successful requests satisfying stated objectives per interval. |
| 98 | Replica vs sharding | Independent serving copy vs split computation across GPUs. |
| 99 | SLO/error budget | Target service indicator and allowable bad fraction. |
| 100 | Production agent boundary | Model proposes; validated external policy authorizes tools, with audit/idempotency. |
