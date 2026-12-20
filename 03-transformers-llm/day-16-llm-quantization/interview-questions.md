# Day 16 — 50 interview questions
| # | Question | Interview-ready answer |
|---:|---|---|
| 1 | What is quantization? | Approximate tensors with lower-bit codes and metadata to reduce memory/communication, trading error. |
| 2 | Does quantization reduce parameter count? | Normally no: each logical parameter is approximated with fewer bits. |
| 3 | Quantization vs pruning? | Quantization changes precision; pruning removes/masks weights, may exploit sparsity. |
| 4 | Quantization vs distillation? | Distillation trains student from teacher; quantization approximates tensor representation. |
| 5 | FP32 vs FP16 storage? | 4 vs 2 bytes per scalar. |
| 6 | FP16 vs BF16? | Both 16-bit; FP16 5 exponent/10 fraction, BF16 8/7; range vs precision. |
| 7 | FP16 max finite magnitude? | 65504 under standard binary16. |
| 8 | Why BF16 popular? | Wider exponent range helps avoid overflow/underflow, suitable hardware needed. |
| 9 | FP8 E4M3 vs E5M2? | Trade exponent/fraction; variants/special encodings and scaling differ. |
| 10 | INT8 signed range? | −128..127, symmetric narrow-range often −127..127. |
| 11 | INT4 signed range? | −8..7, narrow symmetric often −7..7. |
| 12 | Define scale and zero point. | Scale maps code steps to real units; zero point maps real zero to integer code. |
| 13 | Symmetric quantization formula? | s=max|x|/qmax; q=clip(round(x/s)); reconstruct sq. |
| 14 | Asymmetric formula? | s=range/(qmax−qmin), z rounded/clipped, q=clip(round(x/s)+z), xhat=s(q−z). |
| 15 | What is dequantization? | Approximate original values by decoding codes with scale/codebook/zero-point. |
| 16 | Quantization error? | x−xhat from rounding and clipping; measure MSE, task/output impact. |
| 17 | Is rounding error always ≤s/2? | In-range uniform nearest rounding only; clipped outliers can exceed. |
| 18 | Why outliers matter? | Large ranges increase quantization steps for smaller values. |
| 19 | Per tensor vs channel vs group? | Scale shared across all vs channel vs local groups; better local fit with metadata. |
| 20 | Group size tradeoff? | Smaller groups can reduce error but add scale storage and kernel overhead. |
| 21 | What is W4A16? | Stored 4-bit weights, 16-bit activations; actual compute/accumulator precision depends on kernel. |
| 22 | What is W8A8? | Weights and activations both quantized 8 bit, often int32 accumulate and scaled output. |
| 23 | Can int8 hold dot product sum? | Generally no; larger accumulator required; analyze overflow. |
| 24 | Why pack int4? | Two nibbles per byte; an int8 array of int4 codes still uses a byte/code. |
| 25 | 8B BF16 raw weight memory? | 16 GB decimal, ≈14.90 GiB. |
| 26 | 8B INT4 raw? | 4 GB decimal, excludes scales/other tensors/runtime. |
| 27 | Scales per128 with 2 bytes each at 8B? | 0.125 GB; total raw+scale 4.125 GB under assumptions. |
| 28 | 70B INT4 raw size? | 35 GB decimal; not hardware-fit guarantee. |
| 29 | PTQ? | Quantize pretrained model using statistics/calibration or rounding, generally without extensive retraining. |
| 30 | QAT? | Train/fine-tune with quantization effects (often fake quant) to improve low-bit behavior. |
| 31 | Static vs dynamic activation quantization? | Precalibrated fixed scales vs runtime scales; framework-specific terms. |
| 32 | Calibration dataset? | Representative inputs used to estimate activation statistics/reconstruction; holdout separate. |
| 33 | GPTQ? | Weight-only PTQ using approximate second-order layer reconstruction information and compensation. |
| 34 | GPTQ reconstruction objective? | Minimize ||(W−Wq)X||²; approximate curvature related to XXᵀ. |
| 35 | AWQ? | Activation-aware weight PTQ protecting influential channels by equivalent scaling before quantization. |
| 36 | Does AWQ always store salient weights FP16? | No; original approach uses equivalent channel scaling to improve low-bit quantization. |
| 37 | What is NF4? | Nonuniform 4-bit codebook designed for normal-like weight distributions. |
| 38 | LLM.int8()? | Mixed precision int8 algorithm handling activation outlier features in higher precision. |
| 39 | QLoRA vs QAT? | QLoRA freezes quantized base and trains adapters; QAT includes quant effects in training of parameters. |
| 40 | What is GGUF? | Binary model tensor/metadata container, not one quantization algorithm. |
| 41 | Q4_K_M exactly 4 bits/parameter? | Not guaranteed; group scales and mixed tensor types influence effective bits. |
| 42 | Safetensors vs GPTQ/AWQ? | Safetensors serialization; GPTQ/AWQ methods/packing metadata. |
| 43 | Weight INT4 implies KV INT4? | No, KV cache has independent dtype and geometry. |
| 44 | Quantized checkpoint always small runtime memory? | No; engine may unpack/dequantize; other memory components remain. |
| 45 | Lower bits always faster? | No; kernel support, dequant overhead, bandwidth, batch, hardware and activation dtype determine. |
| 46 | Quantized model always same quality? | No; benchmark task correctness, regression, long context, safety and uncertainty. |
| 47 | Requantize already quantized model? | Can compound error; use original high-precision source when possible. |
| 48 | How select GPU precision? | Profile reference and candidates on target hardware/runtime with identical evaluation conditions. |
| 49 | How choose format for local CPU vs server GPU? | Compatible GGUF runtime for CPU/offload, compatible GPTQ/AWQ/int8/FP8 kernels for GPU; benchmark. |
| 50 | Architect release process? | Govern source/calibration, version artifact/layout, compare quality/SLO/memory/cost, canary and rollback, independent tool controls. |
