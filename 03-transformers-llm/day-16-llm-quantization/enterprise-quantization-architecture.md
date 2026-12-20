# Enterprise deployment — quantization selection and validation

```mermaid
flowchart LR
  A[Approved BF16/FP16 base revision] --> B[Calibration dataset and task holdout split]
  B --> C[PTQ candidates or QAT if justified]
  C --> D[Pack format, scales and metadata]
  D --> E[Compatible runtime / hardware]
  E --> F[Quality and system benchmark]
  A --> F
  F --> G{Release gates met?}
  G -->|No| H[Higher precision / alternate method]
  G -->|Yes| I[Artifact registry, canary and monitoring]
  I --> J[Rollback to approved baseline]
```

For a Java vulnerability remediation agent, quantization must preserve exact dependency coordinates, tool choice and arguments, citation/grounding, structured report format and safe abstention. A small perplexity change may hide critical failures. Run the same reviewed prompt/fixture suite; assess real tool outcomes, correct dependency graph, schema, build/test success, and policy compliance independently. Do not let any model bypass least privilege or approval. Compare BF16, candidate W8 and W4 with compatible engines; keep calibration/test isolated and representative of long/short contexts, code, language and tool examples.
| Requirement | Starting candidate | Verify |
|---|---|---|
| Quality baseline, enough accelerator RAM | BF16/FP16 | Exact quality and memory |
| Moderate memory reduction | 8-bit supported format | Latency, quality, actual dtype |
| Tight GPU RAM, weight-only inference | GPTQ/AWQ compatible runtime | Group format/kernel support, task outcomes |
| Adapter training on constrained accelerator | QLoRA NF4 | Precision, trainability, resources |
| Local Windows/CPU or CPU/GPU-offload | Compatible GGUF/llama.cpp | RAM, supported quant types/kernels, GPU layers, speed |
| Very long context | Explicit KV dtype/length/paging | Cache quality and supported backend |

Measure peak VRAM/RAM, cold/warm load, TTFT, TPOT, p95 end-to-end, input/output throughput, concurrency/goodput, cost per successful task and model/dataset revisions. Avoid benchmark claims from bit width or file size. Quantized storage can dequantize to FP16 during load in some runtimes; packed checkpoint alone is not proof of runtime memory savings. Preserve source checkpoint, quant method, bit widths, group sizes, calibration manifest, format, kernel versions, eval metrics, licenses and approved deployment profile. Canary + rollback with quality, safety and latency gates.
