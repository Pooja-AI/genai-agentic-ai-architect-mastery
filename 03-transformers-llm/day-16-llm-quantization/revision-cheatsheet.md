# Day 16 — 70-concept revision cheat sheet

| Concept | Definition/formula | Interview distinction |
|---|---|---|
| Quantization | Lower-bit tensor approximation | Not parameter pruning |
| Parameter | Logical learned value | Count remains |
| Precision | Representable resolution | Different from range |
| FP32 | 32 bits 1/8/23 | 4 bytes |
| FP16 | 16 bits 1/5/10 | 2 bytes |
| BF16 | 16 bits 1/8/7 | Wide exponent |
| FP8 | E4M3/E5M2 variants | Hardware/scaling |
| INT8 | Signed -128..127 | Narrow symmetric often −127..127 |
| INT4 | Signed -8..7 | Two packed per byte |
| NF4 | Nonuniform codebook | Not uniform integer |
| Sign | Positive/negative | Float bit |
| Exponent | Magnitude range | Float representation |
| Fraction | Resolution | Implicit leading bit for normals |
| Scale | Real value per code step | Metadata |
| Zero-point | Code corresponding to real 0 | Affine |
| Symmetric | Centered code grid | Often z=0 |
| Asymmetric | Shifted affine grid | Different range |
| Quantize | clip(round(x/s)+z) | Integer approximation |
| Dequantize | s(q-z) | Reconstruct approximate |
| Round | Nearest representable code | Tie rule varies |
| Clip | Saturate outside range | Can increase error |
| MSE | Mean squared reconstruction error | Not downstream quality alone |
| Outlier | Extreme value | May enlarge scale |
| Per tensor | One scale | Metadata low |
| Per channel | Scale per row/col | Better local fit |
| Per group | Scale per block of weights | Trade noise vs metadata |
| Group size | Weights per scale | Kernel/layout-specific |
| Packing | Store 2 four-bit codes per byte | Int8 code array not packed |
| Nibble | 4 bits | Sign extend on unpack |
| Weight storage | Bits per encoded weight | Not compute dtype |
| Activation dtype | Precision of input/intermediate | Independent |
| KV cache dtype | Precision of K/V activations | Independent |
| Accumulator | Sum products dtype | INT32 common for int8 |
| W4A16 | 4-bit weights,16-bit activation | Weight-only |
| W8A8 | 8-bit weights and activations | Kernel-dependent |
| Mixed precision | Different dtypes by tensor/op | Preserve critical ops |
| PTQ | Quantize after training | Often calibration |
| QAT | Training with quant effects | More compute |
| Fake quant | Simulate round/dequant in training | STE may be used |
| Static activation scale | Precalibrated scale | Framework dependent |
| Dynamic activation scale | Runtime scale estimation | Overhead |
| Calibration | Representative sample statistics | Separate holdout |
| GPTQ | Approx second-order weight PTQ | Layer reconstruction |
| Hessian proxy | Activation correlation matrix | Weight error sensitivity |
| Compensation | Adjust unquantized weights | Reduce correlated error |
| AWQ | Activation-aware weight PTQ | Equivalent scaling |
| Scaling identity | Wx=(WS)(S^-1x) | Before quantization |
| LLM.int8 | Mixed int8 outlier handling | Higher precision features |
| QLoRA | Frozen quantized base + adapter | Not full QAT |
| Double quantization | Compress quant metadata | Extra reconstruction |
| GGUF | Binary tensor+metadata format | Not algorithm |
| Q4_K_M | A GGUF quant recipe name | Effective b/w differs |
| Safetensors | Tensor serialization format | Not quant dtype |
| Kernel | Compute implementation | Support determines performance |
| Dequant overhead | Decode codes to compute | May lower speed |
| Raw byte count | N×b/8 | Excludes overhead |
| 8B BF16 | 16 GB raw | Decimal GB |
| 8B INT4 | 4 GB raw | Not total VRAM |
| Group metadata | ceil(N/g) × scale bytes | Plus zeros/padding |
| Effective bits | Total bytes ×8/N | May exceed nominal |
| GPU RAM | Weights+KV+workspace+reserve | No simple file-size fit |
| CPU offload | Some computation/state outside GPU | Transfer speed tradeoff |
| Requantization | Quantize approximate checkpoint again | Error can compound |
| Task evaluation | Held-out objective success | Not only layer MSE |
| Perplexity | exp(mean NLL) | Same tokenization/data |
| Latency | TTFT/TPOT/complete | Measure load |
| Throughput | Tokens per second | Compare batch and context |
| Quality gate | Approved threshold vs reference | Safety and tool correctness |
| Registry | Version source, format, config, eval | Rollback reproducibility |
| Runtime controls | Auth/schema/approval | Not model precision |

## Formula cards
| Formula | Worked result |
|---|---|
| Symmetric scale | max_abs/(2^(b−1)−1); INT4 on ±1 → 1/7 |
| Symmetric reconstruct | s×clip(round(x/s)) |
| Affine | scale=(hi−lo)/(2^b−1), zero point round(−lo/scale) |
| MSE | mean((x−xhat)^2) |
| Int dot | sw sx × sum(qw qx) |
| Pack | -7 low,3 high → 0x39 |
| Raw memory | N×bits/8; 8B INT4 → 4 GB |
| Group scale | 8B/128×2=0.125 GB |
| GPTQ-inspired | H=[[2,1],[1,2]], e=[.2,-.1] reduces .08→.06 |
| AWQ identity | Wx=(WS)(S^-1x) |
