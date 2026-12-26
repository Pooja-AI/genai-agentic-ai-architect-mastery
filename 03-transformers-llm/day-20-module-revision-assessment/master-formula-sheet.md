# Master formula sheet — 15 worked exercises
All sizes are raw theoretical examples unless otherwise stated. GiB=2^30 B, KiB=2^10 B; B in shapes means batch, bytes elsewhere explicitly.

| # | Formula / problem | Worked result |
|---:|---|---|
| 1 | Embedding table V*d; V=32k, d=4096 | 131,072,000 parameters; BF16 250 MiB |
| 2 | Head dimension d/Hq; 4096/32; GQA Hkv=8 | 128; four Q per KV head |
| 3 | Cosine([1,2],[2,1]) | 4/(sqrt5*sqrt5)=0.8 |
| 4 | Scores q=[1,0], keys [[1,0],[0,1]], Dh=2 | scores [.7071,0], softmax [.66976,.33024]; V=[2,4] -> 2.66048 |
| 5 | NLL=-ln p; p=0.8,0.5 | mean (-ln.8-ln.5)/2≈.458145; PPL≈1.581139 |
| 6 | GQA projection params no bias: 2d²+2d*Hkv*Dh | d4096,Hkv8,Dh128 -> 41,943,040; MHA Hkv32 -> 67,108,864 |
| 7 | Dense training FLOPs rough 6*N*D tokens | 7B params, 100B tokens -> 4.2e21 FLOP; excludes important terms such as long-context attention; rough estimate only |
| 8 | LoRA params rank*(din+dout) | 4096×4096 rank8 -> 65,536 vs 16,777,216 (0.390625% per matrix) |
| 9 | Preference example: beta=0.1, log-ratio margin=2 | DPO loss -log sigmoid(.2)≈.598139; margin = policy chosen−rejected logprob minus reference chosen−rejected |
| 10 | Weight memory P*bits/8 | 8B BF16≈14.901 GiB; ideal packed INT4≈3.725 GiB, metadata/other tensors excluded |
| 11 | KV bytes/token=2*L*Hkv*Dh*bytes | 32 layers,8 KV heads,128 Dh,BF16=131072 B=128 KiB; 4K positions .5 GiB, 8K 1 GiB |
| 12 | MHA/GQA/MQA KV ratio Hkv | 32/8/1 -> 2/.5/.0625 GiB at 4096 positions, same geometry |
| 13 | Blocks ceil(T/blocksize) | T=70, block=16 -> 5 blocks/80 slots; 10 unused. Common exact 70-token prefix potentially 64 full reusable tokens if resident/authorized |
| 14 | E2E≈TTFT+(N−1)*TPOT | .8s+200*.03=6.8s (201 output tokens, no tail); decode rate≈33.33 tokens/s |
| 15 | Capacity: target/(bench goodput*derate) | 12/(2.5*.8)=6 survivors; three equal AZs tolerate one -> 3*3=9 replicas |

## Additional architecture arithmetic
- Training cross-entropy stable: logsumexp(logits) − target_logit. For [2,1,0], target index0, CE=ln(1+e^-1+e^-2)≈.407606.
- Quantizing symmetric int8: s=max|w|/127, q=clamp(round(w/s),−127,127), w_hat=s*q. For weights [−1,0.3,1], s=1/127, reconstructed [−1,38/127,1] (first value −1), error on .3≈.000787. Real schemes use groups, scales, metadata, clipping and varied formats.
- 24 GiB GPU, 8B BF16 weights (~14.901 GiB), imaginary 3 GiB other reserve, 128 KiB/token cache, block16: 3122 blocks, 49,952 slots; floor(3122/256)=12 independent 4K sequences by memory only. Not a guarantee of safe concurrency.
- 8 gated FFN experts, top2; d=4096, d_ff=11008, no biases: 3*d*d_ff=135,266,304 per expert; total expert weights 1,082,130,432; active expert weights/token 270,532,608, excludes router and shared layers. All experts provisioned somewhere.
- Score matrix naive materialization: B1,H32,T4096, BF16 = 32*4096²*2 = 1 GiB for one scores tensor. FlashAttention reduces materialization, not dense quadratic arithmetic.
- Little's law: 12 req/s * mean 2.5s=30 average in flight, not max.
- 20 attempts/10s, 18 successful, 15 on SLO, 900 output tokens -> 1.8 successful req/s, 90 output tok/s, 1.5 good req/s, 75% SLO attainment over attempts.
- 99.9% target over 1M valid attempts -> 1000 allowed bad; 1% recent bad / .1%=10× burn.
- 9 replicas × hypothetical $2/hour + $4 overhead = $22/h; 3 tasks/s ×3600×.95=10,260 successful tasks/h; $22/10,260≈$0.002144/task. Not current price.
