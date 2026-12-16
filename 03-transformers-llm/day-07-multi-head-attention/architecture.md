## Architecture
Input X → Q/K/V projections → split projected features → transpose → scaled scores → mask → softmax → weighted values → merge heads → output projection. RoPE, when used, rotates Q and K before scoring.
For B=2, L=5, D=8, H=2: X [2,5,8] → projected Q/K/V [2,5,8] → [2,5,2,4] → [2,2,5,4]. Scores [2,2,5,5], context [2,2,5,4], merged [2,5,8].
For D=4096 and H=32, each head projection is 4096×128. Concatenation preserves features for learned output mixing. Example head outputs [.2,.8] and [.6,.4] concatenate to [.2,.8,.6,.4]; a projection adding the last two features to the first two yields [.8,1.2,.6,.4].
## Enterprise scenario
At 16,384 tokens, 32 layers, FP16, 32 query heads, head width 128: MHA needs 8 GiB raw cache per sequence; GQA with 8 KV heads needs 2 GiB. Ten sequences need 80 vs 20 GiB. Add model weights, workspace and allocator overhead before sizing GPUs. Benchmark domain accuracy, tool success, TTFT, inter-token latency, throughput, concurrency, cost per successful task and isolation. Use agent-specific context, retrieval and token budgets. Masks do not replace authorization.
