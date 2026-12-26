# Final assessment answer key and scoring rubric (100)
## A — answer 1 mark each
1 B | 2 A | 3 C | 4 D | 5 A | 6 C | 7 B | 8 D | 9 A | 10 C
11 B | 12 D | 13 A | 14 C | 15 B | 16 A | 17 D | 18 B | 19 C | 20 A
21 D | 22 B | 23 C | 24 A | 25 D | 26 B | 27 C | 28 A | 29 D | 30 B
Review incorrect questions by domain: 1–4 foundations; 5–11 attention/architectures; 12–17 training; 18–21 inference; 22–28 efficiency/serving; 29–30 architecture.
## B — 5 marks each
31. 131,072,000 params (1); Dh128 (1), group4 (1); Q[1,32,4,128], K/V[1,8,4,128] (1); scores[1,32,4,4] (1).
32. [.707107,0] (1); exp normalize (1); [.66976,.33024] (1); 2*.66976+4*.33024≈2.66048 (1); per query weighted keys form distribution (1).
33. CE≈.458145 (1), PPL≈1.581139 (1); r(4096+4096)=65,536 (1), percent 0.390625% (1); denominator/tokenization and corpus comparability (1).
34. softmax≈[.643914,.236883,.087144,.032059] (1); first two reach .880797≥.8, first alone<.8 (1); normalized [.731059,.268941,0,0] (1); k=1 selects first exclusively (1); no learned parameter changes (1).
35. 2*32*8*128*2=131,072 B=128 KiB (1); .5 GiB (1); MHA2 GiB (1), MQA.0625 GiB (1); ceil(70/16)=5 blocks/80 slots, 10 unused (1).
36. 16e9/2^30≈14.90116 GiB (1); residual≈6.09884 GiB (1); block capacity 3122, slots 49,952 (1); 12 unshared 4K contexts (1); actual overhead, scheduler, prompt/output distribution, SLO, sharing and profiling (1). Exact bytes preferred.
37. .8+200*.03=6.8s and ~33.333 tok/s (2); 1.8 req/s (1); 90 output tok/s (1); 1.5 good req/s and 75% over attempts (1).
38. 12 calls/s (1); planned2/replica and 6 survivors (1); 3/zone, total9 (1); 1000 bad (1); 10× burn (1).
## C — 15 each
39. Requirements, model choice, quality and RAG vs tuning (3); architecture and gateway/private runtime (2); prefill/decode, cache, batching and long-job separation (2); capacity 9 replicas, warm zones, caveat (2); ACL, schema, approval bound to change, durable idempotency/reconcile (3); latency/goodput/task success and cost, canary/failover tests (3).
40. Contain tenant concern and stop unsafe candidate/tool operations, rollback pinned bundle, incident audit (3); trace queue/prefill/ITL, tokens, KV blocks/preemption, errors and goodput (3); distinct Flash kernel, GQA architecture, paging cache placement, quant precision (3); controlled benchmark with same workload, chunk/admission/partition/scale, cache cold/warm and quality/security tests (3); release/rollback gates, failure/capacity validation and success criteria measured not assumed (3).

## Score card
A ___/30, B ___/40, C ___/30, Total ___/100.
90+ strong interview foundation; 85–89 ready for deeper mock practice; 70–84 remediate weak areas; below 70 repeat specific days/labs. Never treat score as a guarantee of hiring; independent policy/authorization gaps must be fixed regardless of aggregate score.
