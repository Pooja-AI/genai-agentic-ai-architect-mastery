# Mathematical intuition and worked examples

## 1. Facet coverage
Let F be required facets, E selected scoped evidence, and C(E) the set whose
required anchors and qualifiers are present.
\[
\operatorname{coverage}(E,F)=\frac{|F\cap C(E)|}{|F|}
\]
For {verify, PR}, a build bundle alone gives 1/2=0.5; both give 1.
Direct/no-retrieval routes are excluded from this metric. In the lab the
gate requires coverage 1 for known requests. In production, coverage is
not entailment, truth, or authorization; these are independent checks.

## 2. Bounded retries
Assume each try independently succeeds with probability p, up to n attempts,
stopping on first success. Failure of all n tries is (1-p)^n, so
\[
P(\text{success by }n)=1-(1-p)^n
\]
\[
E[N]=\sum_{i=0}^{n-1}(1-p)^i
=\begin{cases}(1-(1-p)^n)/p & p>0\\ n & p=0\end{cases}
\]
At p=0.6, n=3: success .936, expected calls 1+.4+.16=1.56.
With p=0, success=0, all attempts run; p=1 implies exactly one call.
Real retries are correlated, especially identical searches. Better estimate
conditional success p_i for each attempt; success = 1 - product(1-p_i).
Expected calls = 1 + (1-p_1) + (1-p_1)(1-p_2) + ... .
Those p_i must be conditional on prior failure. Estimate empirically.

## 3. Routing cost
Hypothetical 1,000 requests/day: 20% direct at 0 searches, 60% simple at 1,
20% complex at 3. E[N]=.2*0+.6*1+.2*3=1.2 searches/request, 1,200 total.
With $0.002/search illustrative internal cost, $2.40/day, excluding all model,
network, storage and labor costs. Uniform 3-call policy costs $6.00.
Routing is valuable only if quality and SLA are comparable.

## 4. Context packing
Selected bundles have costs w_i, required-facet sets F_i and relevancy r_i.
A constrained objective is maximize covered facets (then evidence score)
subject to sum(w_i) <= B, allowlist and complete qualifier constraints.
This resembles budgeted maximum coverage/knapsack; greedy may be suboptimal.
For two bundles costing 30 and 36 words, cap 90 permits both (66 <= 90),
but cap 50 forces partial coverage and abstention. Real counts must include
system/user messages, citations, tool schema, output reserve and tokenizer.

## 5. Tail latency and concurrency
Sequential stages add actual durations on each request:
T = T_plan + sum(T_search + T_eval) + T_synth. Two independent searches can
run concurrently, so critical path is approximately max(T1,T2) plus join
overhead. But load, quotas and contention matter. Do not add or average
stage p95s to assert end-to-end p95; measure the full distribution.
Keep an absolute deadline, propagate remaining time to each tool, cancel
unneeded tasks, and reserve synthesis/response time.

## 6. Thresholds and selective prediction
If the judge estimates calibrated probability q of sufficient evidence,
accept when q >= tau and hard constraints pass. If false acceptance costs
C_bad and a safe refusal costs C_refuse, a simple expected-loss decision
accepts when (1-q)*C_bad <= C_refuse (assuming correct answers cost zero).
Hypothetical C_bad=100, C_refuse=10 -> q >= .90. Calibration and costs are
domain-dependent. Plot coverage (fraction answered) versus error among
answered; high-risk false approvals require separate deterministic checks.

## 7. Benchmark calculation
Fixed: 8/12 = 66.67% complete; adaptive: 12/12 = 100%;
absolute improvement = 33.33 percentage points. Mean calls 12/12=1 vs
16/12=1.333, 33.33% higher calls. Coverage fixed = (8*1 + 4*.5)/12 = .8333.
This small constructed dataset has no statistical generalization claim.
