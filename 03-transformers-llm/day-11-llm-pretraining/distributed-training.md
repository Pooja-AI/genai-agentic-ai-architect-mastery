# Distributed training — architect decision table

| Technique | What is distributed? | Trade-off |
|---|---|---|
| DDP | Each replica owns model; batches differ, gradients all-reduced | Easy scaling but replicated state and communication |
| Tensor parallelism | Matrix/head operations split across devices | Frequent collective operations; fast interconnect matters |
| Pipeline parallelism | Consecutive layers split into stages | Microbatch schedule and pipeline bubbles |
| ZeRO stage 1 | Optimizer states | Reduces replicated optimizer memory |
| ZeRO stage 2 | Optimizer states + gradients | More communication |
| ZeRO stage 3 | Also parameters | All-gather and reduce-scatter overhead |
| FSDP full sharding | Parameters, gradients and optimizer shards | Manage sharding boundaries, prefetch and checkpointing |
| Context parallelism | Long sequence/context dimension | Exchanges attention-related data |
| Sequence parallelism | Some per-token operations across devices | Reduces replicated activation memory |
| Expert parallelism | Experts on different devices for MoE | Routing imbalance and all-to-all traffic |

A hybrid topology may use model/tensor parallel groups within fast nodes and data parallel groups across nodes. Measure actual tokens/sec, accelerator utilization, network time and memory; do not assume linear scaling. Choose microbatch, accumulation and pipeline schedule to avoid OOM and bubbles.
BF16 has FP32-like exponent range with reduced mantissa; FP16 smaller exponent range may require dynamic loss scaling. FP8 can improve throughput on supporting hardware but requires careful scaling and validation. Activation checkpointing discards selected intermediates, recomputes them during backward, saving memory at compute cost.
 
Checkpoint the model, optimizer, scheduler, precision scaler where used, RNG, data cursor, step, tokenizer and training configuration. Use atomic manifests/checksums and tested restore, retain multiple checkpoints, separately export inference weights. On failure resume from last committed state; avoid duplicate or skipped data silently. Monitor loss spikes, NaNs, throughput, data availability, checkpoint lag, network bottlenecks and budget.
