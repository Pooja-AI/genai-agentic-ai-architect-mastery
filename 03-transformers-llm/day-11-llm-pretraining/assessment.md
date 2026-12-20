# Day 11 — Mock assessment (100 marks)

Attempt without notes first. Target ≥85. Suggested timing: 40–50 minutes if completing the entire assessment instead of the daily abbreviated interview slot. No score has been recorded.

| # | Question | Marks |
|---:|---|---:|
| 1 | Explain pretraining in layman's terms and why it is self-supervised. | 5 |
| 2 | Distinguish full pretraining, continued pretraining, SFT and inference. | 5 |
| 3 | For IDs [10,20,30,40,50], write x and y; explain mask. | 5 |
| 4 | Describe approved data, dedup, grouped split and contamination checks. | 8 |
| 5 | Calculate stable softmax for [2,1,0,-1,.5] and CE for target 0. | 8 |
| 6 | Derive CE gradient for true probability p under one-hot target; explain mean masking. | 8 |
| 7 | For x=2,w=3,y=10, square loss, lr=.1, calculate gradient and new loss. | 7 |
| 8 | Write AdamW update and contrast SGD. | 7 |
| 9 | Explain warmup, decay and norm clipping. | 5 |
| 10 | Calculate global batch at micro=2, accumulation=8, DP=16, length=4096. Explain unequal lengths. | 7 |
| 11 | Calculate perplexity from loss 2; explain comparability. | 5 |
| 12 | Estimate FLOPs for 8B params and 1T tokens, 128 GPUs at 1e15 peak and .4 utilization; $3/GPU-hour. | 10 |
| 13 | Compute state memory at 16 bytes/param for 8B; choose sharding and explain activation tradeoff. | 8 |
| 14 | Design checkpoint/recovery and training evaluation. | 5 |
| 15 | Decide RAG vs SFT vs continued/full pretraining for engineering knowledge and justify. | 7 |
| | Total | 100 |

<details><summary>Answer key — reveal after attempting</summary>

1. Predict next token using text itself as labels; optimize model weights.
2. Random init vs pretrained domain objective vs instruction-response adaptation vs fixed-weight generation.
3. x=[10,20,30,40], y=[20,30,40,50]; future positions blocked.
4. Provenance, rights, privacy/quality, exact and near dedup, split source groups before windowing/repeat, exclude benchmark overlaps.
5. [0.563021,0.207124,0.076197,0.028031,0.125627]; loss ≈0.574438.
6. p-y per token; average valid targets only, accounting for distributed normalization.
7. Loss16, gradient -16, new w4.6, new loss .64.
8. Corrected moment estimates and w←(1-ηλ)w-ηm_hat/(sqrt(v_hat)+ε); SGD uses gradient directly.
9. Warmup increases LR; decay reduces later LR; global clipping scales vector down.
10. 256 sequences, 1,048,576 positions; normalize by valid tokens, not equal means for unequal lengths.
11. exp(2)=7.389; same tokenizer, data, mask, context.
12. 4.8e22 FLOPs, 5.12e16 FLOP/s, 260.42 wall h, 33,333 GPU-h, $100k illustrative only.
13. 128 GB aggregate; FSDP or ZeRO-3, choose topology by interconnect; checkpoint activations to trade recompute for memory.
14. Full state, data cursor, tokenizer/config and verified restore; holdout CE, task and safety metrics, no train-only judgment.
15. Fresh knowledge via RAG, verified live actions via tools; behavior via SFT, domain language via continued pretraining, scratch only with cost/data/strategic case.

</details>
