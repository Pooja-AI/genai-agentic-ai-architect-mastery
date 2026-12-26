# Day 19 — Mock assessment (100 marks)
60 minutes, target 85/100. No notes. Answer key separate.
## Section A — 10 × 4 = 40
1. Which is a control plane responsibility? A) Decode one token B) Approve and version model artifacts C) Stream live answer D) Execute authorized tool call
2. A task invokes four model calls on average, three tasks/s. Model request demand? A) 7/s B) 3/s C) 12/s D) 1.33/s
3. One replica has tested 2.5 good req/s, derate 80%, target 12 good req/s, three symmetric AZs, tolerate loss of one. Total replicas? A) 6 B) 7 C) 8 D) 9
4. Which is better as an initial autoscaling signal for queued serving work? A) Queue age/pending token work plus SLO B) Model vocabulary size C) Repository size alone D) Prompt language alone
5. A model is still loading weights. Which probe prevents regular probes from running until initialization succeeds? A) Readiness B) Startup C) Liveness D) Canary
6. 99.9% request SLO over 1M valid attempts allows how many bad events? A) 10 B) 100 C) 1000 D) 10000
7. What is RPO? A) Max acceptable durable data-loss window B) Output rate C) Mean GPU latency D) Number of replicas
8. A PR creation API times out, result unknown. Best next step? A) Retry blindly B) Ask LLM to guess C) Mark as succeeded D) Reconcile remote outcome using stable operation identity
9. What does shadow testing require for side-effecting agent tools? A) Duplicate real writes B) Read-only or simulated tools; no duplicate real side effects C) Disable auth D) Always expose prompts
10. Best optimization target for enterprise agent cost? A) Lowest input token price only B) Largest GPU C) Attributed cost per verified successful task with quality/SLO D) Max request count regardless failures

## Section B — 3 × 10 = 30
11. At 3 tasks/s, 4 expected calls/task, 1200 input and 150 output tokens per call, calculate model calls/s and separate input/output token demand. At stable mean residence 2.5s, calculate average in-flight model calls. Explain why not a concurrency cap.
12. Suppose 24 requests/s for 60s and capacity 18/s, then arrivals 12/s. Unbounded backlog after burst? Time to drain? Bounded queue limit 60, integer per-second service before capping residual: rejected requests and drain time? State why toy queue not actual vLLM latency.
13. Nine replicas costing $2/replica-hour and $4/h other cost, 3 tasks/s and 95% correct completion: calculate hourly cost, attempts/hour, successes/hour, cost/success. If recent bad events 500/50,000 with 99.9% SLO, compute burn rate.

## Section C — 2 × 15 = 30
14. Design a secure enterprise remediation agent on cloud: 12 model req/s, benchmark 2.5 good req/s per replica with 80% planning utilization, loss of one out of 3 AZs tolerated, long Maven builds plus chat. Specify architecture, replica count, request isolation/scaling, durable workflow, authorized PR creation and reliability tests. State assumptions.
15. During a canary, P95 TTFT rises, high preemption, queues grow, candidate task accuracy is 95% vs 96% baseline (1000 tasks each) and a tool approval violation occurs. Provide immediate response, diagnosis, telemetry, quality/statistical interpretation and rollback/retest design. Identify security as hard gate regardless of aggregate latency/quality.
