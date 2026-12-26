# Day 18 — Mathematical intuition and worked examples

All examples are calculations with explicit assumptions, not measured production results.

## 1. Latency from a timeline
Send at t=0; first token t=0.8s; then t=0.85, 0.91, 0.96, 1.0s; last token equals end (no trailing overhead).
TTFT=0.8s. ITL gaps = 50,60,50,40 ms. TPOT=(1.0-0.8)/(5-1)=0.05s = 50ms. Approx decode rate = 1/0.05=20 tokens/s, excluding first token. E2E=1.0s. For 201 tokens, TTFT=0.8s and TPOT=0.03s, E2E≈6.8s. For N=1, TPOT undefined. Stream chunks may include multiple tokens; benchmark tokenizer/count and measurement points must align.

## 2. Throughput, latency and goodput
In a 10-second observation window, 20 requests attempted; 18 complete successfully producing 900 output tokens; 15 meet all SLOs.
- Request throughput = 18/10 = 1.8 req/s.
- Output throughput = 900/10 = 90 tokens/s.
- Goodput = 15/10 = 1.5 req/s; SLO success over attempts=15/20=75%.
- Failed or unfinished attempts=2/20=10% (distinguish actual failures vs censored requests in real tests).
At constant demand λ, steady stable system, Little's law L=λW. λ=5 requests/s and mean E2E 4s -> average 20 in-flight requests including queue. Not a max concurrency, not valid for unstable queues or a p95 substitute.

## 3. Weight and KV memory (GiB, not GB)
For P parameters, b bytes/parameter: weights = P*b bytes. 8B decimal parameters at BF16 (2 bytes) ≈ 14.90 GiB; ideal packed INT4 ≈ 3.73 GiB, excludes scales/metadata, non-quantized tensors and workspaces.
For B active sequences of equal cached length T:
KV bytes = 2*L*B*T*H_kv*D_head*p (K and V, layers, heads, bytes per element). For variable lengths replace B*T with sum of sequence lengths; count shared blocks only once and round unshared sequences to blocks.
GQA example L=32,H_kv=8,D=128,BF16 p=2 -> 131072 B=128 KiB/token. At 4096 tokens -> 0.5 GiB/request. At 8192 -> 1 GiB/request. With block=16, cost 2 MiB/block. Full-context slots use prompt + generated positions and must fit max_model_len. Raw KV cache at 4096 tokens for 16 such requests = 8 GiB, before metadata.

Assume 24 GiB accessible capacity, weight 14.90 GiB; reserve 3 GiB for all other usage (hypothetical). Residual ≈6.10 GiB: floor(exact available bytes/131072)=49,961 token positions, block-rounded floor(available bytes/2MiB)*16=49,952. With 4096-token unshared requests: floor(49,952/4096)=12 requests under this ideal memory arithmetic. Use exact Python code for precise numbers; reserve and allocator behavior measured on actual engine. This is an upper-bound memory sizing model, not a safe production concurrency or throughput promise. Scheduler budget, runtime overhead, graph capture, sharding and fragmentation reduce capacity.

## 4. Block table and sharing
For token t, logical block = t // block_size, offset = t % block_size. Physical block = block table[logical]. For t=33, size16, table [5,1,7] -> physical 7 offset1.
For lengths [17,31,50] and size16, ceil(length/16) = [2,2,4], allocated slots=128, used=98, internal waste 30, utilization=98/128=76.5625%.
For two requests with 128-token common prefix (8 blocks) + 20 tokens each (2 blocks each), unshared blocks 2*(8+2)=20; shared physical blocks 8+2+2=12; 8 blocks saved. Requires compatible identical full prefix, resident cache, authorization and no mutation of shared blocks.

## 5. Roofline intuition
Simplified arithmetic intensity AI = FLOPs / bytes moved. Attainable FLOPs/s ≤ min(peak compute FLOPs/s, bandwidth bytes/s * AI). Example 100 TFLOP/s, 1 TB/s, crossover 100 FLOPs/byte. If AI=10, bandwidth ceiling 10 TFLOP/s; AI=200, compute ceiling 100 TFLOP/s. Actual GPU utilization, precision, kernel and topology matter. For 8B dense BF16 weights streamed once from memory per decode step, 16 GB / 1 TB/s = 16 ms lower-bound time for that simplified weight-stream component. Batch 8 can share this step across 8 sequences, but attention/KV, compute, launch, synchronization and communication also cost time. Never infer exact TPOT from this bound.

## 6. Capacity and task economics
Suppose benchmark at target traffic distribution yields 240 usable output tokens/s and output demand 100 tokens/request at 4 requests/s (=400 tokens/s). Output-only lower-bound replicas = ceil(400/240)=2. Verify full workload prefill and queue/SLO, headroom, failures, capacity pool and per-replica batch dynamics. Better benchmark goodput in requests/s: 3 replicas each at 1.6 SLO-good req/s provide nominal 4.8 req/s; with one replica down 3.2 <4; 4 replicas survive one failure nominally 4.8. Independence/scaling and load assumptions must be verified.
At $3 per replica-hour, 4 replicas, 9,000 successful tasks/hour: $12/9000 = $0.001333/task infrastructure-only. Hypothetical cost, not actual cloud price. Include idle time, embedding/reranking, tools, network, service overhead, retries and task quality in real TCO. Agent: 3 sequential LLM calls, each 0.8s TTFT + 100 generated tokens at 30ms gap, plus 2 tools at 1s each -> 3*(0.8+99*.03)+2=13.31s (no overlap or overhead). Do not sum component percentiles to predict P95.
