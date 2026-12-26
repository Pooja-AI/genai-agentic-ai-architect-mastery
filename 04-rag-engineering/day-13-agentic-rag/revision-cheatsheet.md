# 70-point revision cheat sheet

| # | Question / concept | Revision answer |
|---:|---|---|
| 1 | What is Agentic RAG? | A controller makes evidence-dependent retrieval and workflow decisions within explicit boundaries. |
| 2 | How does it differ from fixed RAG? | Fixed RAG follows a set pipeline; agentic retrieval may route, change queries, retry, clarify or abstain based on state. |
| 3 | Is every tool-calling LLM Agentic RAG? | No. Tool use alone does not mean an evidence-driven retrieval workflow. |
| 4 | Does Agentic RAG require multi-agent architecture? | No. One bounded controller is often easier to test and operate. |
| 5 | When is fixed RAG preferable? | When one-pass retrieval meets quality, latency and cost requirements. |
| 6 | What is a state machine? | A set of states and allowed transitions controlled by validated conditions. |
| 7 | What should retrieval state contain? | Query, planned facets, scoped evidence IDs, budgets, attempted queries and terminal status. |
| 8 | What is adaptive routing? | Selecting no retrieval, one search or iterative retrieval according to request needs. |
| 9 | What is Adaptive-RAG in the research paper? | A question-complexity classifier selecting retrieval strategies of differing complexity. |
| 10 | What is CRAG? | A retrieval evaluator assesses evidence quality and triggers corrective knowledge retrieval/refinement. |
| 11 | What is Self-RAG? | A trained LM uses reflection tokens to decide retrieval and critique retrieved evidence and output. |
| 12 | Is a self-critique prompt equivalent to Self-RAG? | No; it may be inspired by critique but lacks the trained reflection-token method. |
| 13 | Why decompose compound queries? | Independent evidence needs can be missed by a single broad query. |
| 14 | What is multi-hop retrieval? | A sequence of linked retrieval steps, where later queries may use entities or facts from earlier steps. |
| 15 | When should subqueries run in parallel? | When their dependencies and scope are independent and concurrency budgets permit. |
| 16 | What is corrective rewriting? | Changing the search query/source specifically to recover missing or weak evidence. |
| 17 | Why deduplicate query attempts? | Repeated equivalent search may waste time without improving evidence. |
| 18 | What is evidence sufficiency? | The full evidence set covers all necessary facts and constraints, not merely a relevant passage. |
| 19 | What is relevance versus entailment? | Relevance means related; entailment means evidence supports the specific claim. |
| 20 | What is a qualifier bundle? | An anchor plus all necessary linked conditions, kept together during context packing. |
| 21 | What is structural coverage? | Fraction of required facets with complete typed evidence; it does not establish semantic truth. |
| 22 | How does a confidence threshold work? | Accept calibrated evidence-quality estimates above threshold only if hard checks also pass. |
| 23 | Why not use cosine similarity as probability? | Similarity scores are not calibrated measures of factual support. |
| 24 | What happens when evidence remains insufficient? | Clarify if user input would resolve it, otherwise abstain or escalate. |
| 25 | What is a retrieval budget? | Hard cap on searches, time, tokens, monetary cost and possibly parallelism. |
| 26 | How compute success by n independent retries? | 1-(1-p)^n, assuming constant independent per-attempt success probability. |
| 27 | What is expected calls with p=.6, n=3? | 1+.4+.16=1.56 calls, due to stopping on success. |
| 28 | Why is independent retry modeling often optimistic? | Similar searches share failure modes and may repeatedly return the same documents. |
| 29 | How compare p95 latency across designs? | Measure actual end-to-end distribution per route; stage p95 values cannot simply be added. |
| 30 | What is a checkpointer? | Persistence of execution progress so a workflow can resume after pause or failure. |
| 31 | What is LangGraph conditional routing? | Edges choose next node based on state; the route function must validate allowable outcomes. |
| 32 | What is interrupt and resume? | Persist a paused execution and resume later with a trusted external decision. |
| 33 | Does checkpointing guarantee exactly-once actions? | No; durable idempotency and reconciliation are separate requirements. |
| 34 | Why is thread ID not authorization? | It identifies workflow state, not a verified actor or permission. |
| 35 | What should an approval bind? | Actor, immutable action/diff, tenant, revision, destination, source evidence, expiry and nonce. |
| 36 | Why revalidate approval on resume? | Identity, permissions, policies and source revisions can change while waiting. |
| 37 | What is TOCTOU? | Time-of-check/time-of-use gap; approved facts may change before execution. |
| 38 | What is idempotency? | Repeated execution with the same key does not create duplicate intended side effects. |
| 39 | How protect against retrieved prompt injection? | Treat text as untrusted data; use fixed tool contracts, policy checks and scoped credentials. |
| 40 | Where should ACLs be enforced? | Before retrieval and again at candidate, expansion, citation and tool boundaries. |
| 41 | Why preserve exact versions and coordinates? | Fuzzy semantic matches can confuse artifacts or fixed versions. |
| 42 | What if two sources contradict? | Check authority, date, revision and policy precedence; escalate unresolved contradictions. |
| 43 | Why use structured tools? | Typed inputs and outputs permit validation, auditable calls, limits and narrow privileges. |
| 44 | What is a circuit breaker? | Temporarily stops calls to a failing dependency to prevent cascading failures. |
| 45 | What is graceful degradation? | Return a safe, clearly limited response rather than inventing facts when services fail. |
| 46 | How cache agentic retrieval? | Key by normalized query, tenant/role scope, source revision and policy version; invalidate on change. |
| 47 | What metrics compare fixed and adaptive retrieval? | Complete evidence, recall, groundedness, safe abstention, call counts, tokens, cost and latency. |
| 48 | Why use a held-out evaluation set? | Rules tuned on authored cases can overfit; independent representative queries estimate generalization. |
| 49 | How would you introduce Agentic RAG in enterprise? | Start with fixed retrieval, measure gaps, add bounded branches for known failures, test auth, eval and SLOs. |
| 50 | How do you present an architect-level result? | State problem, alternatives, measured tradeoffs, failure controls, limitations and release criteria. |
| 51 | Direct route | Use for greetings or tasks that need no external evidence, not unknown policy facts. |
| 52 | Clarify route | Use for ambiguous scope, missing artifact identity or unclear references. |
| 53 | Abstain route | Use when good evidence cannot be obtained safely within budget. |
| 54 | Blocked route | Reject unauthorized action or policy bypass; do not widen scope. |
| 55 | Planner schema | Validated intent, facets, source types and action class. |
| 56 | Canonical rewrite | Domain vocabulary for one missing facet, preserving exact identifiers. |
| 57 | Top-down baseline | One root selection followed by leaf retrieval, with scope and qualifiers. |
| 58 | Context budget | Measure model tokens in production, reserve prompt/response and citations. |
| 59 | Parallel join | Require all independently necessary branches or explicit partial result policy. |
| 60 | Transient error | Retry only eligible failures with bounded backoff and deadline. |
| 61 | Permanent error | Stop; do not retry denied or invalid requests blindly. |
| 62 | Trace ID | Correlates planning, retrieval, evidence and review without leaking raw secrets. |
| 63 | Checkpoint retention | Encrypt, enforce tenant isolation, TTL and deletion. |
| 64 | Evidence source revision | Pin and verify at action time. |
| 65 | Source citation | Stable span ID, source URI, revision and exact offsets. |
| 66 | High-risk write | Independent approval, allowlist, isolated worker and audit. |
| 67 | Approval token | Binding digest is not authentication or a signed decision. |
| 68 | Tool output | Untrusted content, validated by schema and policy. |
| 69 | Selective prediction | Trade answer rate against error among answered; calibrate by slice. |
| 70 | Graph RAG preview | Graph paths support connected-entity retrieval; can be a tool inside Agentic RAG. |
