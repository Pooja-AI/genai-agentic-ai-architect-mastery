# Day 19 — Assessment answer key & rubric
## A — 40 (4 each)
1 B; 2 C (3*4=12); 3 D (2 planned, 6 survivors, 3 per zone); 4 A; 5 B; 6 C (0.001*1M); 7 A; 8 D; 9 B; 10 C.
## B — 30
11. 12 calls/s (2); 14,400 input tokens/s (2); 1800 output tokens/s (2); L=12*2.5=30 (2); stable average not max, prompt mix/tails/queues differ (2).
12. (24-18)*60=360 queued (2); 360/(18-12)=60s drain (2); bounded queue rejects 300 (2), 60/6=10s (2); ignores deadlines, token weights, batching and real GPU scheduling, can violate SLO (2).
13. 9*2+4=$22/h (2); 3*3600=10,800 attempts (2); 10,260 successes (2); 22/10260=$0.002144/success (2); recent 1% / allowed 0.1% = 10× (2).
## C — 30
14. Requirements/workload/quality assumptions (2); identity/API gateway, orchestrator, retrieval ACL, model gateway/runtime (3); capacity 2 per replica, 6 survive, 3 per AZ/9 total, validate failure (3); isolate queues, warm nodes/replicas, bounded deadlines and backpressure (2); explicit tool auth+approval, durable state and reconciliation (3); traces, load/failure tests, canary/rollback (2).
15. Immediately halt candidate and unsafe actions, roll back/contain incident and reconcile any effects (3); diagnose queue/input/preemptions/blocks/cache/hardware/deployment (3); trace TTFT/TPOT, errors, goodput, quality slices and approval audit (3); estimate -1pp with rough CI [-2.82,+0.82]pp, not noninferiority at 1pp; permission violation hard stop (3); controlled same workload, one change, fix policy and rerun adversarial tests + verified canary gate, rollback trigger (3).
≥85 strong; 70–84 revisit missed topics; <70 repeat labs. Score ___/100; gaps ____.
