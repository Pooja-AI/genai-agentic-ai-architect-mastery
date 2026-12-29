# 70-point security revision cheat sheet

| # | Question / concept | Revision answer |
|---:|---|---|
| 1 | What differentiates production RAG from a prototype? | Security, governance, freshness, resilience, observability, measured quality/cost and controlled lifecycle. |
| 2 | What are important trust boundaries in RAG? | Identity, ingestion, retrieval/index, context, model output, tools, cache, approval and telemetry. |
| 3 | What is authentication? | Verifying who the caller or service is. |
| 4 | What is authorization? | Determining whether that authenticated caller may perform a specific action on a resource. |
| 5 | What is RBAC? | Role-based access control; permissions derived from roles. |
| 6 | What is ABAC? | Attribute-based access control; decisions use attributes of actor, resource, action and environment. |
| 7 | What is an ACL? | Resource-specific allow/deny permissions, evaluated with policy and inheritance. |
| 8 | What does deny-by-default mean? | No access unless an applicable trusted policy grants it. |
| 9 | What is least privilege? | Assign only permissions required for a task, for minimal scope and time. |
| 10 | Why is prompt-provided identity untrusted? | Text can claim any identity; verified identity middleware must establish caller context. |
| 11 | How enforce multi-tenant RAG? | Trusted scope, appropriate index/DB isolation, prefilter, per-source recheck, cache/citation/tool checks. |
| 12 | Separate index vs shared index? | Separate provides stronger isolation at operational cost; shared requires carefully verified partitioning and filtering. |
| 13 | Why not rely on postfilter alone? | Unauthorized data may already reach ranking/model/tool stages; filtering can also starve valid results. |
| 14 | Can embeddings contain sensitive information? | Yes; protect embeddings and derived indexes with appropriate scope and retention. |
| 15 | What is direct prompt injection? | Untrusted user input attempting to change model behavior outside intended task. |
| 16 | What is indirect prompt injection? | Untrusted retrieved content or tool output influencing model behavior. |
| 17 | Does RAG eliminate prompt injection? | No; it creates retrieved-content trust boundaries and additional risks. |
| 18 | Can guardrails substitute for access control? | No; use independent resource authorization and narrow tools. |
| 19 | What is retrieval poisoning? | Untrusted or incorrect information contaminates searchable evidence. |
| 20 | How verify source integrity? | Protected manifest/digest, authenticated source provenance, review and revision validation. |
| 21 | Is SHA-256 a digital signature? | No; digest binds content but authentication/signature requires additional trusted mechanism. |
| 22 | How manage stale source and permission revocation? | Versioned indexes, invalidate derived data/cache, current ACL checks and revalidate on resume. |
| 23 | What should be included in evidence provenance? | Source ID, revision, exact span/offset, owner/approval and trusted integrity information. |
| 24 | Why validate citations separately? | A fluent answer may cite unsupported, inaccessible or obsolete evidence. |
| 25 | What is a structured model proposal? | Typed data from model, parsed/validated outside model before use. |
| 26 | What is improper output handling? | Consuming model output unsafely, e.g. interpreting untrusted text as executable operations. |
| 27 | What is excessive agency? | Giving an agent more functions, privileges or autonomy than necessary. |
| 28 | What is a tool allowlist? | Server-defined permitted tools and typed parameters; not a user-editable set. |
| 29 | How separate read and write tools? | Different service roles and policy, narrow worker, independent approval for consequential changes. |
| 30 | What should human approval bind to? | Exact action, target, parameters/diff, identity, evidence, revision, policy, expiry and request ID. |
| 31 | What is separation of duties? | Independent approver or operator distinct from requester for high-risk actions. |
| 32 | What is TOCTOU? | Time-of-check/time-of-use gap; validate unchanged scope, evidence and approval at execution. |
| 33 | What is idempotency? | A repeated logical operation does not create repeated intended side effects. |
| 34 | Does checkpointing imply exactly-once delivery? | No; durable idempotency and reconciliation are separately needed. |
| 35 | What are cache security controls? | Current scope, key version, TTL, invalidation, encrypted access and recheck. |
| 36 | What is DLP? | Data loss prevention controls for discovering and safeguarding sensitive data. |
| 37 | What is data minimization? | Collect, process, log and retain only necessary information under policy. |
| 38 | Does encryption replace document ACL? | No; encryption protects data but does not decide document access. |
| 39 | What is a circuit breaker? | Stop or limit calls to an unhealthy dependency, recover after safe checks. |
| 40 | What is a bulkhead? | Isolate resource pools to prevent one workload exhausting others. |
| 41 | Which failures can be retried? | Eligible transient errors within budget; not denial or invalid inputs. |
| 42 | What is a deadline budget? | Absolute request time limit propagated to tools, with bounded work/cancellation. |
| 43 | What are RTO and RPO? | Target recovery time and maximum acceptable recovery data age/loss. |
| 44 | What is an availability SLO? | A defined service success objective over a specified measurement window. |
| 45 | What are audit logs vs telemetry? | Restricted security/action records vs operational aggregate traces/metrics; both need redaction. |
| 46 | What is NIST AI RMF? | Voluntary risk management framework using Govern, Map, Measure, Manage. |
| 47 | What is OWASP GenAI Top 10? | Risk guidance for LLM apps including prompt injection, disclosure, poisoning, excessive agency and embedding weaknesses. |
| 48 | Does zero observed failures prove zero risk? | No; authored tests are limited and even random zero-failure trials have uncertainty. |
| 49 | How release secure RAG? | Hard safety gates, independent held-out evaluation, adversarial tests, load and recovery tests, review, canary, rollback. |
| 50 | How explain production RAG in an interview? | Draw trust boundaries and planes, define authority and provenance, bounded workflows, audit and measured tradeoffs. |
| 51 | Threat model | Identify assets, actors, boundaries, risks, controls and residual risk. |
| 52 | STRIDE | Spoofing, tampering, repudiation, information disclosure, DoS, elevation. |
| 53 | Control plane | Ingestion, policy and snapshot lifecycle. |
| 54 | Data plane | Online scoped retrieval and grounded response. |
| 55 | Action plane | Separated typed tools and independent approval. |
| 56 | Operational plane | Telemetry, evaluation, deployment and recovery. |
| 57 | Zero trust | Verify each resource/action boundary, least privilege. |
| 58 | Tenant isolation | Separate resources or enforce tested scoped partitioning. |
| 59 | ACL inheritance | Define allow/deny and group semantics, propagate changes. |
| 60 | Metadata filter | Trusted search narrowing, not complete authorization perimeter. |
| 61 | Quarantine | Hold unreviewed/suspect source outside serving index. |
| 62 | Manifest | Protected reference linking content digest and trusted source metadata. |
| 63 | Citation guard | Recheck exact source, claim support, scope and revision. |
| 64 | Fail closed | Avoid disclosure or action if policy/evidence unavailable. |
| 65 | Backpressure | Bound queues and concurrency, degrade safely. |
| 66 | Approver role | Authenticated, authorized and independent. |
| 67 | Replay protection | Bind proposal with expiry and durable unique operation ID. |
| 68 | Redacted audit | Minimal access-controlled structured events. |
| 69 | Incident response | Contain, investigate, remediate, validate and restore. |
| 70 | Day 18 preview | Observability, monitoring and LLMOps. |
