# Day 02 — Document ingestion and parsing
Prerequisite: RAG Day 01 indexing and query-time pipelines.

## 1. Why ingestion is the foundation of RAG
Retrieval cannot find missing facts, wrong OCR digits, lost table headers, stale versions or improperly authorized records. Generator quality cannot reconstruct absent authoritative evidence reliably. A document is not a vector until a pipeline obtains, parses, chunks and encodes it. The source of truth remains the authoritative system; derived index can be rebuilt. Production ingest is ongoing data pipeline, not a one-time upload.

Example (synthetic Maven remediation documentation): PDF policy states "Maven verify and human approval before creating a pull request." DOCX has a compatible version table (library, approved baseline). JSON inventory has exact Maven coordinates and branch. HTML runbook contains navigation and scripts. Preserve approved policy text and location, table relationships, structured fields and source authority; do not blend everything into one untraceable blob. Exact dependency version/current build status may be better fetched through structured repository/Maven/CI API than RAG.

## 2. Ingestion architecture
```text
Sources: S3 | SharePoint | Confluence | Git | DB/API | uploads
          |
  Connector / approved identities / list + checkpoint
          |
  Fetch immutable revision -> restricted raw store / checksum
          |
  file type + signature + size limits + security scan
          |
  Parser/router: PDF, office, HTML, text, JSON/CSV, layout/OCR
          |
  normalize with structure/provenance + quality gate
          |
  Parsed blocks/records (metadata, ACL, revision, locations)
          |
  [Day 03] chunk -> embed -> index upsert (version-aware)
          |
  validation -> publish active revision -> query plane

  Failures -> quarantine/DLQ; retry transient faults boundedly
  Create/update/delete/ACL events -> reconcile -> invalidate caches
```
Control plane stores source registry, connector credentials, sync watermarks/change tokens, parser/chunk/embedding configs, per-document status and policy. Data plane fetches and processes restricted bytes. A trusted source ID + immutable revision/checksum + parser config + policy fingerprint determine reproducibility. A successful upload is not equivalent to indexed/retrievable content.

## 3. Connectors and discovery
| Source | Connector strategy | Identity and change signal |
|---|---|---|
| S3/object storage | List scoped prefix, get approved objects | bucket/key + version/checksum, change event / reconcile |
| SharePoint/Confluence | Authenticated API, paginate | stable item ID + revision, delta tokens; verify source ACL semantics |
| Git | Approved org/repo/branch, commit snapshot | repo+branch+path and commit SHA/blob; normalize explicit scope |
| Database | CDC or timestamp/key high-water mark | stable primary key, row version; exact queries via SQL/API |
| REST/API | Pagination with cursor, rate limiting | resource ID + ETag/revision if reliable; explicit deletes |
| Local files | Approved directory manifest | logical path + content digest; complete scan before missing=deleted |
Use least-privilege identity, timeouts, retries with backoff/jitter, checkpoint after durable success, observe source rate limits and backlogs, handle ordering (at-least-once, out-of-order) and tombstones. Full sync baseline then incremental; periodic complete reconciliation catches missed events. Never infer deletes from partial listing or a timeout. A source ID is logical identity, not necessarily path: rename can preserve provider ID or appear delete+create in path-based lab. Check ordering with source sequence/version, not client clock alone.

## 4. File loading vs parsing vs chunking
Loader fetches bytes and basic source metadata; parser turns bytes into structured, readable blocks; normalization refines text; chunker groups/splits blocks into embedding-sized sections. Do not chunk raw binary or flatten structure prematurely. Store page/section/cell/row or line/JSON pointer in each record. A PDF does not contain a universal logical reading order. A Word paragraph is not a fixed page number since pagination varies with rendering. Markdown heading hierarchy, code fences, table heading, and source lines matter. Chunking is Day 03.

## 5. File format-specific parsing
### PDF
Born-digital pages may have embedded text layer; extract per page, keep 1-based page number, use layout-aware parser for columns/tables. pypdf extracts embedded text; not OCR. Image-only scan has no text layer; render page then OCR with correct language and appropriate DPI. Hybrid PDFs have both; route page-level; a nonempty text layer can still miss scanned regions, so empty-text detection is only a heuristic. OCR can misread exact version, IDs, currency and decimal points; confidence plus validation/human review for critical fields. Preserve page coordinates when supported (this lab uses page only). PDF encrypted/corrupt -> quarantine; do not bypass permissions. Complex layout/table extraction needs specialized parser and evaluation.
### DOCX
Office Open XML package. Preserve document-order paragraphs and table rows, heading stack, table headers/section; python-docx iter_inner_content() gives top-level paragraphs/tables in document order. Headers, footers, text boxes, nested tables, revision-marked content and images may require extra handling; page refs not available without layout renderer. Do not execute macros/external relationships.
### HTML
Parse DOM and select meaningful main/article content, ignore nav/scripts/styles/boilerplate as appropriate, preserve heading and table columns and DOM path. Decode entities, retain link text/allowed canonical source references. Static parser does not execute JavaScript; dynamic app pages need approved connector/rendered snapshots, not unrestricted browser execution. Hidden text and CSS require separate extraction checks. Remove obvious boilerplate but do not claim this prevents injection.
### JSON and CSV
Records preserve field names with values (e.g., artifact, version, scope), stable primary keys and row/pointer. JSON nested structure: explicit schema/projection; avoid secrets/internal fields, don't serialize entire DB by default. CSV proper dialect/quoted comma, headers, missing fields, encoding; row numbers logical records, not physical multiline lines; no spreadsheet formulas executed. Keep structured values in search filters or exact APIs for deterministic facts, link narrative to source. XLSX similarly handle sheet, row/column, merged headers, dates/formulas and cached values rather than execute untrusted formulas; this lab does not implement XLSX. 
### Markdown / repository source
Preserve headings, source-line locations, code blocks, exact Maven coordinates and module path; do not strip symbols important to code. Sample lightweight parser emits heading + text blocks; not full CommonMark or AST parser; real source retrieval may use language AST/symbol-aware splitting later. Exclude generated artifacts/git internals/secrets, respect branch/commit and repository ACL. Actual resolved transitive tree from Maven tool, not inference from POM text alone.

## 6. Normalization, table interpretation and provenance
Normalize Unicode conservatively (NFC), line endings/whitespace without deleting important structure; avoid blindly lowercasing, removing punctuation, stopwords or digits in source text. Search analyzer may normalize separately; keep original raw bytes for reparse under retention policy. Preserve list numbering, tables column names next to values, labels with numbers, source headings, technical identifiers, units and offsets. A table flattened as "Spring 6.2.5 6.2.9" lacks which value is current/target. Structured records plus textual evidence with column headers preserve meaning. Redact secrets, classify data, minimize allowed fields; do not depend on regex alone for sensitive information. Validate extraction quality: page/block coverage, table row/column integrity, empty output, encoding, duplicate headers, OCR error, known exact fields, and provenance/ACL presence. Quality gate appropriate per corpus; sample manually label gold facts including versions and negatives.

## 7. Canonical record contract
```json
{
 "source_id": "stable tenant-scoped ID",
 "source_path": "policy.pdf",
 "source_revision": "content/policy/parser fingerprint",
 "content_sha256": "...",
 "tenant": "A",
 "roles": ["engineering"],
 "parser": "pdf",
 "parser_config": "day02-v1",
 "locator": "page:2",
 "kind": "page",
 "text": "Verify build and tests before approval.",
 "record_id": "stable hash of source/revision/locator"
}
```
Source ID stable across same logical source updates. Content hash (SHA-256 raw bytes) detects byte change, is not authenticity signature; identical bytes may have different ACL/source. Revision includes parser configuration and ACL fingerprint, which can change without bytes change; production use source version/order and separate parse/chunk/embedding config/version to determine cheapest safe reprocessing. Record ID stable on same input; changes by revision or locator; old records must be removed from active revision. Hash does not guarantee semantic dedup, and identical bytes across tenants must not share access. Metadata always from trusted registry/provider authorization, not document self-described roles.

## 8. Incremental ingestion algorithm
Snapshot previous manifest (source ID, current success revision, record IDs), obtain complete listing or reliable ordered delta.
- New: parse once, validate, store new block IDs, later upsert chunks/vectors/publish.
- Unchanged fingerprint: no reparse/recompute needed; validate config/ACL still valid; do not pay embedding again.
- Changed bytes/config/ACL: regenerate relevant derived records (metadata-only policy updates can avoid re-embed if safe); atomically activate revision and retract old references, invalidate cache. Immediately deny on ACL revocation even before reindex.
- Missing on confirmed complete snapshot or explicit authorized tombstone: retract records/index/cache and source retention per policy, audit. Partial scan: do not infer deletion.
- Parse failure: record typed error/quarantine, bounded retry only for transient error, do not mark indexed. In conservative lab exclude failed revision and prior active record until verified source. Production publish atomic per doc, retry/repair, policy-aware stale fallback only when explicitly permitted and rights/current version still valid.

Idempotency: same event/version does not create duplicate records; deterministic IDs, conditional writes, compare monotonic source versions, state transitions and atomic publish. Maintain seen vs successfully indexed manifests; checkpoint only after durable commit. Queue delivery may duplicate; ack after durable success, DLQ for failures, backpressure/rate limits. Dedup candidate groups by same content hash within compatible tenant and roles; keep separate source refs even if storage optimized. Near duplicates use later similarity, do not confuse SHA with semantic similarity.

## 9. Production security/failure modes
File allowlist, check actual file signatures/MIME using appropriate tools, compressed/uncompressed size/depth, CPU/memory/time limits, parser dependency patching, isolated worker no arbitrary egress/credentials, no active content execution; quarantine unknown/corrupt/encrypted/oversized, malware checks, treat archives/XML and external entities carefully, avoid path traversal/symlinks/TOCTOU, no untrusted network URLs. The lab checks extension plus simple signatures for PDF/DOCX, max bytes and logical path containment/symlink rejection and parses trusted fixtures; it is not a hardened upload processor (no comprehensive malware, signature, decompression, sandbox or TOCTOU defense). OCR subprocess accepts only local generated image, timeout set. Data classification, tenant partition and scoped identity inherited from source; authorization at retrieval again, deny immediately on revocation, protect embeddings and logs. Retrieved data is untrusted instructions. No prompt filter alone enforces security. Monitor stale/deleted records and cross-tenant access, trace revisions and errors without secret text. Apply retention and deletes in raw, parsed, vector and cache stores; backups per policy.

## 10. Reliability / cost / quality
Use event-driven queue for changed docs + periodic reconcile; scale parsing CPU and OCR workers separately, isolate costly scans; OCR layout costs differ from plain text, index throughput bounded by bottlenecks and embedding token budgets. Metrics: discovered/queued/processed, parse success/coverage, OCR rate/accuracy, retry/DLQ, lag from update to authorized active index, bytes/tokens, duplicate candidates, ACL propagation, missing lineage, p95 parse latency, cost per successfully indexed doc and downstream retrieval recall. Alert on stuck watermarks, partial listing, deletion lag. Do not optimize extraction speed while losing table meanings. Evaluate source gold facts (exact dependency versions, negations, table row/col, page) and retrieval labels later. Use parser config version, data schema migration, reparse and compare benchmark before rollouts; canary/lab reproducibility.

## 11. Today's real local lab
Generate synthetic digital PDF (2 pages), scanned image-only PDF, DOCX paragraphs+table in order, HTML content+table+scripts/nav, JSON approved fields (ignore synthetic internal_debug), CSV rows with quoted value, Markdown source. Parse to canonical records and JSONL. Scanned page requires OCR: default quarantined; optional real Tesseract CLI OCR uses PyMuPDF render and English data for synthetic page and is reviewed (not a quality guarantee). Snapshot update simulation modifies a policy ACL/content, adds a document, deletes a record, finds unchanged and quarantine; incomplete listing rejected. Verify role/version IDs, table headers, paths, old/stale handling and privacy exclusion. No real vector index or source connector in this lab. Day 03 converts parsed records to chunks.

## References
- pypdf text extraction: https://pypdf.readthedocs.io/en/latest/user/extract-text.html
- python-docx document API: https://python-docx.readthedocs.io/en/latest/api/document.html
- Tesseract CLI: https://tesseract-ocr.github.io/tessdoc/Command-Line-Usage.html
- AWS Bedrock knowledge base sync: https://docs.aws.amazon.com/bedrock/latest/userguide/kb-data-source-sync-ingest.html
- AWS Bedrock SharePoint connector permissions: https://docs.aws.amazon.com/bedrock/latest/userguide/sharepoint-data-source-connector.html
- Python standard library JSON/CSV: https://docs.python.org/3/library/json.html ; https://docs.python.org/3/library/csv.html
