# Enterprise ingestion case — repository knowledge and Maven remediation
No real company artifacts are used. This is a hypothetical design for the user's Java 21/Maven agent.

## Requirements and split
- Policy PDF and Word architecture decisions, HTML runbooks, repository Markdown and source files -> document retrieval index eventually.
- Maven dependency coordinates/tree, branch, commit, resolved version, build/job status -> structured index or direct authorized tools; separate narrative evidence for explanation. An extracted POM string is not the resolved dependency graph.
- Source metadata: tenant, repo, approved branch, commit SHA/revision, file logical path, source ACL, source version/timestamp, parser config, page/heading/line/row. Do not let text assert its own privileges.
- Freshness objective sample: 95% approved changed docs visible within 15 minutes (define source event to authorized publish, not polling only); deny revoked access immediately via current ACL gateway even if eventual reindex. Actual targets require business agreement.

```text
Approved repo / docs sources -> connector registry + scoped fetch
    -> event queue + authoritative reconciliation checkpoint
    -> restricted immutable raw bytes (source rev / checksum)
    -> security scan + parser router
        |-- PDF native/pages -> scan route/OCR/layout review
        |-- Office structure/table
        |-- HTML selected content
        |-- Markdown/code headings/lines
        |-- JSON/CSV schema projection
    -> canonical parsed record store + quality and lineage
    -> chunk / embed (next lessons) -> staged revision index
    -> validate -> activate source revision -> retrieval
      failed -> quarantine/DLQ / operator review
    -> retract old revisions, tombstones, invalidate scoped caches
```
Logical source ID e.g. tenant+repo+branch+path; commit is version, not identity. Index/update keyed on source revision + parser/chunk/embedding versions and ACL. Scope pipeline credentials, aggregate telemetry without confidential text. Current source access authoritative; retrieval filter before data enters prompt. If source ACL is revoked, immediate deny plus metadata update/reindex/delete/caches. A duplicate file in two repos may have different ACL: do not merge permissions/content identities; preserve origin. Partial Git listing/connector failure not proof deletion; resume through cursor or complete reconciliation. Version-aware conditional write prevents older retry overriding new policy. Atomic activation and old revision cleanup; explicit tombstone retention.

## AWS mapping (example)
S3 for restricted raw/parsed objects, SQS or event stream for changes/DLQ, Lambda for light parsing and ECS/EKS workers for heavy PDFs/OCR, DynamoDB/RDS for source manifests/checkpoints, approved OCR service or self-hosted parser, Bedrock embedding or approved local model later, OpenSearch or compatible vector store later, IAM/KMS/Secrets Manager, CloudWatch/OTel. Validate region/support, quotas, source ACL mapping, costs and data retention. Managed ingestion does not automatically guarantee source permissions; verify connector docs and enforce query-time authorization. No actual deployment in lab.
## Situations
| Incident | Diagnostic | Response |
|---|---|---|
| Incorrect version returned from table | Compare source page/row and parsed records | Preserve headers, validate exact field, route to authoritative Maven tool |
| Updated PDF not searchable | Source revision to manifest/index lag, parse failure | Reprocess affected rev, verify publish; do not claim indexed on upload |
| Scanned page empty | Native text extraction + page preview | OCR supported pages, QA important numbers; quarantine unsupported |
| Unchanged docs re-embedded | Fingerprint/config and event retry metrics | Deterministic IDs, idempotent manifest, skip unchanged safely |
| Revocation not reflected | ACL revision, index filter, cache | Immediately deny, invalidate caches, update/remove entries |
| Connection fails while listing | Cursor/snapshot completeness | Do not delete missing docs; retry approved source |
| Duplicate events or stale retry | Event IDs/version ordering | Conditional write and monotonic revisions; idempotent upserts |
| Poisoned or malformed file | Source trust, type, parser errors | Isolate/quarantine, no active execution; sanitize/log minimal |

## 30-second answer
Ingestion is a versioned, secure data pipeline from authoritative sources to canonical parsed blocks. Choose format-aware parsing with source/page/line/table lineage, validate quality and authorization, then chunk/encode only approved current content. Use incremental manifest and deterministic IDs with explicit deletion/ACL handling, queues and safe retries. Monitor freshness, failed pages and downstream recall, enforce ACL again during query. Use structured authoritative tools for exact live dependency graphs rather than trusting similarity.
