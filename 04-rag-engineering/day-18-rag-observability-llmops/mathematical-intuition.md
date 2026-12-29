# Mathematical intuition — observability and SLOs

## 1. Percentiles and latency tails
Sorted 100 requests, 90 at 100ms, 10 at 1000ms: p50=100, p95=1000,
p99=1000. Lab uses linear interpolation at i=(n-1)*p/100; nearest-rank
may differ at boundaries. Measure eligible requests, including failures;
separate success-only latency and timeout rate; capped latency can censor.
Stage p95s cannot be summed. Parallel example lexical 40ms, vector 70ms,
retrieve parent 70ms plus orchestration; 40+70=110 is work, not wall time.

## 2. SLI and error budget
Good eligibility rate=good requests/eligible requests. 109/110=.990909.
SLO=.99 -> allowed bad ratio .01; observed bad ratio=1/110=.009091.
Burn rate=.009091/.01=.9091. Regression 72/110=.654545, bad 38/110=.345455
->34.5455x burn. At a sustained 34.55x, budget depletes much faster than
planned. Lab event-count snapshot is not sustained production time.
For 30-day window at 99.9% target, request error budget = .001*eligible
requests. If eligible=1,000,000, allowable bad=1000. Time-based budget
different: 30*24*60*.001=43.2 min. Never mix denominators.

## 3. Multi-window burn alerts
Toy short last 20 eligible, long last 100; alert if both >=5x/3x with enough
events. Example 20-event window has 2 bad =>10x at 99% SLO;
100-event window 4 bad=>4x -> triggers. If short only spikes but long
under threshold, no page on this rule; other urgent safety alerts separate.
Real alerts use event time, long/short windows, appropriate volume and
thresholds for SLO and desired time-to-detect. If burn rate B sustained for
w hours of a T-hour SLO window, fraction of budget consumed ≈B*w/T
under steady traffic. Example 12x for 1h in 30-day (720h) window uses
12/720=1.67% error budget. Traffic variation requires counts/weights.

## 4. Quality metrics and missing labels
Sample 3 answerable requests with 4 required facts each; recovered 4,2,0
(last timed out): macro fact coverage=(1+.5+0)/3=.5. Two answered have
asserted 4 and 3 claims, support 4 and 2 -> mean faithfulness
(1+2/3)/2=.8333; micro=6/7=.857. Report denominator. Unsampled labels
are null, not 0 or 1. Quality among survivors hides failed requests;
report answer rates and end-to-end task success. A claim supported by
source may still be stale or wrong.

## 5. Trace sampling and bias
1000 requests including 50 slow. Keep all slow and 10% of 950 normal
(expected 95). Retained expected 145, slow proportion 50/145=34.48%,
true slow ratio 5%. Error-biased trace sample unsuitable for population
percentiles. Use counters/histograms before sampling and head sample
for representative inspection; document inclusion rates.

## 6. Cost analysis (hypothetical)
4000 input, 500 output; $2/$8 per million: .008+.004=.012. Two searches
at $.0002 add .0004 => $.0124. Total spend $120 at 10,000 requests,
8,000 judged successful => $.015 per successful task. Real billing includes
retry/eval/cache discounts and other infra. Lab uses scripted token counts,
not tokenizer/provider. Cost per answer counts answered status only, not
correctness; to compute success cost require verified successful denominator.

## 7. Throughput and concurrency
If 600 completed requests in 30s throughput=20 RPS. Steady-state mean
latency .5s -> mean in-flight ≈10 by Little's Law. Peak traffic, queue
and limiter require distribution. Synthetic replay counts requests,
not real elapsed time or throughput measurement.

## 8. Paired regression and alert sensitivity
Compare same workload versions/slices. Lab p95 delta 800-680.7925=119.2075ms
(17.51%), fact coverage delta 67.1875%-96.09375%=-28.90625 percentage
points, cache hit change 14.55%-36.36%=-21.82pp. At p95 deadline, inspect
timeouts (24/110) and censored samples. Toy alert thresholds not universal.
Use independent traffic and judge labels, confidence intervals, seasonality
and known incident ground truth before tuning real alerts.
