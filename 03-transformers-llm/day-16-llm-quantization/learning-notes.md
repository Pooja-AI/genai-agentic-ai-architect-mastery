# Day 16 — Quantization from absolute fundamentals to architecture

## 1. What is quantization?
All model parameters are numbers in tensors. Their storage types determine bytes consumed and numerical representability. Quantization approximates a continuous/high-precision tensor with lower-bit values plus necessary metadata (e.g., scale, zero point, nonuniform codebook). It reduces memory/transfer and can improve inference throughput with suitable kernels and hardware, but introduces error. It does not inherently remove parameters, layers or vocabulary tokens. FP16/BF16 casting reduces floating-point precision; integer affine quantization is a particular compression method, not the same conversion.

Analogy: Instead of storing very detailed measurements, store a shorter code with an associated unit scale. Reconstruction approximates original. The computer still needs all logical weights, but reads compressed encodings. Quantization isn't fine-tuning or pruning; PTQ can leave underlying learned source weights unchanged while generating an approximate artifact.

## 2. Numerical formats
Floating-point numbers encode sign, exponent, fraction. Normalized value (-1)^s × (1+fraction) × 2^(exponent-bias). Special exponent values encode zeros/subnormals/infinities/NaNs; simplified formula applies to finite normalized values.
| Format | Bits | Sign/exponent/fraction | Storage | Notes |
|---|---:|---|---:|---|
| FP32 | 32 | 1/8/23 | 4 bytes | Wide range and fine precision |
| FP16 | 16 | 1/5/10 | 2 bytes | More fraction bits than BF16, narrow exponent |
| BF16 | 16 | 1/8/7 | 2 bytes | FP32-like exponent range, fewer significand bits |
| FP8 E4M3 / E5M2 | 8 | 1/4/3 or 1/5/2 | 1 byte | Variants/special values/scaling differ; hardware support |
| INT8 signed | 8 | Integer codes | 1 byte | Usually -128..127; symmetric scheme may use -127..127 |
| INT4 signed | 4 | Integer codes | .5 byte packed | Usually -8..7; symmetric narrow-range -7..7 |
| NF4 | 4 | Nonuniform codebook | .5 byte packed | Designed for normal-like weights; code indices and metadata |

BF16 vs FP16: identical raw size; BF16 wider exponent suitable for many training/inference situations, FP16 higher fraction precision near same scale, may overflow beyond ~65504. BF16 has 7 explicit fraction bits (plus implicit leading bit for normals), FP16 has 10, FP32 23. Precision is not range. A raw signed 4-bit integer code maps to limited levels; scales recover tensor magnitude. Do not confuse W4 with FP4 or NF4.

## 3. Quantization and dequantization
Consider weights [-1.0,-.31,0,.52,1.0]. A symmetric narrow-range INT4 representation chooses qmax=7, scale = max(abs(w))/7 = .142857. Quantize q=clip(round(w/scale),-7,7). Codes [-7,-2,0,4,7]. Dequantize w_hat=q×scale ≈ [-1,-.285714,0,.571429,1]. We store q plus scale, not all original decimals. Reconstruction differs slightly. A code may be stored as int8 in a toy implementation; it requires packing two 4-bit codes in each byte for real 4-bit storage. 
Asymmetric affine quantization: qmin=0,qmax=255 for UINT8; scale=(max-min)/(qmax-qmin), zero-point z=clip(round(qmin-min/scale),qmin,qmax). Include zero in fitted range if zero must be representable. q=clip(round(x/scale)+z); reconstruct x_hat=scale(q-z). Zero point makes real zero map to an integer code. Clipping reduces outlier range but saturates some values. Round nearest (ties depend on implementation), rounding error, clipping error, underflow/overflow different issues.

## 4. Granularity and outliers
- Per tensor: one scale, cheap metadata, sensitive to large outlier.
- Per channel (column/row according to weight convention): separate scale, better fit distribution, more metadata.
- Per group: group of e.g. 32/64/128 weights, separate scale/zero-point, balance quality and overhead. Quantization axis/grouping and format matter, group sizes are not universal defaults.
- Per token activation: dynamic calibration for each input token, overhead and possible kernel constraints.
An outlier expands range, causing coarse steps for most weights. Use group scales, clipping, mixed precision or activation-aware methods. Weight reconstruction MSE matters but output error on representative activations is generally more relevant. Error accumulates across layers; small perturbations can change greedy token choice if top logits close.

## 5. Weight-only vs weight-and-activation vs KV
W4A16 = 4-bit stored weights, 16-bit activation precision; compute often dequantizes weights in tiles and uses compatible fused matmul. Accumulation precision is separately chosen and hardware/backend-specific. W8A8 quantizes both weights and activations (integer matmul or mixed kernels; int32 commonly accumulates products); scaling/dequantization converts output, and biases/nonlinear ops may stay higher precision. FP8 denotes lower floating formats, not integer. Quantization can reduce transfer and increase arithmetic throughput only if runtime supports efficient fused packed kernels; naive dequantization to full tensors may erase memory/speed benefits.
KV-cache dtype is separate: weight-only INT4 does NOT imply KV INT4. Long-context/concurrency may be cache-dominated even when weights fit. Quantized KV has scales, metadata, quality and kernel trade-offs. Training precision, stored weights, activation dtype, KV dtype, accumulator and output logits dtype are different choices. Mixed precision may retain embeddings, norms or sensitive layers higher precision.

## 6. PTQ vs QAT
Post-Training Quantization (PTQ) converts an already-trained model with calibration/statistics/reconstruction or simple rounding; usually no large-scale task retraining. Representative calibration examples capture activation and outlier behavior; keep calibration separate from evaluation, safeguard provenance and privacy. Dynamic quantization may estimate activation scales during execution; static activation quantization calibrates offline. Terminology varies by framework.
Quantization-Aware Training (QAT) includes low-precision/fake-quant effects during training/fine-tuning, while training often uses floating weights and gradient approximations such as straight-through estimator for rounding. Can recover quality but costs data, training and evaluation. QLoRA (Day 12) freezes 4-bit base and tunes adapters, different from full QAT.

## 7. GPTQ
GPTQ is a weight-only post-training method for Transformers using approximate second-order information to reduce layer reconstruction error. For layer y=W x, aim to choose representable Q(W) minimizing ||(W-Q(W))X||² over calibration activations X. Approximate Hessian related to XXᵀ measures which weight errors most damage outputs. Sequentially quantize and use correlations to compensate still-unquantized weights; grouping/damping/kernel details matter. Typically offline calibration, then pack checkpoint. Runtime backend must support method/layout. A tiny 2-feature compensation demo is simplified insight, not production GPTQ.

## 8. AWQ
Activation-aware Weight Quantization is weight-only PTQ. Use representative activation statistics to identify influential channels; rescale weights and inverse-rescale activations equivalently before quantization to protect salient directions from rounding error. Exact scaling leaves floating-point function unchanged, then low-bit approximation applied. The original approach protects important channels through equivalent scaling rather than requiring all salient weights stored full precision. Calibration and supported packing/kernels matter. Our toy rescaling is not the real AWQ scale-search algorithm.

## 9. bitsandbytes and NF4
bitsandbytes offers low-bit storage/loading methods, including LLM.int8() mixed precision handling of activation outliers and 4-bit NF4/FP4 support. NF4 maps values to nonuniform codebook levels suited to normal-like weights; not uniform signed INT4. QLoRA uses frozen low-bit base, NF4, double quantization of constants and adapters (Day 12). Efficient inference and fine-tuning behavior depends on backend and hardware; validate the actual deployed method.

## 10. GGUF
GGUF is a binary model container/file format storing tensors, tensor types and metadata used by ggml/llama.cpp runtimes, not itself a quantization algorithm. Files can contain multiple tensor precisions, including quantized block schemes such as Q4_K_M, Q5_K_M, Q8_0 and higher precision variants. Names denote specific layout/recipes, not universally exact 4/5/8 bits per parameter including metadata. GGUF is common for local CPU/GPU-offload inference (e.g. llama.cpp-compatible tools); hardware support and runtime determine actual memory/throughput. Safetensors likewise a tensor serialization format, not synonymous with unquantized weights. GPTQ/AWQ are methods with corresponding checkpoint layouts; avoid mixing incompatible files and kernels. Converting already quantized weights again may compound error; prefer original approved high-precision checkpoint when possible.

## 11. Enterprise selection and evaluation
Start with BF16/FP16 reference. Profile model geometry, GPU memory, kernel support and target SLO. Candidate choices: 8-bit for conservative compression; 4-bit GPTQ/AWQ for compatible GPU weight-only inference; bitsandbytes NF4 for QLoRA experiments; compatible GGUF for local CPU/GPU-offload. Compare same model revision, tokenizer, prompts, context/output length, generation settings, hardware and batch/concurrency/load. Measure task correctness, grounding, tool call/schema validity, perplexity on same tokenization, safety/regression, latency/TTFT/TPOT, throughput, peak memory, power/cost if relevant. Bit width alone is not accuracy or speed. Keep higher precision fallback and rollback. Never confuse quality loss with authorization; maintain separate policy validation for agent actions.
