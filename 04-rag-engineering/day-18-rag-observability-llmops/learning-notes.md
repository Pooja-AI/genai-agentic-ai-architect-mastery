# Day 18 — RAG observability, monitoring and LLMOps

## 1. Monitoring vs observability
Monitoring measures known signals and detects defined conditions (e.g. p95
latency > threshold). Observability uses system outputs to understand internal
behavior and investigate unknown failures. A RAG application is distributed
and partly probabilistic: an answer can look good while retrieval, grounding
or security fails. Combine system health, AI quality and cost. LLMOps applies
versioned data/models/prompts, evaluation, deployment, telemetry, operations
and governance throughout a generative AI lifecycle.

## 2. The three core telemetry signals
| Signal | Purpose | RAG example |
|---|---|---|
| Metrics | aggregated measurements | request count, latency histogram, token usage |
| Logs | structured events | request outcome, safe error code, policy decision |
| Traces | causal spans across services | auth -> retrieve -> rerank -> generate -> validate |
OpenTelemetry (OTel) provides vendor-neutral APIs/SDKs, context propagation,
collection and exporters. It is not a monitoring database by itself. A
trace has a trace ID, spans have span IDs, parent links, timestamps, status,
attributes and optional events/links. Context propagation carries correlation
across service boundaries and async tasks. Use standard propagation (e.g.
W3C trace context) via supported SDKs; do not place credentials/tenant secrets
in baggage. A trace ID is correlation, not authorization.

## 3. Spans and critical path
Create request/root span, auth/route/cache spans; retrieval parent with
parallel lexical and vector children; rerank/pack; model invocation;
output validation. Agentic loops add attempt index, status, tool type,
approval wait (separate async trace/link), retries and budgets. Graph RAG
can record bounded hop count, expanded edges, source revision and status
without confidential paths. Measure end-to-end latency from root; child
durations can overlap. Do not sum all spans or stage p95s. Critical path
depends on actual dependencies, queue, timing and retries. In lab lexical
and vector spans overlap and retrieve parent = max(child durations).
Support root end time, orphan/cycle/interval checks in offline model.
Real asynchronous spans may legitimately outlive parents; model only assumes
synchronous enclosed children. Real traces use monotonic duration and
appropriate timestamps/clock-skew handling, not a virtual timeline.

## 4. Metric types and useful dimensions
Counters monotonically increase (handle process restart/reset), e.g. requests,
error counts, input/output tokens. Gauges represent current state (queue,
in-flight requests, memory). Histograms record distributions into buckets
or another aggregatable representation; estimate p95 and p99 from observations.
Use consistent bucket boundaries for aggregation; don't average per-instance
percentiles. Histograms are approximations, select buckets near SLO limits.
Expose dimensions with bounded cardinality: environment, service, model family/
deployment version, route, error category, cache status. Keep trace IDs in
traces/logs or exemplars rather than as metric labels. Don't use raw prompt,
document ID, personal identifiers or tenant ID as unrestricted dimensions.
Use scoped security audit where identity required; aggregate metrics need not
carry identity. Use rate and count over explicit windows and denominators.

## 5. RAG golden signals and quality signals
- Latency: p50/p95/p99 end-to-end; stage histograms; model TTFT; tokens/sec.
- Traffic: request rate and route mix, model calls, cache hit/miss, tools.
- Errors: technical error, timeout, dependency failure; safe refusal separate.
- Saturation: queue, CPU/GPU, concurrency, memory, rate-limit quotas.
- Retrieval: candidate/selected counts, relevant recall on annotated tests,
  evidence completeness, source revision freshness, cache hit rate.
- Generation: supported claim faithfulness, reference fact coverage, answer
  correctness/relevancy, citation coverage, abstention/disposition and drift.
- Security: authorization denial vs unauthorized emission, unsafe action,
  prompt-injection signal (not proof), stale source or citation rejected.
- Cost: actual provider input/output/cached tokens, retries, tools, index,
  eval spend, total cost per successfully grounded answer.
Separate availability from policy and answer quality. A correct abstention
can satisfy service availability; a fluent wrong answer may be fast but fail
quality; a scope violation must not be averaged away.

## 6. TTFT vs total latency
Client TTFT includes ingress/auth/queue/retrieve/prefill/network before first
delivered token. Provider/model TTFT measured from model call to first token
is different. Generation rate=output tokens/decode seconds defined consistently;
total response includes all steps incl validation. If validation must occur
before release, don't stream unverified consequential content. In lab
model_ttft_ms is hypothetical prefill time relative to generate start,
not client TTFT. No actual model or measured durations.

## 7. SLI, SLO, SLA and error budget
SLI measurable indicator. SLO target over measurement window (e.g. 99%
eligible completed responses within 750ms). SLA contractual commitment.
Define eligible requests, good/bad outcomes, latency threshold, exclusions,
time window, sampling, units. Lab eligible=authorized requests. Good =
answered or safe abstain within 750ms; blocked denied excluded and counted
separately. Technical errors/timeouts and too-slow eligible responses bad.
This service SLI deliberately doesn't assess factual truth; quality & policy
are separate. Error budget=1-target. Burn rate=observed bad fraction /
allowed bad fraction; burn rate 1 consumes budget at planned rate, higher
depletes faster if sustained. Multiple windows and min traffic avoid noise.
Production use event-time windows and aggregate counts, not average ratios;
choose notification severity, suppression, owners, runbooks. Lab toy last
20/100 eligible event-count windows and thresholds 5x/3x, not real alerting
deployment. Policy violation alarm independent of SLO.

## 8. Trace sampling vs metric coverage
Head sampling selects at start; tail sampling decides after seeing completed
trace (e.g. retain errors/slow). Random trace sample for ordinary flows plus
retain anomalous traces concentrates debugging context. Tail sample is
biased toward failure; never compute population SLI from it. Capture
aggregate metrics/counters before trace sampling, handle dropped telemetry,
queue/backpressure, collector outages and explicit missing-data alerts.
Keep complete trace correlation for retained spans; load balance by trace ID
or appropriate collector architecture. Budget storage, retention and
sampling; protect even sampled data.
Our toy keep_trace uses deterministic hash normal sampling ~10% plus slow,
error, timeout and policy indicators. Baseline retained 7 traces, regression
45, rollback 13 out of 120 each; hash IDs differ by phase. Metrics use all
eligible events, not sampled traces. No SDK or real collector.

## 9. Evaluation in production
Use offline held-out golden sets (Day 15) and controlled shadow/canary
comparison. Online sampled evaluators detect unsupported claims, relevance,
citation anomalies, unsafe disposition and drift; use code checks and
human-calibrated judge. Real answer correctness/recall need reliable reference
or human evaluation, not automatic confidence. Judge version/rubric, sampling
propensity, per-route denominators and human disagreement matter. Preserve
unknown labels as null, not zero or perfect. Track both answer rate and quality
among answered (avoid survivor selection bias); completeness across sampled
answerable requests includes 0 when answer is not produced. Estimate precision/
uncertainty for representative sampling, monitor sample counts and missing
evaluations. Flag unknown answerability and handle separately. Avoid feedback
bias (users responding may not be representative). LangSmith online
evaluators provide code/model-judge evaluation on production traces; reference-
less signals differ from golden ground truth. This lab uses scripted synthetic
claims/answerability and seeded per-request quality selection, not a judge.

## 10. Drift, versions and rollout
Monitor changes in query mix, language, route, input length, retrieval result
density, source freshness, document schema, model/provider and policy. Data
drift doesn't always cause quality degradation; confirm with held-out and
human-labeled evidence. Compare baseline, candidate and rollback with
matched segments and version tags. A/B or canary needs representative
allocation, correct user isolation and observation window; account for delayed
labels and sampling uncertainty. Use offline regression gates first, then
shadow/canary and rollback on thresholds. Preserve index, prompt, model,
retriever, policy and judge versions; rollback compatible components together.
Don't equate rollback of one config with guaranteed recovery of all incidents.

## 11. Cost and FinOps
Track input/output/cached tokens, model calls/retries, embedding and rerank,
tool calls, index/storage, eval cost, network and operational costs.
Separate user-serving and evaluator spend. Use actual billable usage and
contract pricing, reconcile invoices; caches and discounts may be model-
specific. Cheap wrong answers are not success. Cost per answer ≠ cost per
successful grounded task. Lab cost is illustrative: $2/$8 per million
synthetic input/output tokens plus $.0002 per backend call; includes
partial input charge on timeout, not real provider model. Track spend
per route/deployment and alert unexpected usage. Budgets/caps must not
override security. No actual price or measured usage.

## 12. Experiment — 360 synthetic requests
120 requests per phase, same scripted workload type and random seed per
request across phases. 110 authorized, 10 blocked each. Regression injects
250ms vector latency into misses, fewer cache hits, extra 250 input tokens,
simulated incomplete/unsupported claims and one policy flag. Rollback uses
baseline assumptions (not real rollback). Two parallel search spans (lexical,
vector) on miss; root deadline 800ms. Simulated data generated deterministically.
| Metric | Baseline | Regression | Rollback |
|---|---:|---:|---:|
| p50 end-to-end ms | 431.84 | 719.23 | 431.84 |
| p95 end-to-end ms | 680.79 | 800.00 | 680.79 |
| p99 end-to-end ms | 697.64 | 800.00 | 697.64 |
| Service SLI good | 109/110 | 72/110 | 109/110 |
| Technical failure rate | 0.91% | 21.82% | 0.91% |
| Cache hits | 36.36% | 14.55% | 36.36% |
| Sampled required fact coverage | 96.09% | 67.19% | 96.09% |
| Sampled faithfulness | 100% | 75.33% | 100% |
| Mean modeled cost/request | .0017412 | .00223238 | .0017412 |
| Scripted policy violations | 0 | 1 | 0 |
Quality sample 34 eligible including 32 answerable each, faithfulness
31/25/31 answered claim-bearing samples. Fact coverage includes answerable
failures as zero; faithfulness only sample answered, supported/actual claims.
All request answerability known by authored scenario, not in real systems.
Regression triggers five alert conditions: burn high, fact coverage low,
faithfulness low, policy violation, unsafe unknown answers. Only synthetic
operational and quality signals; no actual deployment, judge, leak or SLA.
Code calculations execute and tests validate schema, denominators, trace
tree, sampling, alerts. Note p95 at deadline is censoring; inspect timeout
rate, don't treat capped duration as genuine successful latency.

## 13. Observability architecture and security
Instrument at app boundaries; OTel SDKs propagate traces, metrics and logs
through secured collector/exporter to authorized backends. Use local/edge
redaction and allowlisted attributes before exporting. Logs contain no raw
prompts, retrieved text, output or credentials by default. Strong access
control, encryption, retention, deletion, regional/vendor review, controlled
debug sampling with approval. Avoid high cardinality or PII in metric labels
or baggage. Never permit user-supplied trace IDs to authorize access.
Monitor exporter failures; security audit may need separate durable
append-only protected store. Avoid trace sampling accidentally losing
required audit records. OTel GenAI semantic conventions evolve; pin SDK
and schema versions and verify backend support rather than inventing attrs.
LangSmith, CloudWatch, Jaeger, Grafana, Prometheus are alternatives/
complements depending on trace/metric backend and governance. No service
configured in this lab.

## References
- OpenTelemetry signals: https://opentelemetry.io/docs/concepts/signals/
- OTel traces: https://opentelemetry.io/docs/concepts/signals/traces/
- OTel context propagation: https://opentelemetry.io/docs/concepts/context-propagation/
- Google SRE Workbook: https://sre.google/workbook/alerting-on-slos/
- LangSmith evaluation types: https://docs.langchain.com/langsmith/evaluation-types
- Amazon CloudWatch model invocations: https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/model-invocations.html
