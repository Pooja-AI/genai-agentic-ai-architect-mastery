# Day 13 — Agentic RAG: fundamentals to architecture

## 1. Start with the problem
Traditional RAG retrieves documents, inserts passages into the prompt, and generates
a response. It works for simple questions when one query retrieves all relevant
evidence. Consider "What build validation and reviewer approval are required
before merging a Maven dependency remediation?" One top-ranked section can
contain build evidence, but it cannot establish an independent review policy.

Agentic RAG gives a controller decisions about *whether, where, what, and how often*
to retrieve; it inspects the outcome and may revise the plan. The agent may be
an LLM, a classifier, rules, or a hybrid. Agentic does not imply an always-free
autonomous agent, multiple agents, or use of an LLM for every decision.

## 2. Workflow versus agent
| Capability | Fixed RAG | Agentic RAG |
|---|---|---|
| Routing | predefined | intent/evidence dependent |
| Retrieval calls | usually fixed | variable within a cap |
| Query | raw or one rewrite | plan, decompose, revise |
| Evidence checks | optional | explicit decision input |
| Failure | insufficient answer or abstention | correct, clarify, abstain |
| Latency | predictable | variable; budget essential |
| Side effects | usually none | separately controlled by approval |
Choose the least complex architecture meeting measured requirements.
A fixed pipeline may already include reranking and citation verification.

## 3. State-machine mental model
```mermaid
flowchart TD
  A[Authenticated request] --> P[Plan and classify]
  P -->|No research needed| D[Direct response]
  P -->|Ambiguous| C[Clarify]
  P -->|Research| R[Scoped retrieve]
  R --> E[Evaluate evidence]
  E -->|Missing and budget remains| W[Rewrite missing subquestion]
  W --> R
  E -->|Missing or budget exhausted| X[Abstain]
  E -->|Complete| S[Grounded synthesis]
  S -->|Read only| F[Answer]
  S -->|Draft/action requires review| H[Human approval]
  H -->|Reject| X
  H -->|Approve| T[Allowlisted idempotent action]
```
Store query, decomposition, scope, evidence IDs, citation offsets, attempts,
remaining time/cost, status and approval state. Authoritative scope comes from
the authenticated service, not from document contents or model output. Persist
the minimum required state with retention controls. Use terminal states for
success, decline, timeout, blocked, insufficient and approval.

## 4. Intent and source routing
A greeting needs zero retrieval. A known simple policy question may need one
call. A compound question may need multiple sources. An ambiguous reference
requires clarification. An exact vulnerability version requires the current
advisory and artifact identity, not general policy. A classifier emits a typed
schema such as intent, required subquestions, allowed source types. Validate that
schema deterministically; derive ACLs and tool permissions externally.
Routing accuracy should be measured by intent slice, including abstention.

## 5. Query planning and decomposition
For "build checks and reviewer approval", plan verify and PR evidence. Search
each independently when dependencies allow; if subquestion 2 needs the answer
to subquestion 1, execute sequentially. Query rewriting translates vague terms
into vocabulary of the index. For example "central version" -> "parent POM
dependencyManagement version property". Preserve identifiers and scope. Use
deduplicated rewrites and stop after a hard limit. Multi-query expands coverage;
it is not necessarily agentic unless evidence influences subsequent decisions.
Multi-hop reasoning requires linked facts with compatible entity IDs and dates.

## 6. Retrieval quality and correction
Relevance is whether a passage addresses a question. Sufficiency is whether the
*set* covers all required facts and conditions. Grounding is whether each
generated claim is supported by evidence. Truth additionally depends on source
accuracy and freshness. Retrieval scores alone prove none of these.
Check authority, time, permissions, exact identity, completeness and conflicts.
Use a calibrated evaluator, possibly combining deterministic rules and a model.
If evidence is weak, search a different approved index, rewrite a specific
missing facet, request clarification or abstain. Never broaden tenant permissions.
For high risk, use current authoritative sources and independent verification.

## 7. Research patterns (not interchangeable)
| Pattern | Core mechanism | Practical lesson |
|---|---|---|
| Adaptive-RAG | predicts question complexity to choose no retrieval, single-step or iterative strategy | route cheap/simple requests differently |
| Corrective RAG (CRAG) | evaluates retrieval confidence, triggers corrective retrieval, filters/recomposes knowledge; paper includes web fallback | correct poor retrieval before synthesis |
| Self-RAG | trains an LM to emit reflection tokens for retrieval and generation critique | integrate on-demand retrieval and self-assessment |
| Agentic RAG | broader family of controller-driven evidence/tool workflows | explicit state, typed actions and bounded loops |
A prompt saying "criticize your answer" is not the trained Self-RAG method.
Our lab uses simple deterministic routing and metadata coverage inspired by
these ideas; it is not an implementation or replication of any paper.

## 8. Tools and orchestration
Tool contracts specify input schema, output schema, authentication, side-effect
class, timeout, cost and error taxonomy. Typical read tools: lexical/vector
search, dependency graph, current advisory service, authorized metadata.
Do not expose unrestricted shell or arbitrary SQL to an untrusted model.
Constrain generated arguments, enforce policy at each tool, and treat tool output
as untrusted evidence. For a write tool, create a proposed immutable action bound
to identity, revision, diff, destination and evidence; independent approval is
required. Use durable idempotency keys so a retry cannot publish twice.
A graph orchestrator expresses nodes, conditional edges and checkpointed
interrupts. Checkpoint is progress state; it is not authorization, a lock or an
exactly-once guarantee. Resume revalidates identity, scope, freshness and approval.

## 9. Python lab walkthrough
Day 12's fixture contains 37 spans, 31 authorized usable with default scope.
Run `python examples.py`. The real BM25 search ranks sections/leaves using
the hierarchy; a top-down route selects one root per call. Mandatory qualifiers
are linked in source metadata. A typed plan can require more than one section.
The gate admits a complete anchor+qualifier bundle per facet only, then packs
under a total word budget. The baseline shares the gate but stops after one
search. Adaptive mode rewrites missing facets, combines candidates and
re-evaluates. The workflow returns quoted source evidence and source offsets
instead of calling an LLM. An answer status means structural coverage, not
verified truth. On abstention, partial IDs are trace diagnostics, not a final
answer. An approval request prepares only a simulated draft receipt.
Inspect `benchmark-results.json` and run unit tests.

## 10. Measured comparison
12 synthetic answerable questions: 8 single policy sections, 4 compound.
Fixed one search: 8/12 complete, 4 abstentions, 83.33% mean facet coverage,
1.00 call, 31.50 mean selected words (includes partial diagnostic contexts).
Adaptive: 12/12 complete, 0 abstentions, 100% coverage, 1.33 calls,
41.25 words. This is a deliberately small authored fixture sharing a typed
domain with the planner. It does not establish production accuracy or latency.
Costs include retrieval calls, model routing, judge and generation overhead;
evaluate total cost and p95/p99 latency with representative queries. Compare
coverage at equal context budget, and compare cost at equal quality.

## 11. Production quality gates
Build an evaluation set: simple, compound, ambiguous, missing, contradictory,
time-sensitive, multilingual, malicious inputs, wrong scope, outage, stale
revision and duplicate resume. Separate retrieval Recall@k, evidence precision,
all-required-evidence success, claim support, citation correctness and safe
abstention. Include human-annotated labels for high-risk cases and judge
agreement. Report per-intent and per-tenant-safe aggregates, not raw confidential
queries. Track calls, retry distribution, time, input/output tokens,
tool failures and approval queue delays. Use offline tests, shadow replay,
staged deployment and rollback. Cache scope, source revision, query and policy
version; never share sensitive results across tenants.

## 12. Architect interview decision
Start with predictable single-shot hybrid retrieval and evaluate failures.
Introduce a typed state machine for known compound/low-coverage cases.
Add parallel decomposition for independent work, bounded correction for weak
coverage, and strict abstention for absent or stale knowledge. Prefer a policy
gate outside the LLM. Human approval is required for consequential writes.
Show evidence that higher completeness is worth added latency and complexity.

## Primary references
- Yan et al., Corrective Retrieval Augmented Generation: https://arxiv.org/abs/2401.15884
- Asai et al., Self-RAG: https://arxiv.org/abs/2310.11511
- Jeong et al., Adaptive-RAG: https://arxiv.org/abs/2403.14403
- LangGraph Graph API: https://docs.langchain.com/oss/python/langgraph/use-graph-api
- LangGraph persistence: https://docs.langchain.com/oss/python/langgraph/persistence
- LangGraph interrupts (Python): https://docs.langchain.com/oss/python/langgraph/interrupts
