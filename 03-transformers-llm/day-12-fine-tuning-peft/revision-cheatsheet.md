# Day 12 — Revision cheat sheet

| Concept | Meaning / formula | Key interview distinction |
|---|---|---|
| Transfer learning | Reuse learned representations | Not limited to LLMs |
| Pretraining | Train general model | Usually random start |
| Continued pretraining | Adapt with domain corpus | LM objective, not instruction pairs |
| SFT | Supervised response learning | Full or PEFT |
| Preference optimization | Learn preferences from comparisons/reward | Separate from SFT |
| Full fine-tuning | Update all model parameters | High training state |
| PEFT | Train small subset/additions | Base still stored |
| Frozen weights | Exclude from updates | Forward remains |
| Trainable state | Gradients/optimizer for updated weights | Count actual requires_grad |
| Instruction dataset | User/task + desired response | Quality and variety |
| Chat template | Serialize roles/tokens | Must match tokenizer |
| System prompt | Behavior context | Not necessarily loss target |
| Label masking | Ignore non-target positions | Not attention masking |
| Ignore index | Commonly -100 | Not vocab ID |
| Assistant-only loss | Supervise assistant tokens | Verify end-of-turn |
| Causal shift | Logit at prior position predicts next | Avoid double shift |
| Padding mask | Hide/ignore pad as appropriate | Distinguish attention/loss |
| EOS | End-of-sequence or turn | Teach desired stop |
| Data leakage | Holdout overlaps training | Group split first |
| Overfitting | Train gains not generalization | Holdout evaluation |
| Catastrophic forgetting | Prior capability regresses | General regression tests |
| LoRA | Low-rank additive update | Freeze W0 |
| Base W0 | d_out × d_in | Original rank can be high |
| A | r × d_in | Often random init |
| B | d_out × r | Often zero init |
| Rank r | Maximum rank of ΔW | Not number of heads |
| Alpha | Scale contribution | α/r standard |
| Delta W | (α/r)BA | Shape matches W0 |
| LoRA forward | W0x + (α/r)B(Ax) | No need materialize delta while training |
| A gradient | Scale Bᵀg xᵀ | Zero initially if B=0 |
| B gradient | Scale g(Ax)ᵀ | Can be nonzero initially |
| LoRA parameter count | r(din+dout) | Count each target |
| Target modules | Q,V or other linear layers | Check names/shapes |
| LoRA dropout | Regularize adapter path | Off during eval |
| Rank sweep | Compare capacities | More not always better |
| Weight merge | W0+scale BA | Numerical tolerance |
| Adapter artifact | Small learned matrices/config | Requires compatible base |
| Adapter hot swap | Select task adaptation | Auth and base pairing |
| QLoRA | 4-bit frozen base + LoRA | Not full int4 training |
| NF4 | Nonuniform 4-bit codebook | Not toy symmetric int4 |
| Double quantization | Compress scale metadata | Overhead still exists |
| Paged optimizer | Manage memory spikes | Implementation dependent |
| Compute precision | Often BF16/FP16 | Not storage precision |
| Quantization error | Approx reconstruction | Evaluate quality |
| 4-bit raw storage | N×.5 bytes | Metadata excluded |
| BF16 weights | N×2 bytes | Not total train memory |
| Optimizer state | Moment etc. tensors | Trainable parameters only for PEFT |
| Activation memory | Intermediate tensors | Still significant with PEFT |
| Checkpointing | Recompute intermediates | Memory vs compute |
| Adapter bottleneck | Small inserted modules | Different from LoRA |
| Prompt tuning | Train soft input embeddings | Not manual prompt design |
| Prefix tuning | Train attention prefixes | Not plain prompt text |
| BitFit | Update biases | Selective adaptation |
| RAG | Retrieve fresh context | No weight change |
| Tool calling | Live structured query/action | Validate permission/args |
| Schema adherence | Parse + schema validation | Not factual correctness |
| Tool success | Correct call and execution | Report separately |
| Base revision | Immutable checkpoint identity | Match adapter |
| Model registry | Versioned artifact and approvals | Include data/metrics |
| Canary | Limited rollout | Monitor regressions |
| Rollback | Restore verified model pair | Test ahead |
| Release gate | Task, safety, privacy, cost | Baseline comparison |
| SFT security | Behavior learned, not authorization | Independent policy |
| Prompt injection | Untrusted content can steer outputs | Guardrail plus tool policy |
| Task accuracy | Correct/total | Representative test |
| Validation loss | Held-out CE | Not sufficient alone |
| Dataset lineage | Provenance and license | Do not train secrets |
| Merged quantized adapter | Requantization may differ | Test exact deployment |
| Adapter routing | Choose task/tenant adaptation | Isolation and audit |
| Model selection | Prompt/RAG baseline first | Tune only proven gap |

## Worked formulas

| Formula | Result |
|---|---|
| Masked CE | -Σ m log p / Σ m; .8,.5,.25 → .767528 |
| LoRA forward | y=W0x+(α/r)B(Ax) |
| Trainable count | r(din+dout); 4096 square rank 8 = 65,536 |
| Relative count | 0.390625% per square projection |
| Q,V across 32 layers (square) | 4,194,304 added parameters |
| BF16 8B raw | 16 GB |
| 4-bit 8B raw | 4 GB + overhead |
| Full AdamW illustrative state | 16N bytes =128 GB for 8B |

