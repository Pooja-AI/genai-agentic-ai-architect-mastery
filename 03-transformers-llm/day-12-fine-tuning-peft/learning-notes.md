# 1. Fine-tuning from absolute fundamentals

Day 11 started with random weights and taught the model next-token prediction on a diverse corpus. Day 12 starts with previously learned weights. Transfer learning is the general idea of reusing knowledge learned in one task or distribution for a related task. Fine-tuning adapts a pretrained model using task/domain examples.

Think of a general software engineer learning your company's code review conventions. They do not relearn programming from scratch. They practice examples of how your team responds, reviews, and formats work. Similarly, the base model already has language capabilities. Fine-tuning modifies its behavior by optimizing an objective on selected examples.

| Method | Starting point | Data | Updated values | Typical use |
|---|---|---|---|---|
| Pretraining | Random weights | Broad text/code | Most/all weights | General foundation |
| Continued pretraining (DAPT) | Existing weights | Domain text | Usually all or selected weights | Domain patterns and language |
| Supervised fine-tuning (SFT) | Pretrained or instruction model | Instruction/response examples | All or subset/adapters | Behavior, format, task competence |
| Preference tuning | Usually SFT checkpoint | Preferred vs rejected responses or reward signal | All or adapters | Behavior preferences |
| RAG | Existing model | Retrieved evidence at inference | None | Fresh/citable knowledge |
| Prompt engineering | Existing model | Prompt, few-shot examples | None | Quick behavior adaptation |

SFT describes the **training objective/data**, not the number of trainable weights. A full-model SFT run, LoRA SFT and QLoRA SFT are all possible. PEFT (parameter-efficient fine-tuning) is the family of methods that update a small subset or add small trainable modules.
 
# 2. Anatomy of SFT

Example for a vulnerability remediation assistant:

```json
{"messages": [{"role": "system", "content": "Return a validated remediation plan, not an automatic deployment."}, {"role": "user", "content": "A Java dependency is flagged as vulnerable. Plan the fix."}, {"role": "assistant", "content": "{\"action\":\"inspect_dependency_tree\",\"requires_approval\":true,\"validation\":[\"compile\",\"test\"]}"}]}
```

Production datasets need many varied expert-reviewed cases, not one memorized example. Use official advisories and live tools for current versions; examples should teach behavior, never invent version claims. Include refusal/clarification, tool failure, ambiguous input, malformed output recovery, negative examples appropriate to the objective, and normal outcomes.

Data pipeline: define acceptance metrics → baseline evaluation → collect approved examples → de-identify, deduplicate, validate schema → split by related source/repository/task group → apply model's actual chat template → tokenize/truncate/pack carefully → construct labels → train → evaluate independent holdout. For chat SFT, you may compute loss only on assistant tokens. Prompt remains in input, visible via causal attention, but masked labels do not contribute directly to loss. Mask pad positions and preserve desired end-of-turn tokens.

Toy input IDs [11,12,13,21,22,99] (three prompt IDs, two assistant IDs, EOS) with labels [-100,-100,-100,21,22,99]. The next-token logits at position 2 predict label 21 at position 3; position 3 predicts 22; position 4 predicts EOS 99. Many HF causal models shift internally; do not double-shift labels. -100 is a common PyTorch ignore index, not a token ID. The precise template, tokenizer and trainer configuration determine the boundaries. Inspect actual token masks rather than counting words. See https://huggingface.co/docs/trl/main/sft_trainer for assistant-only loss requirements.

# 3. Full fine-tuning vs PEFT
Full fine-tuning sets the entire model trainable, computes gradients for all parameters and updates them. It can be justified for large task/distribution changes with abundant data/compute, but is expensive and can degrade existing skills.

PEFT freezes most base weights and updates selected parameters. Methods:
- LoRA: low-rank additive updates to selected linear layers.
- QLoRA: frozen 4-bit quantized base plus trainable LoRA updates.
- Adapters: inserted small trainable modules, often bottlenecks.
- Prompt tuning: learn continuous input prompt embeddings.
- Prefix tuning: learn per-layer attention prefixes (implementation-specific).
- Selective freezing / BitFit: update selected layers or biases.

PEFT does not eliminate the need for forward/backward activations or base-model storage. It reduces trainable state and adapter size.

# 4. LoRA intuition

For one linear projection y=W0x, freeze W0 and express the trainable update as ΔW = (α/r)BA, where A∈R^(r×d_in), B∈R^(d_out×r). Then y=W0x+(α/r)B(Ax). Rank r limits the rank of the update (≤r); it is not the number of attention heads. The base can remain full rank.

A is commonly initialized randomly and B to zero so the initial adapter update is zero. During training, gradients flow through the frozen network to the adapters. A and B learn from task loss; W0 does not change. AdamW may optimize the adapter weights only. Common targets include q_proj, v_proj; adapting all attention/MLP linear layers can increase capacity. Actual names and shapes vary by model. Some fused projections and grouped-query attention have different dimensions.

Hyperparameters: rank r controls update capacity; alpha scales the update (standard LoRA uses alpha/r); dropout regularizes the adapter path during training; learning rate, batch size, step count, max length and seed need validation. A higher rank is not automatically better. Inspect trainable parameters and use a rank/target sweep with held-out task metrics.

# 5. QLoRA

QLoRA freezes a quantized base model, stores many linear weights using 4-bit codes, reconstructs values for computation (often BF16/FP16 where supported), and backpropagates to trainable LoRA matrices. The original paper introduced NF4 (a codebook designed for normally distributed weights), double quantization of quantization metadata, and paged optimizers to mitigate memory spikes. The adapter is typically trained in a higher precision; it is not a 4-bit update of all base weights.

Quantization storage ≠ compute precision. Approximations can change output quality; validate the actual quantized + adapter combination. A 4-bit estimate is raw packed weight storage only; scale metadata, non-quantized modules, adapters, activations, temporary buffers, optimizer state and hardware-specific overhead all matter. Hardware/software support varies.

# 6. Train, validate and deploy
1. Establish base model with strong prompt/RAG baseline. Collect failure categories.
2. Choose adaptation method based on behavior gap and evidence.
3. Use approved versioned dataset and tokenizer/chat template; train only expected parameters.
4. Log loss, task success, schema adherence, tool-call accuracy, safety, latency and memory. Track validation loss, not only training loss.
5. Compare base vs adapted on same untouched examples, general capability regression, refusal/robustness, privacy/memorization, relevant language and domain slices.
6. Save adapter with exact base revision/config, tokenizer/template, training manifest and metrics. Keep rollback artifact.
7. Deploy base plus adapter (swappable per domain) or merge into compatible dense weights. Standard merge is W'=W0+(α/r)BA; exact algebra in full precision, rounding may differ. Quantized merge/requantization is not necessarily lossless. Validate outputs.
8. Canary and monitor. Reject release if metric gains do not outweigh quality, security or cost regressions.

# 7. What fine-tuning cannot guarantee
It is not a reliable knowledge database, live tool integration, access control, or proof of correctness. It can memorize, hallucinate, learn unsafe shortcuts or forget capabilities. A fine-tuned agent still needs deterministic tool schemas, least-privilege execution, observation, validation and human approval where side effects matter.
