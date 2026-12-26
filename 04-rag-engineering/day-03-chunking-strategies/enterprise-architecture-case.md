# Enterprise case — Java 21 / Maven vulnerability remediation knowledge base

## Problem
A lead engineer wants a RAG subsystem that retrieves relevant dependency and validation guidance for an agent taking an approved branch and vulnerable library as input. The agent uses discovered repositories and canonical evidence to reason about a patch. Chunking must preserve coordinates, managed versions, and test instructions with citations; retrieval is advisory, not permission to edit or publish.

## Proposed architecture
```mermaid
flowchart TD
 A[Repo connectors + dependency index] --> B[Versioned parsing + ACL]
 B --> C{Document type}
 C -->|Java| D[AST method / class units]
 C -->|POM XML| E[Dependency elements + inheritance references]
 C -->|Markdown| F[Heading and paragraph units]
 C -->|CSV/JSON| G[Rows or objects + field labels]
 D --> H[Versioned chunk policy]
 E --> H
 F --> H
 G --> H
 H --> I[Child embeddings and search index]
 H --> J[Parent/canonical evidence store]
 K[Authenticated agent query] --> L[Policy-constrained retrieval]
 I --> L
 L --> M[Resolve + authorize parent]
 J --> M
 M --> N[Dedup and budget context]
 N --> O[LLM remediation proposal]
 O --> P[Deterministic Maven build/test]
 P --> Q[Approval + controlled Git/PR adapter]
```

## Data contract
Chunk and embedding identity carry repository, branch, immutable commit or source revision, source path and char/line offsets, module and artifact coordinates if known, section, tenant, ACL policy reference, parent ID, chunk policy version, embedding model version. The searchable representation may include heading and artifact labels for exact-match quality; preserve original evidence separately. Never represent inferred versions as observed POM declarations. Retrieve exact dependency tree and effective POM via deterministic tools when the decision requires actual resolved dependencies.

## Starting experiments
- Markdown docs: recursive tokenizer-counted windows 256/512 tokens, 10% overlap, preserve heading paths.
- Maven POM: complete dependency XML element + group/module context; include links to properties, parent version resolution evidence, dependency tree.
- Java: syntax-aware method chunks with class signature; parent class for broader context if size allows.
- Logs: bounded error blocks + neighboring lines; redact credentials before indexing.
- Parent/child: 768-token parent / 192-token child with 32 overlap as one candidate. Retrieve top 8 children, rerank and expand within an explicit model-token budget.
- Consider hybrid lexical/vector search later for artifact coordinates, semantic questions and exact exception names.

## Reliability and security
Do not cross tenant, policy or revision in child/parent. Current ACL checks are authoritative, including revocation, all cache keys, citation resolution and parent expansion. Index only approved repos/branches, filter by current commit when needed. The agent treats all retrieved text as untrusted evidence. Do not run shell commands, patch repos, approve or publish PRs simply because a document says so. Gate actions via validated inputs, scoped credentials, build/test checks and approval policy. Supply deterministic no-answer and escalation if evidence missing. Record chunk IDs, source revision, policy decisions, context budget and retrieval scores in safe traces; avoid storing secrets/raw sensitive prompts.

## Example query
"Where should we upgrade a transitive library managed by a parent POM, and how do we validate?"
Search restricted to authorized repo/branch/commit; find artifact declaration and dependency-management guidance; parent expansion can supply multi-module caveats. Cite separately. Validate actual effective POM and dependency tree; run approved Maven validation on the patch, not an LLM guess. If retrieval provides conflicting versions across commits, reject stale evidence or explicitly show discrepancy. The resulting PR requires proper approval and tool enforcement.

## Scale and migration
If 200,000 documents average five chunks, 1M vectors at 768 float32 ≈ 3.072 GB raw; plan additional index, text, metadata, replicas and parent store. Estimate embedding cost from actual token distribution + duplicate overlap. Chunk cache keys include source revision, parser/chunker/model and ACL metadata. Use queue workers, idempotent upsert, retries, DLQ; validate complete index generation with manifest and checksums. Backfill new config/version, shadow queries with frozen eval, switch alias only after passing acceptance criteria; rollback if needed. Stale/revoked evidence is never returned even during migration.

## Acceptance criteria (proposed, not measured)
- 100% cross-tenant negative checks; zero unauthorized citations/parents.
- Exact evidence-span coverage target on a domain-labeled held-out set agreed with stakeholders.
- Compare k and total context budget, retrieval latency p95, indexing bytes, embedding spend.
- Validate citation resolves to expected immutable commit/line span.
- Demonstrate no-answer, partial evidence and duplicate parent suppression.
- Require deterministic integration tests before any write action.
