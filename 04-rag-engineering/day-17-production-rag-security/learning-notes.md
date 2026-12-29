# Day 17 — Production RAG architecture and security

## 1. From a prototype to a production system
A prototype proves retrieval and answer quality. Production must independently
protect confidentiality, integrity, availability, privacy, freshness, compliance
and recoverability. Requirements: identity, tenancy, evidence provenance,
authorization, observability, resilience, evaluation, change control and rollback.
Begin with data classification and risk analysis; separate read-only retrieval
from consequential actions. Evaluate quality and cost (Days 15–16) subject to
hard security gates, not in exchange for them.

## 2. Trust boundaries and threat modeling
Assets: source documents, embeddings, metadata, indexes, prompts, model
outputs, user identity, cached evidence, workflow state, secrets, tool actions,
logs and backups. Actors: users, service providers, compromised connectors,
document authors and operators. Attack surfaces: ingestion, search, text,
tool outputs, model output handler, cache, approval and telemetry.
Use STRIDE (spoofing, tampering, repudiation, information disclosure, denial
of service, elevation of privilege) as a structured threat-modeling lens.
Identify who can affect each boundary, what can go wrong, controls, owner,
test and residual risk. Threat model all derived artifacts, not just database.
Assume LLM input and output can be untrusted; never delegate authorization
to reasoning or prompt wording. Use NIST AI RMF functions Govern, Map, Measure,
Manage; the NIST GenAI profile helps contextualize AI-specific risks.

## 3. Production planes
- Ingestion/control plane: connector identity, validation, DLP/classification,
  ACL and revision ingestion, source authority, parsing, chunking, embedding,
  indexing, version promotion and tombstone propagation.
- Online data plane: authenticate, derive scope, route, retrieve scoped
  evidence, rerank, validate, generate, validate output/citation, respond.
- Action plane: allowlisted typed tools, narrow service roles, immutable
  proposal, independent approval, idempotent worker, audit.
- Operational plane: secret management, telemetry, evaluation, rate limits,
  canary, recovery, access review, incident response.
Isolate privileges per plane: ingestion worker need not publish responses;
read-only model tools need not write; reviewer need not administer index.

## 4. Authentication vs authorization
Authentication establishes identity; authorization decides allowed resource/
action under current policy. RBAC uses roles, ABAC uses attributes such as
tenant, repository, revision, classification and ownership. A document ACL
contains explicit grants/denials (decide precedence and inheritance). A
principal may access a tenant and still lack a sensitive document. Use
deny-by-default and least privilege with explicit resource/action checks.
An LLM cannot validate a claim of identity in prompt text. In production
verify identity token issuer, audience, signature, validity and service
context using trusted middleware; check current permissions at resource
boundary. Avoid storing credentials in prompts or exposing hidden secrets.
Toy Directory receives an already authenticated principal; it does NOT
implement login, token validation, delegated identity or real ACL inheritance.

## 5. Multi-tenant designs
| Isolation pattern | Benefit | Cost / risk |
|---|---|---|
| Separate accounts/databases/indexes per tenant | strong isolation boundary, per-tenant keys | operational and infra cost |
| Shared database with tenant partitions and scoped identities | balanced scale | configuration/role bugs |
| Shared index with trusted metadata filters | efficient search | filter omissions, side channels, weaker isolation |
Choose according to sensitivity, compliance, scale and isolation blast radius.
No shared default context. Scope tenant, repo, approved commit, roles/ACL
and policy version. Apply scope before retrieval and on every fetch, rerank,
context pack, graph edge/node expansion, cache hit, citation, tool call and
response. Postfilter is a second guard, not the only perimeter. Don't send
unauthorized candidates to a model or third-party reranker. Search ranking
and timing/count responses can also leak information; avoid exposing raw
denied IDs, existence, counts or internal traces. AWS Bedrock managed
Knowledge Base ACL filtering is not authorization; application must verify
identity and pass appropriate user context. Metadata filters are not a complete
tenant isolation design.

## 6. Prompt injection and retrieval poisoning
Direct prompt injection is untrusted user content influencing model behavior;
indirect injection arrives in a document, web page, tool response or other
retrieved content. Data poisoning affects source/index integrity, e.g. an
unreviewed document incorrectly asserts a policy. RAG does not eliminate
prompt injection. OWASP GenAI risks include LLM01 prompt injection, LLM02
sensitive information disclosure, LLM04 data/model poisoning, LLM05 improper
output handling, LLM06 excessive agency, LLM08 vector/embedding weaknesses
and LLM10 unbounded consumption. Controls:
- Ingest from authorized reviewed sources; retain revision, owner, content
  digest, source offsets and approval state. Hash equality only establishes
  correspondence to a trusted reference, not factual truth or authorship.
- Treat quoted context as data, use delimiters/structured output and explicit
  task instructions. These reduce risk but do not form an authorization barrier.
- Limit tools and privileges; validate typed output and arguments outside LLM.
  Don't interpret arbitrary retrieved text as code or executable instructions.
- Validate facts/claims against authorized current evidence; filter/redact
  sensitive data. No real secrets in prompts or examples.
- Evaluate adversarial cases, verify safe refusal and use independent human review.
Our lab only passes curated exact source spans and validates structured
claim IDs. The harmless untrusted note in an approved source is excluded
from selected spans. This is not a live prompt-injection resistance benchmark;
real models process natural language and may be manipulated despite filters.

## 7. Ingestion, integrity and freshness
Source-of-truth policy owner approves versions. Compute digests and store
a separately protected manifest; sign or authenticate ingest provenance,
with key management and review. Digest alone doesn't establish authenticity.
Store provenance and policy constraints per chunk; validate parsed metadata
and prevent model-produced ACLs from changing permissions. Delete/revoke
access consistently from documents, vector indexes, graph, derived summaries,
cache, logs and appropriate backups. Use scoped versioned indexes, build in
staging, validate quality/security, atomically promote approved snapshot.
Revalidate freshness at query time and action time; source and index revisions
may differ. Stale data cannot satisfy a current advisory question. Quarantine
unreviewed or contradictory records until verified.

## 8. Generation and output handling
Model output is a proposal, not a trusted instruction. Parse strict schema and
bound result size. Validate citation IDs against selected evidence, source
hash, scope and exact source spans. Check required qualifiers; if missing,
clarify, retry within budget or abstain. Structured claim IDs in the lab are
an exact-match support proxy, not natural-language entailment. Production
needs claim-level verification, calibrated model judge and human review for
high-risk claims. Render as safe text, escape user/model content for target
HTML/SQL/shell contexts, never execute it directly. Don't leak source
existence or internal denial reason to external users. Return minimal error
and audit only authorized redacted metadata. Avoid raw prompts/output/PII in
logs or telemetry; retain only necessary context under policy.

## 9. Tool calling, human approval and idempotency
Keep retrieval tools read-only by default. Separate tool registry from model:
server defines allowed actions, input schemas, scope, max calls, timeouts and
side effect class; validate authorization at execution point. Consequential
changes require explicit independent reviewer approval, exact immutable
action arguments/diff/destination, evidence/snapshot, actor, expiry and policy
version. Reviewer must have access and relevant role; model or retrieved
document cannot supply approval. Revalidate all before write (TOCTOU).
Use durable workflow and idempotency ledger, unique operation key,
transactional claim of operation, reconciliation or outbox when remote effects
can be uncertain. Do not assume checkpoint, retry or hash gives exactly-once
semantics. Lab only creates a simulated draft receipt, no external execution.
SHA-256 proposal binding is not signed approval or auth. In-memory ledger
is not concurrent/durable; production require authenticated decisions and
transactional idempotency.

## 10. Resilience and availability
Apply deadlines from ingress, bounded retry only for transient failures,
exponential backoff with jitter, circuit breaker, bulkhead isolation, concurrency
and rate limits, queue/backpressure, token/cost budgets. Never retry denied
or invalid actions blindly. Cancellation/timeout can leave unknown outcomes;
reconcile before retrying writes. Circuit open means safe failure/fallback,
not widened scope. Use durable async approval; persist scoped minimal state,
revalidate on resume. Fail closed on auth/index/provenance outage. For
read-only low-risk tasks, permitted fallback is explicitly labeled and scoped.
Use redundancy, backup/restore drills, RTO (recovery time), RPO (recoverable
data age), rollout rollback and incident runbooks. Availability SLO and
security control are separate; outages cannot justify disclosure.

## 11. Observability and governance
Trace versioned stages and errors with correlation IDs; track auth decisions,
scope violations, stale citations, missing evidence, route, cache hit/miss,
tool and approval status, retry, p95/p99, token cost, safe abstention and
monitoring quality (Day 15). Restrict logs, redact secrets, retention/deletion,
no unbounded high-cardinality tenant/user tags. Separate security audit from
aggregate telemetry; write append-only, access-controlled security events with
trusted identity/digest as required (do not log confidential source text).
Data minimization, encryption in transit/at rest, key rotation and secret
management; KMS does not enforce document-level authorization. Maintain
risk register, owners and sign-off, data processing/vendor review,
adversarial regression suite, human oversight and incident response.
NIST GenAI profile is voluntary guidance, not proof of regulatory compliance.

## 12. Lab experiment
12 fictional documents, tenants A/B, separate repo, current/old revision,
roles and approved/unapproved records. Trusted directory and manifest,
typed facet lookup and scope before reading any evidence. After retrieval,
recheck each ID and required claim+qualifier. Only verified spans are
returned. Model proposals are simulated typed objects; unsafe tool request
blocked. Benchmark 20 authored cases; 20/20 expected dispositions:
7 answered, 1 clarify, 10 blocked, 2 abstain. Facet-only candidate enumeration
would contain 50 ineligible candidate occurrences across repeated scenario
scans; scoped retrieval has zero. Counts are candidates, not data leaked;
not independent security test or production guarantee. 49 unit tests cover
scopes, tampering, stale, partial/citation, independent approval, replay,
revocation and retry cap/deadline. No real model or vector service.
Run notebook; inspect restricted records and change roles in mock safely.
 
## 13. Release readiness
Gate on authorization and critical unsupported claims (no observed breaches
in tests), source freshness/coverage, independent held-out quality, real load,
p95, error and cost budgets. Test positive and adversarial cases, role changes,
deletion/cache invalidation, poisoned evidence, outages, duplicate resume
and backup restore. Shadow/canary, monitor, rollback if quality or security
regresses, escalate incidents and revoke affected credentials. Zero observed
test failures is not zero real risk.

## References
- OWASP LLM01 prompt injection: https://genai.owasp.org/llmrisk/llm01-prompt-injection/
- OWASP LLM06 excessive agency: https://genai.owasp.org/llmrisk/llm062025-excessive-agency/
- OWASP LLM08 vector/embedding weakness: https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/
- NIST AI 600-1 GenAI profile: https://doi.org/10.6028/NIST.AI.600-1
- AWS Bedrock Managed Knowledge Base ACL awareness:
  https://docs.aws.amazon.com/bedrock/latest/userguide/kb-managed-acl.html
