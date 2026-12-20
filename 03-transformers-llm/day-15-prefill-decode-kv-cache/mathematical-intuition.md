# Mathematics — Day 15

## 1. Scaled dot-product attention using cache
Q,K,V derived via learned linear projections XW_Q, XW_K, XW_V (plus architecture-specific details). A=softmax(QKᵀ/√D_h+M), O=AV. Mask M=0 allowed, −∞ for blocked. In prefill Q and K lengths T, score shape T×T; in a one-token decode with history length t, query length 1 and score shape 1×(t+1). No lookahead allowed. Position-aware keys/caches must align with actual positions.

Single-head example Dh=2. Historical K=[[1,0],[0,1]], V=[[1,2],[3,4]]. New q=[1,1], k=[1,1], v=[5,6]. Cache after append K=[[1,0],[0,1],[1,1]], V=[[1,2],[3,4],[5,6]]. Dot products=[1,1,2], scaled=[.707107,.707107,1.414214]. Softmax≈[.248255,.248255,.503490], attention output≈[3.510470,4.510470] (see notebook for exact numbers). The query uses historical values weighted by context, not token probabilities. Output subsequently flows through remaining attention/output/FFN and vocabulary head.

## 2. Shape walkthrough
B=1,T=2,L=32,Hq=Hkv=32,Dh=128,d=4096. Prefill Q/K/V [1,32,2,128], attention scores [1,32,2,2] per layer. Decode first generated token after prefill: Q [1,32,1,128], cache K,V [1,32,3,128], scores [1,32,1,3]. With GQA Hq=32,Hkv=8, physical K,V cache [1,8,T,128] per layer, query still 32 heads; groups share KV.
 
## 3. Work illustration
If prompt P=4 and generate G=4 tokens, prefill computes four hidden positions (causal attention pairs 4×5/2=10). Decode forwards process three new tokens at total prefixes 5,6,7, visiting 5+6+7 keys per head. Cached total position evaluations=4+3=7. Naive re-forward prefixes 4+5+6+7=22 positions, causal attention pairs 10+15+21+28=74 vs cache 10+5+6+7=28. These are logical position/pair counts, not actual FLOPs, kernels or measured speedup. Prefill parallelism and attention kernels matter. 
General formula for G≥1 output tokens, no extra final forward: cached positions=P+G-1; naive positions=Σ_{i=0}^{G-1}(P+i)=GP+G(G−1)/2. Logical allowed attention pairs with cached prefill=P(P+1)/2+Σ_{i=1}^{G−1}(P+i); naive sum of triangular terms over all growing prefixes. 
## 4. KV size formula
M(bytes)=2 L Hkv Dh T B S, assuming B equally long independent requests; sum T_i for variable lengths. 2 distinguishes K and V, not FP16. S=2 for BF16/FP16. L=32,Hkv=32,Dh=128: 524,288 bytes/token=512 KiB. 4096 tokens=2,147,483,648 bytes=2 GiB. GQA Hkv=8:131,072 bytes/token=128 KiB, 4096 tokens=.5 GiB. MQA Hkv=1:16,384 B/token=16 KiB, 4096 tokens=.0625 GiB. Use binary KiB/MiB/GiB vs decimal KB/MB/GB consistently.
Illustrative single accelerator budget: 24 GiB device, reserve 16 GiB weights + 4 GiB workspace/safety => 4 GiB for KV; with full 4096-token independent requests MHA max floor(4/2)=2; GQA floor(4/.5)=8; ignores allocator/metadata/sharding and SLO. Not an actual GPU compatibility or concurrency guarantee. 8B BF16 raw weights=16,000,000,000 bytes≈14.901 GiB, which is distinct from our illustrative 16 GiB reservation. 
For page size 16 tokens and GQA config, raw per-block KV=16×128 KiB=2 MiB across layers. 37 tokens use 3 blocks=6 MiB vs logical 37×128 KiB=4.625 MiB; slack=11×128 KiB=1.375 MiB. Exact full-block sharing saves physical memory; copy-on-write for diverging partial page.

## 5. Latency and transfer estimates
With 200 ms TTFT and 99 intervals at 20 ms after first token for 100 output tokens, ≈2,180 ms excluding other overhead. For a GQA 4096-token raw KV=512 MiB, disaggregating prefill and decode at hypothetical effective 10 GiB/s requires >= .05 seconds pure transfer time (ignoring protocol/scheduling and serialization), per request. Actual network and sharding must be measured. Throughput alone not sufficient: goodput counts requests meeting SLOs.
