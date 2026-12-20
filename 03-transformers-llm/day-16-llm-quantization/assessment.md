# Day 16 — mock assessment (100 marks)
Attempt first, then reveal answers. Target ≥85. Full test ~45 minutes.
| # | Question | Marks |
|---:|---|---:|
| 1 | Explain quantization and contrast pruning, distillation and fine-tuning. | 6 |
| 2 | Compare FP32, FP16, BF16 sign/exponent/fraction, range/precision and memory. | 7 |
| 3 | Calculate INT4 symmetric scale, codes and reconstructed values for [-1,-.31,0,.52,1]. | 8 |
| 4 | Explain asymmetric quantization and zero point for range [-1,3] using unsigned 4 bits. | 7 |
| 5 | Why do outliers harm per-tensor scales? Compare granularity. | 6 |
| 6 | Pack signed int4 [-7,3] low nibble first; explain storage. | 6 |
| 7 | For dot product, derive scaling from integer codes; explain accumulator. | 6 |
| 8 | Calculate 8B raw FP32/BF16/INT8/INT4 storage and INT4 with scale per128. | 8 |
| 9 | Compare weight-only, W8A8 and KV cache dtype. | 7 |
| 10 | Explain PTQ, QAT, calibration and QLoRA. | 7 |
| 11 | Explain GPTQ objective and second-order compensation. | 7 |
| 12 | Explain AWQ scaling identity and influential activation channels. | 7 |
| 13 | Explain GGUF vs GPTQ/AWQ and actual bit rate. | 6 |
| 14 | Compare 24GiB reservations from Day15: BF16 16GiB, quantized 5GiB, overhead4, .5GiB KV/request. | 6 |
| 15 | Design enterprise model compression evaluation and rollout. | 6 |
| | Total | 100 |

<details><summary>Answer key — open after attempt</summary>

1. Approximate numerical representation, not necessarily reducing count; pruning removes/masks weights, distillation trains student, tuning updates parameters.
2. FP32 1/8/23 4 bytes; FP16 1/5/10 2 bytes; BF16 1/8/7 2 bytes. BF16 wider range, FP16 more fraction precision.
3. Scale 1/7; [-7,-2,0,4,7]; [-1,-.285714,0,.571429,1].
4. s=4/15,z=round(1/s)=4; q=clip(round(x/s)+4,0,15); reconstruct s(q−4). Range endpoints approximate.
5. One extreme enlarges scale for all; finer grouping lowers local step at metadata/kernel cost.
6. -7→1001,3→0011, packed 00111001=0x39=57; two codes per byte.
7. For symmetric scales, dot≈s_w s_xΣq_w q_x, larger int accumulator; affine subtract zero points.
8. 32,16,8,4 GB decimal; scales 0.125 GB -> 4.125 GB, estimates exclude other overhead.
9. W4A16 compressed weights + higher activation precision, W8A8 both quantized, KV separately configured.
10. PTQ existing weights with stats/reconstruction; QAT simulates/uses quant in training; calibration representative, separate holdout; QLoRA frozen base + adapters.
11. Weighted output reconstruction; correlated weight errors, approximate second-order compensation, sequential packing.
12. Wx=(WS)(S⁻¹x); activation stats identify influential channels and protect from rounding.
13. GGUF binary container, not algorithm; mixed tensor types/metadata mean effective bits differ from name.
14. 4GiB vs15GiB available → 8 vs30 raw sequence capacity; runtime/SLO constraints apply.
15. Approved reference, calibrated candidate, compatible engine, benchmark same test prompts and load, task/safety/latency/memory gates, registry, canary, rollback, independent execution policies.
</details>
