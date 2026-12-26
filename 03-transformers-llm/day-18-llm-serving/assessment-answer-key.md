# Day 18 — Answer key and scoring rubric
## A: 40 marks (4 each)
1 A — prompt pass creates KV and last logits.
2 B — scheduler refills across iterations.
3 C — logical to physical KV blocks.
4 D — prefill work avoided for compatible cached prefix.
5 C — 2*32*8*128*2=131072 B.
6 B — .5+50*.02=1.5s.
7 A — requests satisfying objectives per interval.
8 C — throughput versus tail latency tradeoff.
9 B — shard in-layer operations and weights.
10 D — division by zero; no inter-token gap.

## B: 30 marks
11. Blocks [2,2,4] (2), allocated 128 (2), used 98 (1), waste 30 (1), 76.5625% (2), overhead e.g. metadata/workspaces/sharing or cache eviction (2).
12. Weight 16e9/2^30=14.901 GiB (2), residual 24-3-14.901=6.099 GiB (2), 3122 blocks=49,952 positions using exact bytes (2), floor(3122/256)=12 independent 4K requests (2), overhead/allocator/context/scheduler/other traffic and real benchmark required (2). Allow small intermediate rounding if result correct.
13. 1.8 req/s (2), 90 output tokens/s (2), 1.5 good req/s (2), 75% attainment (2), 10% not completed successfully including pending; distinguish failed and censored/uncompleted (2).

## C: 30 marks
14. Workload/SLO assumptions and quality (2); runtime gateway/queue/continuous scheduling/paged KV (3); four replicas: (4-1)*1.6=4.8≥4, three fail tolerance (3*1.6 nominal, 2 remaining=3.2), real failover/load assumptions (3); long-job isolation/token budgets/cancel (2); tenant ACL/private endpoints, idempotent approved tools (2); p95 and goodput, error rate, canary and rollback/availability (3).
15. Different hypotheses: queue/prefill interference, low cache locality, block shortage (3); metrics input lengths, queue, ITL/TPOT, reused tokens/evictions, memory/blocks/preemption, error and goodput (3); controlled same model/hardware/cache state/arrival rates, change one parameter (3); chunked prefill, token admission, isolate long jobs, balance cache-aware route, scale if appropriate (4); explicit tradeoffs and roll back if goodput/p95/quality or failure worsens (2).

Overall score: ___ / 100. ≥85 strong; 70–84 revisit missed domains; <70 repeat labs and explain concepts without notes. Record specific misses in daily tracker.
