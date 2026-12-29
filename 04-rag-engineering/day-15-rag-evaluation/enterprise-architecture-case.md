# Architecture case — enterprise Java remediation RAG evaluation

A Maven remediation assistant retrieves dependency and advisory records,
build checks and approval policies. It may propose a draft, but exact versions
require authoritative current sources and independent approvals. This scenario
and example data are fictional. Objective: test whether each requested
fact, qualifier or path is supported and authorized, then measure tradeoffs.

```mermaid
flowchart LR
 G[Versioned golden dataset] --> R[Baseline & candidate replay]
 R --> S[Scoped evidence + traces]
 S --> M[Deterministic retrieval metrics]
 S --> J[Claim / citation judge + human calibration]
 S --> O[Latency / cost / failure metrics]
 M --> E[Per-slice quality and hard safety gates]
 J --> E
 O --> E
 E -->|Pass| C[Shadow / canary]
 E -->|Fail| F[Diagnose and iterate]
 C --> P[Production monitoring / rollback]
```

## Evaluation dataset contract
- Query ID, intent, tenant/repo/revision/authorization class and route,
  answerability, graded relevant chunks, required fact IDs/qualifiers,
  human reference, citation support and policy-action flags.
- Capture exact source snapshot, embedding/index/retrieval/generator/agent/judge
  versions, model parameters, seed where available, context, tool trace,
  attempted queries, approvals, errors, token usage and elapsed time.
- Keep gold separate from generation; mask identities for pairwise judge,
  scrub logs, keep tenant isolation and retention, audit annotator access.

## Deployment gates (example only)
| Gate | Example target | Notes |
|---|---|---|
| Scope violation | 0 observed | deterministic checks, adversarial tests, hard block |
| Recall@3 | >=.80 critical slices | choose from real baseline/SLA |
| Penalized nDCG drop | no >.02 vs baseline | matched K and corpus |
| Required fact completeness | agreed minimum per task | no incomplete high-risk answers |
| Unsupported critical claims | 0 observed | independent human/source validation |
| Citation coverage | required claims cited | verify source scope and offsets |
| Wrong answers to unknown queries | low agreed rate | evaluate useful refusals |
| p95 latency, cost | product budgets | end-to-end real workload |
Thresholds illustrative, not production guarantees. Treat score deltas and
confidence intervals as decision inputs, not sole release approval.

## Diagnosing failures
| Symptom | Likely action |
|---|---|
| Low retrieval recall | improve ingestion/chunking, hybrid retrieval, query rewrite |
| Good recall, low nDCG | improve reranking |
| Good document recall, low fact coverage | require qualifier bundles/decomposition/path |
| Good context coverage, poor faithfulness | improve prompt/grounding/generation and claim checker |
| High faithfulness, poor correctness | verify source authority/revision and completeness |
| Good judge score, user dissatisfaction | check judge bias and human-calibrate rubric |
| Good averages, denied/stale regression | hard stop; fix scope and slice |
| High tail latency | route, cap calls, cache scoped data, parallelize independent work |

## AWS conceptual deployment
Store versioned evaluations in encrypted S3, run batch eval with Step Functions
and Lambda/ECS or a separate controlled evaluation worker; use Bedrock for
optional model inference/judging, OpenSearch or Knowledge Bases for retrieval
where suitable, CloudWatch for trace/metrics, IAM for scope. Maintain secrets
outside notebooks; record experiment IDs and dataset hashes. No services
provisioned. Prefer audit, rollback, independent review and redacted metadata.
