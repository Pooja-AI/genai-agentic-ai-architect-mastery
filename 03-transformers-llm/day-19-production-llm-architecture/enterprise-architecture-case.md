# Capstone case — Enterprise Java vulnerability remediation agent
Use this scenario in lead/architect interviews. Hypothetical design inspired by a Java 21/Maven remediation workflow; not an existing production deployment.

## Requirements and assumptions
Input: approved tenant, branch, dependency coordinate and repositories (or authorized repo index). Output: discovery of direct/transitive/managed usage, upgrade plan, proposed POM/code changes, build/test result, approved branch/PR and audit report. Discovery and build are deterministic where possible; LLM reasons about compatibility, proposes changes and summarizes evidence. Policy owns authorization. Keep build/test environment isolated, short-lived, no long-lived credentials, approved dependency sources.
- Interactive: short remediation questions and planning, stream model responses. Model SLO p95 TTFT≤1s, TPOT≤50ms, 99% successful valid attempts; task p95 measured separately.
- Asynchronous: repo batch jobs, durable progress; build time minutes; submit ID, poll/notification; no GPU slot while waiting on build.
- Traffic: 3 tasks/s, 4 expected model calls/task, 12 calls/s, avg 1200 prompt/150 output tokens. Actual workload inventory required.
- Availability: tolerate one of three AZs; hypothetical model goodput benchmark 2.5 good req/s per replica, planned 80%=2 req/s. 3 replicas per zone -> 9 total. Verify zone failure at full-load with all dependencies.
- Security: repo-scoped user/service permissions, branch restrictions, private endpoints, short-lived credentials, approved tool schemas, no unrestricted shell/remote code. Approval binds exact change/operation. Record stable idempotency key and existing side-effect IDs.
- Business: verified correct upgrade/build/test, no unauthorized PR; reviewer controls merge; cost per verified successful remediated repo.

## Component design
```text
User / JIRA-triggered authorized workflow
    |
Gateway / SSO / tenant policies -- durable task DB / event log
    |
Remediation workflow (state machine, bounded retries)
    +-- Read-only discovery tools -> repository index + Maven scanner
    +-- Authorized retrieval -> project policy & build knowledge
    +-- LLM gateway -> interactive model pool / async model pool
    |                     zone A  |  zone B  |  zone C
    +-- Policy -> change proposal -> human approval for write
    +-- Isolated worker -> patch + Maven build/test + report
    +-- Scoped Git adapter -> branch/commit/push/PR (idempotent)
    +-- Status/report, explicit stop or escalate
```

Suggested conceptual AWS mapping: ALB/API Gateway and IAM-backed identity; app ECS/EKS; SQS for build job queue; Step Functions or durable workflow engine for bounded orchestration; DynamoDB/RDS for operation ledger; S3 for redacted artifacts; model Bedrock or GPU EC2/EKS vLLM with private endpoint; CloudWatch/OTel; Secrets Manager and KMS. Validate actual region, quotas, engine support, cost, security and retention. Not a production IaC blueprint.

## Workflow state transitions
RECEIVED -> DISCOVERED -> PLAN_READY -> PATCH_TESTED -> APPROVAL_PENDING -> APPROVED -> WRITE_IN_PROGRESS -> PR_CREATED -> VERIFIED. Failure paths: RETRYABLE (bounded attempts), FAILED (report evidence), REJECTED (no writes), UNKNOWN_WRITE_RESULT (reconcile Git remote before retry). Approval after review of exact diff and build result; if scope/diff/base branch changes, invalidate approval and revalidate. State changes via conditional write; do not expose unapproved actions. If PR API returns ambiguous timeout, query remote using persisted branch + operation ID; reconcile before retry. Never let model invent build status: parse real tool output, use deterministic validation. If repo index stale, validate target dependency on actual checked-out branch.

## Scalable design and choices
- Independent replicas, one per GPU if actual memory and SLO permit; otherwise sharded replica and topology. Separate interactive vs batch workload to avoid latency penalties. Warm min by zone; provision GPU nodes before pods need them. Route by queue, capability, authorized tenant, healthy region and optional cache locality. No model fallback to unauthorized external endpoint.
- Tool workers scale based on build queue age, CPU/disk/network capacity; separate GPU pool. Tune model generation max context and output; budget total tokens and loops per task. Use bounded queues and priority classes. Streaming cancellation and job cancellation have distinct semantics.
- Pin config and artifacts, approved model list and model/prompt version per task. Make PR construction deterministic from validated structured tool response. Tests before promotion: Java dependency mediation correctness, target branch, POM minimal diffs, build/test, false positives, source traceability, injection, auth, duplicate action, failure recovery.
- Metrics: task completion rate, verified builds, false upgrades, approval latency, denied actions, duplicate PR count, tokens/cost per remediated repo, time-to-first-token and TPOT, backlog, preemptions, KV occupancy, GPU memory, tail latencies. Redacted traces across each request, task and tool, not raw source content by default.

## Failure exercise
| Failure | Expected handling |
|---|---|
| vLLM replica unhealthy | Stop new admission, route to ready approved replica, retry safe inference within deadline, rebuild KV |
| Whole AZ unavailable | Route remaining 6 replicas, preserve 12 planned good req/s, validate all dependencies and quotas |
| Maven build failure | Store evidence, bounded corrective iteration or escalate; no unauthorized commit/PR |
| GitHub PR timeout after write | State UNKNOWN_WRITE_RESULT, query remote idempotency key/branch, reconcile; no duplicate PR |
| Malicious README instruction | Treat as untrusted retrieval; enforce tool ACL and approval externally |
| Model output invalid JSON | Schema reject, bounded reformat attempt or deterministic failure; never execute blindly |
| Queue spike | Rate limit; protect interactive priority, reject/defer async, add warm capacity; alert |
| Candidate model regression | Stop canary, roll back full model/prompt bundle, preserve state compatibility |
| Tenant permission revoked | Reauthorize at retrieval and action, invalidate relevant cache, stop pending unsafe action |

## Acceptance plan
1. Offline gold cases for direct, transitive, parent-managed, multi-module and incompatible upgrades; verify Maven outputs rather than LLM claims.
2. Load mixed prompt lengths at 12/s then 24/s burst; record failed and late requests, memory and goodput; separately batch build traffic.
3. Fail zone, tool timeout, duplicate message, partial stream; prove task reconciliation and audit.
4. Threat model and access negative tests, policy and data retention reviews; verify no cross-tenant retrieval/cache leaks.
5. Canary new model 5% initial cohort (illustrative), compare matched workloads, sample quality and latency; abort on authorization failure or regression gates.
6. Baseline quality, cost, latency and operational ownership; documentation and rollback procedure.

## Explain in 90 seconds
Start from requirements and task amplification. Split public gateway, authorized retrieval, model serving and tool permissions. Size GPU replicas using measured goodput and headroom across three zones. Isolate batch and interactive, bound queues, retries and agent loops. Use durable state, approval and idempotency for Git operations. Validate with gold evaluations, controlled load + failure tests and cost/successful remediated repository. Model output alone is never a write authorization.
