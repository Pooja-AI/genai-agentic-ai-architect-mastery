# 70-point observability revision cheat sheet

| # | Question / concept | Revision answer |
|---:|---|---|
| 1 | What is RAG observability? | Ability to investigate internal retrieval, generation, quality and service behavior using correlated telemetry. |
| 2 | Monitoring vs observability? | Monitoring tracks predefined conditions; observability supports diagnosis of known and unknown failures. |
| 3 | What is LLMOps? | Lifecycle practices for versioning, evaluation, serving, monitoring, governance and rollback of LLM applications. |
| 4 | What are the main telemetry signals? | Metrics, logs and traces; context/baggage can correlate signals. |
| 5 | What is a metric? | Aggregated measurement such as counts or latency histograms. |
| 6 | What is a structured log? | An event record with controlled schema and correlation fields. |
| 7 | What is a trace? | Causal path of a request across operations and services. |
| 8 | What is a span? | A timed operation with IDs, parent/links, status and attributes. |
| 9 | What is trace ID vs span ID? | Trace ID correlates request; span ID identifies one operation. |
| 10 | What is context propagation? | Carry trace context across services or execution units to correlate operations. |
| 11 | Is trace context authorization? | No; use authenticated identity and current resource authorization. |
| 12 | What is OpenTelemetry? | A vendor-neutral instrumentation and telemetry collection ecosystem, not itself a database. |
| 13 | What is an OTel Collector? | Receives/processes/routes telemetry to configured backends under policy. |
| 14 | What is a counter? | Monotonically increasing count within process/reset semantics. |
| 15 | What is a gauge? | Current measured value like queue depth. |
| 16 | What is a histogram? | Distribution representation usable for aggregated quantile estimates. |
| 17 | Why avoid high-cardinality labels? | Too many unique time series create storage/cost/performance burden and may expose private identifiers. |
| 18 | What is p50 latency? | Median latency. |
| 19 | What is p95 latency? | 95th percentile of latency under a defined convention; about 95% at or below it. |
| 20 | Why not average p95 across hosts? | Quantiles are nonlinear; aggregate compatible distributions or raw observations. |
| 21 | Why not sum stage p95s? | Events may overlap and tails occur on different requests; measure root distribution. |
| 22 | What is TTFT? | Time to first token; distinguish client from provider/model call. |
| 23 | What is decode throughput? | Output tokens per decode time under clearly defined measurement. |
| 24 | What are service golden signals? | Latency, traffic, errors and saturation. |
| 25 | What is an SLI? | Measured indicator of service performance with defined numerator and denominator. |
| 26 | What is an SLO? | Target for an SLI over a defined window. |
| 27 | What is an SLA? | Service agreement/commitment, not the metric itself. |
| 28 | What is an error budget? | Allowed bad fraction/count under an SLO measurement window. |
| 29 | What is burn rate? | Observed bad ratio divided by allowed bad ratio. |
| 30 | Why use multiwindow burn alerts? | Detect sustained budget consumption and suppress transient/noisy pages. |
| 31 | What is head sampling? | Select a trace near its beginning using predetermined policy. |
| 32 | What is tail sampling? | Retain after observing completed trace, often prioritize slow/error traces. |
| 33 | Why not estimate SLO from tail sampled spans? | Selection is biased; use complete eligible counters/histograms before sampling. |
| 34 | What is a no-data alert? | Detect telemetry/evaluation absence rather than incorrectly assuming healthy service. |
| 35 | What is evaluation coverage? | Share/count of requests with valid quality labels under defined sampling. |
| 36 | Should unsampled quality equal zero? | No; unknown label should remain null and denominator reported. |
| 37 | What is faithfulness monitoring? | Estimate supported answer claims among evaluated answers; calibrate natural-language judges. |
| 38 | What is evidence completeness monitoring? | Evaluate required reference facts or complete bundles, including sampled answerable failures. |
| 39 | Why measure answer rate separately? | Conditional quality among answered can hide failures/abstentions. |
| 40 | Is a safe abstention a technical failure? | Not necessarily; depends on SLI and answerability. Track quality/disposition separately. |
| 41 | What is data drift? | Change in distribution of queries/documents/contexts; doesn't automatically prove quality degradation. |
| 42 | What is concept/quality drift? | Change in relation to task truth or measured outcomes, requires reliable labels and evaluation. |
| 43 | What is online evaluation? | Evaluate sampled production interactions with code/judges/human review under governed data use. |
| 44 | What is LangSmith? | A platform for tracing and evaluation, including online evaluators. |
| 45 | How track token cost? | Actual billable usage by model/rate plus retries, retrieval, tools, evaluator and infrastructure. |
| 46 | What is cost per successful task? | Total cost divided by independently verified successful tasks; not just answered count. |
| 47 | What is a canary rollout? | Limited exposure to candidate with monitored gates and rollback. |
| 48 | How protect telemetry? | Allowlisted attributes, redaction before export, scoped access, retention and encryption. |
| 49 | How handle approval waiting traces? | Correlate async workflow with links and separately measure human wait; revalidate on resume. |
| 50 | How diagnose a RAG incident? | Confirm telemetry/denominators, slice by version, inspect traces, evaluate evidence/security, contain and roll back safely. |
| 51 | Root span | End-to-end request wall time. |
| 52 | Critical path | Dependent steps determining completion; parallel branches may overlap. |
| 53 | Exemplar | Link representative histogram observation to trace without high-cardinality labels. |
| 54 | Queue time | Waiting before processing; track separately from service. |
| 55 | Cache hit rate | Eligible hits divided by eligible cache requests. |
| 56 | Stage histogram | Aggregate duration distribution independent of detailed trace sampling. |
| 57 | Trace retention | Bound storage and access; never conflate audit with sampled trace. |
| 58 | Quality label | Reference/human/judge score with version and scope. |
| 59 | Missingness | Unknown quality or dropped metrics reported explicitly. |
| 60 | Sample count | Display denominator and minimum volume for alerts. |
| 61 | Safety gate | Hard policy control, never averaged away by SLO. |
| 62 | Unknown answer rate | Substantive answers on known unanswerable examples; evaluate safe refusal. |
| 63 | Reference coverage | Required facts recovered relative to reference. |
| 64 | Saturation | Queue, resource usage, quotas/backpressure. |
| 65 | Model invocation logging | May include sensitive input/output; configure only with authorization. |
| 66 | Version tags | Model, prompt, index, retriever, policy, judge, deployment. |
| 67 | Canary gate | Independent quality, SLA, security and cost checks. |
| 68 | Runbook | Owner, signal, diagnosis, containment, rollback, verification. |
| 69 | Cost attribution | Separate model, search, tool, judge and infra charges. |
| 70 | Day 19 preview | Advanced system design and enterprise capstone. |
