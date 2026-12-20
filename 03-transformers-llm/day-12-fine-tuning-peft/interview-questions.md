# Day 12 — 50 architect-level interview questions and answers
| # | Question | Interview-ready answer |
|---:|---|---|
| 1 | What is transfer learning? | Reuse capabilities learned during prior training to solve a related task; this avoids starting from random weights. |
| 2 | What is fine-tuning? | Adapt an existing model's weights or added parameters using a task/domain objective and selected data. |
| 3 | Pretraining vs fine-tuning? | Pretraining develops broad capabilities from large corpora; fine-tuning adapts an existing checkpoint. |
| 4 | What is continued pretraining? | Continue the LM objective on domain text, without requiring instruction pairs; monitor domain gains and forgetting. |
| 5 | What is SFT? | Supervised instruction/response adaptation, often next-token CE over desired response targets. |
| 6 | Is SFT the same as full fine-tuning? | No. SFT specifies objective/data; full fine-tuning specifies what parameters update. |
| 7 | SFT vs preference optimization? | SFT imitates desired responses; preference optimization uses comparisons or reward signals to favor desired behavior. |
| 8 | What is PEFT? | A family of efficient adaptations training a small fraction of parameters or new modules. |
| 9 | What is a frozen parameter? | A parameter excluded from gradient updates; its value still participates in computation. |
| 10 | Why freeze the base? | Reduce trainable state, preserve immutable base, simplify task-specific adapters; not a guarantee against behavior regression. |
| 11 | How train SFT with chat messages? | Use model's template, tokenize, mask intended target positions and compute next-token loss. |
| 12 | What is label -100? | Common loss ignore index; it is not a vocabulary token and does not itself mask attention. |
| 13 | Does masked prompt matter? | Yes, it supplies context; assistant loss backpropagates through its influence. |
| 14 | How avoid double label shift? | Check model API; many causal LM implementations shift internally, so pass aligned labels. |
| 15 | Should EOS be supervised? | Include desired end-of-turn token in target mask where appropriate; otherwise generation may not learn stopping. |
| 16 | How avoid data leakage? | Dedup, group related examples by source/task/repository, split before augmentation and protect holdout. |
| 17 | What makes fine-tuning data useful? | High-quality varied, authorized examples matching desired behavior, with realistic failures and expert review. |
| 18 | What is LoRA? | Freeze W0 and learn low-rank additive update ΔW=(α/r)BA on selected linear layers. |
| 19 | Shape of A and B? | For W0 of shape d_out×d_in: A is r×d_in, B is d_out×r. |
| 20 | What is rank r? | Inner dimension limiting update rank; not original model rank or attention heads. |
| 21 | What is alpha? | Scale for adapter contribution; standard LoRA uses α/r, some variants differ. |
| 22 | Why initialize B to zero? | Starts with zero adapter correction; random A still permits a gradient to B. |
| 23 | Why A gradient initially zero? | ∂L/∂A includes B transpose; if B=0 it is zero initially. |
| 24 | What modules target? | Common Q,V, all attention or many linear layers; inspect model names and validate task gains. |
| 25 | Count LoRA params? | r(d_in+d_out) per targeted linear matrix, excluding any separately trained bias/modules. |
| 26 | Count 4096 square rank 8? | 65,536 vs 16,777,216 full, .390625%. |
| 27 | Does LoRA reduce whole model to tiny size? | No, base stays loaded plus adapter and activations; only adaptation state shrinks. |
| 28 | Higher rank always better? | No; capacity, overfit, cost and dataset determine optimal rank; sweep empirically. |
| 29 | What is adapter dropout? | Regularization on adapter path during training, disabled in eval. |
| 30 | How merge LoRA? | W'=W0+(α/r)BA at inference; validate numerical rounding and deployment. |
| 31 | Can merged model be unmerged? | If base/adapter state retained, use supported unmerge; otherwise restore original artifacts. |
| 32 | What is QLoRA? | Frozen 4-bit quantized base with trainable LoRA adapters; gradients flow into adapters through computations. |
| 33 | What is NF4? | 4-bit codebook suited to normally distributed weights; differs from uniform int4. |
| 34 | Double quantization? | Quantize quantization constants/scale metadata to reduce footprint. |
| 35 | Paged optimizers? | Manage memory spikes using paging mechanisms; benefits depend on workload/hardware. |
| 36 | Storage vs compute precision? | Stored codes can be 4-bit while operations use reconstructed BF16/FP16 values where supported. |
| 37 | 8B weight storage at BF16 vs raw 4-bit? | 16GB vs 4GB decimal, not total runtime/training memory. |
| 38 | Why QLoRA may be slower? | Dequantization/kernel overhead, hardware and throughput trade-offs; profile rather than assume. |
| 39 | Can QLoRA merge losslessly? | Not generally; quantized/requantized storage and rounding can change outputs. |
| 40 | Compare LoRA and full tune? | LoRA smaller optimizer/gradient state and adapter artifact; full tune larger flexible updates and compute/memory cost. |
| 41 | What is catastrophic forgetting? | Adaptation damages previously learned skills; use regression evaluations, careful rates/data and rollback. |
| 42 | How detect overfitting? | Training improves while held-out performance stagnates or worsens; measure task and general capabilities. |
| 43 | Which metrics for agent SFT? | Schema adherence, exact tool/arg correctness, verified execution, safe abstention and actions, latency/cost. |
| 44 | RAG vs fine-tuning? | RAG supplies fresh evidence at inference; fine-tuning changes behavior/knowledge distribution via learned parameters. |
| 45 | When use tools instead of RAG? | For current structured query, deterministic computation or authorized side-effecting actions. |
| 46 | Can fine-tuning enforce security? | No. Use least privilege, independent policy checks, validation, approval and audit. |
| 47 | What to store in registry? | Base immutable revision, adapter config/weights, tokenizer/template, dataset/version, evaluation/approval and train code. |
| 48 | How serve multiple task adapters? | Shared compatible base, authenticated routing, isolate tenant adapter access, benchmark batching and memory. |
| 49 | How decide if tuning needed? | Establish prompt/RAG baseline, quantify behavior gap, pilot and compare independent evaluation; stop if gains unjustified. |
| 50 | Design your Java vulnerability agent adaptation. | LoRA for plan/tool/schema behavior, live advisory/dependency tools for facts, deterministic build/test, approval-gated PR, held-out evaluation and rollback. |
