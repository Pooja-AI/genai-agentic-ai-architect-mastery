# Day 07 — Multi-head attention and masking
## Intuition
One head produces one distribution per query; multiple heads allow different distributions in learned subspaces. A head can access the entire input through its projection, not merely a fixed slice of the original embedding. Linguistic specialization is not guaranteed.
## Architecture
Input X → Q/K/V projections → split projected features → transpose → scaled scores → mask → softmax → weighted values → merge heads → output projection. RoPE, when used, rotates Q and K before scoring.
For B=2, L=5, D=8, H=2: X [2,5,8] → projected Q/K/V [2,5,8] → [2,5,2,4] → [2,2,5,4]. Scores [2,2,5,5], context [2,2,5,4], merged [2,5,8].
For D=4096 and H=32, each head projection is 4096×128. Concatenation preserves features for learned output mixing. Example head outputs [.2,.8] and [.6,.4] concatenate to [.2,.8,.6,.4]; a projection adding the last two features to the first two yields [.8,1.2,.6,.4].
## Fusion and complexity
Fused QKV concatenates weight matrices and performs one larger multiplication; it does not reduce parameters. Conventional MHA has 4D² weights excluding biases, independent of head count at fixed projected width. Dense attention arithmetic O(L²D), projections O(LD²). Materialized scores occupy O(BHL²) elements.
## Masks
Padding masks exclude invalid keys; padded query outputs may still need ignoring. Causal masks exclude future keys, preventing target leakage during parallel next-token training. Combined masks use logical AND when True means allowed. Additive masks use zero for allowed and negative infinity for blocked. Fully masked rows require safe handling; our implementation returns zero weights. Sliding-window masks restrict recent positions, but dense masking alone does not reduce arithmetic. Block-diagonal masks isolate packed sequences. PyTorch SDPA True means allowed; MultiheadAttention boolean masks True means blocked.
## MHA, GQA, MQA
MHA has one KV head per query head; GQA shares KV within groups; MQA shares one KV head across all queries. Query distributions remain independent. For 32 query heads and 8 KV heads, four queries share each KV head. Repeating KV in a teaching implementation is not a memory-efficient production kernel.
| Architecture | KV heads | Parameters per layer (D=4096, head=128) | FP16 cache at 4096 tokens, 32 layers |
|---|---:|---:|---:|
| MHA | 32 | 67,108,864 | 2048 MiB |
| GQA | 8 | 41,943,040 | 512 MiB |
| MQA | 1 | 34,603,008 | 64 MiB |
GQA reduces KV storage and projection work, not the number of query-key interactions. FlashAttention optimizes memory movement for exact dense attention and can coexist with GQA. Neither cache savings nor fewer parameters guarantees proportional speedup.
## Enterprise scenario
At 16,384 tokens, 32 layers, FP16, 32 query heads, head width 128: MHA needs 8 GiB raw cache per sequence; GQA with 8 KV heads needs 2 GiB. Ten sequences need 80 vs 20 GiB. Add model weights, workspace and allocator overhead before sizing GPUs. Benchmark domain accuracy, tool success, TTFT, inter-token latency, throughput, concurrency, cost per successful task and isolation. Use agent-specific context, retrieval and token budgets. Masks do not replace authorization.
