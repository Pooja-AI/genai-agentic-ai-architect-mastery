# Day 12 — Mock assessment (100 marks)
Attempt without notes. Target 85/100. Allow 40–50 minutes for the full exam; today's short slot can cover selected questions.
| # | Question | Marks |
|---:|---|---:|
| 1 | Explain transfer learning and how fine-tuning differs from pretraining. | 6 |
| 2 | Differentiate SFT objective from the full vs PEFT parameter-update strategy. | 6 |
| 3 | For IDs [11,12,13,21,22,99], first 3 prompt, rest assistant/EOS: write masked labels and explain shift. | 7 |
| 4 | Calculate masked CE from assistant probabilities .8,.5,.25. | 6 |
| 5 | Derive LoRA matrix formula, dimensions and rank constraint. | 8 |
| 6 | For W=[[1,2],[3,4]], A=[[1,2]], B=[[.1],[.2]], x=[2,1], r=1, α=2, calculate y. | 8 |
| 7 | Calculate LoRA parameters and percentage for 4096 square rank 8. | 7 |
| 8 | Why initialize A random and B zero? Derive initial A gradient intuition. | 6 |
| 9 | Explain QLoRA, NF4, double quantization and paged optimizers. | 8 |
| 10 | Estimate 8B raw BF16 and int4 storage; distinguish total training memory. | 7 |
| 11 | Compare LoRA rank, alpha, target choices and dropout. | 5 |
| 12 | Explain data split and catastrophic forgetting tests. | 6 |
| 13 | Describe adapter merge vs runtime swap and constraints. | 5 |
| 14 | Compare RAG, SFT and tool execution for changing vulnerability versions. | 7 |
| 15 | Design release architecture and evaluation gates for a Java remediation agent. | 8 |
| | Total | 100 |

<details><summary>Answer key — open after completion</summary>

1. Reuse pretrained knowledge; change weights/adapters to task objective instead of random initialization.
2. SFT uses instruction-response targets; full vs PEFT determines trainable parameters.
3. [-100,-100,-100,21,22,99]; logits at prior position predict next label; many HF models shift internally. Prompt visible.
4. ≈0.767528 nats.
5. ΔW=(α/r)BA, A:r×d_in, B:d_out×r, rank ≤r.
6. [4.8,11.6].
7. 65,536, .390625% of 16,777,216.
8. Initial ΔW zero; ∂L/∂A includes B^T so zero at first step, while B gradient can be nonzero.
9. Frozen compressed 4-bit base; higher precision trainable adapters; NF4 codebook, quantized scales and memory paging.
10. 16 GB, 4 GB raw; add quantization metadata, gradients/optimizer where trainable, activations and buffers.
11. Rank capacity, alpha scaling, targets determine adapted layers, dropout regularizes.
12. Group split before augmentation, protect holdout; compare general task regressions, domain and safety, keep rollback.
13. W'=W0+scale BA in dense precision; runtime swap preserves flexibility; match base revision/shape, test numerical effects.
14. RAG/live tools for current facts, tune response/tool behavior only if baseline fails, deterministic execution.
15. Approved examples, versioned training/masks, adapter registry, independent evaluation, release approval, least-privilege execution, audit and rollback.
</details>
