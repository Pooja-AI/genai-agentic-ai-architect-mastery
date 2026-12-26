# Enterprise application — Java vulnerability remediation knowledge assistant
Synthetic design inspired by your Maven/Java 21 agent; no proprietary document or real policy/credentials used.

## Functional split
| User asks | Route | Why |
|---|---|---|
| "What is the remediation approval policy?" | Authorized policy document RAG | Relevant paragraphs + authoritative version citations |
| "Which libraries in this branch depend transitively on library X?" | Exact indexed dependency graph / Maven analyzer via scoped tool | Actual direct/transitive/parent-managed data, not vector guesses |
| "Is a compatible build validated?" | CI/build result API | Current deterministic test report |
| "Explain JDK21 compatibility notes" | RAG on authorized technical docs + link evidence | Unstructured rationale |
| "Open PR for planned diff" | Approved Git operation with scoped credential | Write side effect needs explicit authorization and validation |

```text
Sources: approved policy, repo docs, known compatibility notes
  -> versioned parser/chunker -> ACL+source metadata -> lexical/dense index
                              -> source-of-truth store
User -> Identity gateway -> route/agent
         |-- Policy Q&A -> ACL retrieval -> rank/rerank -> evidence pack
         |                                    -> LLM -> citations + validation
         |-- Exact structured query -> MCP/API/Maven analyzer -> result validation
         |-- Proposed action -> state machine + independent approval -> tools
         -> response/status/audit
```
Repository indexing for exact dependency metadata remains structured (e.g., repo, branch, artifact coordinates, resolved version, path, update time). Embed descriptive docs only when natural-language retrieval useful. Verify branch and current effective POM from live authorized tool before action. Index changes incrementally based on source revision; deletions and revoked permissions propagate; do not treat cached embedding as permission. Service policy enforces tenant and repo ACL, not model. Parsed docs and tool outputs may contain untrusted instructions. Approval bound to exact diff and branch; change invalidates approval. Use deterministic builds/test, scoped credentials, idempotent remote lookup, redacted traces. User-facing citations include source ID/rev/location and accessible link if real deployment.

## Requirements and rough sizing
Separate interactive Q&A (P95 E2E and citation quality) from batch builds, model TTFT/TPOT and retrieval P95. Hypothetical corpus: 100k docs *10 chunks =1M, d768 FP32 ~2.86 GiB raw before text/index/replication. Queries vary; exact scan maybe OK for small per-tenant fixture corpus, approximate indexes for larger scale only after benchmark. Actual generator context budget = max allowed − system/template/history/query − reserved generation − margin. Model does not consume raw retrieval vectors; text retrieved and retokenized. Limit candidate count and context tokens. Start evidence test labels including answerable, unanswerable, exact identifiers, paraphrases, conflicting versions, access negatives, and source revocation. Measure retrieval Recall@K/MRR, citation support, end-to-end correctness and abstention, queue, latency/cost, leakage and task safety. No universal threshold or K: calibrate by model/corpus/slice.

## Failure scenarios
| Symptom | Inspect | Response |
|---|---|---|
| Correct document not retrieved | Ingestion, version, ACL, embedding/term mismatch, query | Fix parsing/labels, evaluate hybrid, check candidate recall |
| Good retrieved passage but wrong generated response | Packed context, prompt, claim support | Validate/cite, reduce irrelevant context, abstain if missing |
| Old policy returned | Index version, ACL, cache TTL | Enforce active version and invalidate; reindex |
| Wrong tenant evidence | ACL at source/search/packing, cache key/logs | Fail closed, contain/escalate and audit; fix auth before resuming |
| Prompt injection in docs | Content provenance and tool policy | Treat as data; independent validation/authorization, don't execute |
| Slow P95 | Query embedding, ANN, rerank, context length, generator PT | Trace each stage; tune top-k, caching safely, capacity |
| Exact Maven version unknown | Source truth and branch | Scoped live API/build analysis, not inferred answer |
## Interview pitch
RAG is a grounded context provider, not a database replacement or authorization mechanism. Choose structured tools for live exact facts/actions, retrieval for documents; orchestrate under policy. Index versioned authorized chunks; query, rank and pack with provenance, generate and validate. Measure retrieval and answer separately, enforce tenancy and fail closed, optimize latency using context and model-serving budgets. Actual pipeline requires eval/security review.
