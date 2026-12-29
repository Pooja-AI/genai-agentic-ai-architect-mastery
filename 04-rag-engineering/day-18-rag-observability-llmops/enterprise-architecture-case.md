# Enterprise observability case — Maven remediation RAG

A Java engineering platform answers build/review and approved vulnerability
questions, with independent approval for draft change. Fictional case.
Need identify model/index regression, cost increases and policy failures
without logging private documents or unauthorized evidence.

```mermaid
flowchart TD
 U[Authenticated request] --> G[Gateway / route / ACL]
 G --> C[Scoped retrieval cache]
 C --> R[Retrieve / rerank / validate]
 R --> M[Model and output verification]
 M --> A[Response / approval workflow]
 G --> T[Safe trace / metric / event instrumentation]
 C --> T
 R --> T
 M --> T
 A --> T
 T --> O[Secured telemetry collector]
 O --> H[Metrics dashboards / SLO alerts]
 O --> L[Restricted logs and sampled traces]
 M --> Q[Approved sampled evaluation]
 Q --> E[Quality trend / human calibration]
 H --> X[On-call incident / canary / rollback]
 E --> X
```

## Instrumentation contract
- Root trace ID and child span IDs; context propagation over HTTP/RPC
  and asynchronous links. Never treat trace ID as auth.
- Safe bounded labels: environment/service/version, route, cache hit,
  status category. Use stage spans, duration, model token counts, retrieval
  and tool count, safe outcome. Use opaque trace ID for correlation, not
  metric label.
- Separate protected audit: authorized operator and action digest as required,
  not raw source text. Restrict access, retention and deletion. Encrypt and
  redact before export, monitor dropped telemetry.
- Version embedding/index/source/prompt/agent config, model and judge.
  Use compatible rollout and rollback; don't store credentials.

## Dashboard
| Layer | Core panels |
|---|---|
| Service | requests, eligible good/bad, p50/p95/p99, timeouts, queue |
| Retrieval | cache hit/miss, parallel search/rerank histograms, evidence coverage |
| Model | input/output/cached tokens, TTFT, decode, model calls/errors |
| Quality | sampled fact coverage, faithfulness, sample counts, unknown answers |
| Security | authorization denied (not breach), verified scope violations, action gates |
| Cost | model/retrieval/judge spend and cost per verified successful task |

## Incident runbook: regression phase
1. Page on sustained burn and separately on any confirmed policy violation;
   contain high-risk route, deny unauthorized actions, preserve protected
   audit. Investigate evidence; scripted lab flag is not actual breach.
2. Compare baseline vs candidate same route/version/time/load. Verify
   exporter, data completeness and eligible denominators before conclusions.
3. Inspect selected slow traces: vector child time increases, hit rate falls,
   more retrieval, input length rises. p95 capped at 800ms, inspect timeouts.
4. Check index/config/cache namespace and source revisions, inspect quality
   samples and human verification. Avoid exposing raw query/tenant details.
5. Roll back compatible model/retriever/config/index as authorized, invalidate
   unsafe/stale caches, retest security and quality; monitor SLI and costs.
6. Document cause and mitigations, alert owners, follow-up eval regression,
   verify recoverability. Actual production rollback may not fix poisoning
   or disclosure; contain and remediate independently.

## AWS conceptual mapping (not deployed)
API Gateway/ECS/Lambda/Step Functions, Bedrock, OpenSearch/Knowledge Bases,
CloudWatch metrics/logs/alarms and supported tracing, ADOT/OTel Collector
to authorized backend, LangSmith or comparable governed evaluator,
versioned S3 evaluation data, KMS/IAM. Model invocation logging can
include model inputs/outputs; do NOT turn on indiscriminately, configure
retention/access/redaction, check approved data pathways. Separate
aggregate telemetry and restricted audit. No resources created.

## Production gate
Evaluate held-out quality/security plus real load at matched traffic,
measure per-slice SLO/error, alert calibration and cost. Define multiwindow
burn rates in event time with minimum counts and no-data alerts. Monitor
quality sampling, human disagreement, dropped telemetry. Shadow/canary,
rollback version, approvals and incident response. No interpreted raw model
output in monitoring control plane.
