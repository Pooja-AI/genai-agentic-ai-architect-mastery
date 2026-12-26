# Day 19 — Mathematics: capacity, resilience, queueing, SLO and economics
All figures are hypothetical, not cloud pricing or benchmark measurements. Use workload-specific profiling and verify production limits.

## 1. Traffic amplification
3 user tasks/s × 4 expected model calls/task (including representative retry amplification) = 12 model requests/s. Average 1200 prompt tokens and 150 output tokens/call -> 14,400 input tokens/s and 1,800 output tokens/s. Peak and burst distributions matter beyond means. Do not sum token rates as identical GPU-equivalent load. If 4 independent calls, one call fails, retries may amplify; budget per task, avoid indefinite cycles.

## 2. Goodput-based replica sizing + zone failure
Benchmark one replica with representative prompt mix: 2.5 SLO-good requests/s sustainable, with required success/error levels. Treat requested target 12 good requests/s conservatively as 12 offered req/s with goodput capacity sufficient. Headroom target 80% of benchmark goodput -> 2.0 planned good requests/s/replica. Required surviving replicas = ceil(12/2)=6. For equal distribution across 3 AZs and loss of one AZ, 2 AZs must provide those 6: ceil(6/2)=3 replicas per AZ -> 9 total. Healthy planned capacity=18 req/s; degraded=12. Baseline recommendation only if independent replicas, equivalent hardware and traffic/routing, all other dependencies withstand failure. Headroom is a planning derate, not measured GPU utilization. N+1 replica loss is different: 7 replicas spread appropriately would survive one replica loss, not one full AZ; 9 is symmetric zone-loss design. If each replica uses TP=2 GPUs and PP=1, total 18 GPUs. If no AZ loss requirement, 6 planned replicas under same assumptions.

## 3. Little's law and basic queueing
Stable stationary long-run averages L=λW; at 12 requests/s and mean residence 2.5s -> 30 average in-flight requests (including queue). Not a concurrency cap or tail-latency prediction.
For a simplified M/M/1 queue (Poisson arrivals, exponential service, serial FCFS server), λ=1.8 req/s, μ=2.5 req/s; ρ=0.72, E[W]=1/(μ-λ)=1.4286s, E[Wq]=λ/(μ(μ-λ))=1.0286s. If λ=2.4, W=10s, illustrating rising queue delays near saturation. λ≥μ unstable, no steady finite mean. Real LLM schedulers continuously batch variable work across devices and violate assumptions; use queueing *intuition*, measure percentiles. Do not use this formula as a vLLM latency estimator.

## 4. Autoscaling queue backlog
A burst at 24 requests/s for 60s and available service 18 requests/s creates (24-18)*60=360 queued requests if all accepted and no timeout. Afterwards at 12 requests/s and capacity 18, drainage rate 6/s, so 60 seconds to drain. A queue of 360 is not acceptable for a 1s TTFT target; warm capacity, admission deadlines and shedding needed. Discrete lab illustrates bounded queue of 60 accepts 60 backlog and rejects 300 over burst; at steady load drains 10s. Rates assumed equal-work integer requests, no cancellation; production token-aware admission and actual deadlines needed.

## 5. Error budgets and availability
99.9% success SLO over 30 days and 1,000,000 eligible attempts -> 0.001 * 1,000,000 = 1000 bad attempts. Recent 500/50,000 = 1% bad, burn rate 0.01/0.001=10. If time-based SLO 99.9% over 30 days, budget 0.001*30*24*60=43.2 minutes; request-based SLO is different. For independent serial components 99.99%, 99.9%, 99.95%, availability product ≈99.840065%. This is illustrative only, not end-to-end latency or actual correlated availability. Two independent redundant 99% replicas, either sufficient at load: 1-(.01)^2=99.99%. Capacity loss, shared DB/network, region outage invalidate naive model.

## 6. Cost per successful task
Hypothetical $2 per GPU replica hour. Nine single-GPU replicas -> $18/hour inference infra; if 3 tasks/s × 3600s=10,800 attempts/hour, 95% actual successfully completed tasks=10,260. $18/10260≈$0.001754/task, infrastructure only. Add $4/h retrieval/CPU/monitoring and other costs -> 22/10260≈$0.002144/task. This is not a market quote; if 2 GPUs per replica, unit cost must reflect both.
Managed API practice: 1200 input and 150 output tokens/call, 4 calls/task, hypothetical input $0.50/M and output $2/M. Model cost/task attempt (4800*.5+600*2)/1e6=$0.0036, /0.95=$0.003789 per successful task (if every attempt consumes averages). Include actual retries, cache billing, tools and platform costs. Break-even under constant fixed $22/h and equal quality/scope ignoring per-task differences: $22 / $0.0036=6111.1 attempts/h ≈1.70 tasks/s; not a purchasing recommendation or actual cost comparison.

## 7. Canary and quality
Baseline: 1000 tasks, 960 verified successes, 96%; candidate: 1000 tasks 950 successes, 95%; difference -1 percentage point, not -1% relative. Simple independent binomial approximate standard error sqrt(p0(1-p0)/n0+p1(1-p1)/n1) ≈0.00927 (0.927 pp); 95% difference interval ≈[-2.82,+0.82] pp. Insufficient to establish candidate non-inferiority at margin 1 pp. A serious permission failure triggers stop regardless of statistical sample size; compare curated and live slices, calibrate human review, paired data requires paired method. A passing rate is not proof of zero risk.

## 8. Workflow latency
Three sequential calls each mean 0.6s TTFT plus 100 output tokens at 0.03s/token gap, two independent tools of 1s and 2s:
model time 3*(0.6+99*.03)=10.71s; serial tools +3=13.71s. If tool calls can run safely in parallel, critical path adds max(1,2)=2 -> 12.71s. This is deterministic example, not p95 arithmetic; queue, validation, overlap and retries matter. Parallelizing actions requires independent permissions/state and correct dependency DAG.
