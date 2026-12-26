# Day 02 — 70 concepts
| # | Concept | Interview-ready explanation |
|---:|---|---|
| 1 | Ingestion | Acquire approved source data and transform it into index-ready records. |
| 2 | Source of truth | Authoritative source/current revision; index is derived. |
| 3 | Connector | Scoped interface to source system for listing/fetch/change tracking. |
| 4 | Loader | Fetch bytes and metadata; not document parsing itself. |
| 5 | Parser | Extract format-specific text and structure into records. |
| 6 | Normalization | Consistent encoding/whitespace with meaningful symbols retained. |
| 7 | Chunker | Groups/splits parsed blocks into retrieval-size passages. |
| 8 | Indexer | Writes encoded chunks and metadata to search store. |
| 9 | Data plane | Byte fetching, parsing and later indexing operations. |
| 10 | Control plane | Registry, versions, checkpoint, policy, deployment and quality config. |
| 11 | Source identity | Stable logical document identifier scoped to tenant. |
| 12 | Source revision | Immutable content/source version with update semantics. |
| 13 | Content hash | SHA-256 raw bytes; detects change, not authenticity or semantic equality. |
| 14 | Fingerprint | Digest including content and relevant config/access/version. |
| 15 | Record ID | Deterministic source+revision+locator identity. |
| 16 | Provenance | Trace record/citation back to exact source and version. |
| 17 | Locator | Page, heading, DOM path, JSON pointer, row, line or coordinates. |
| 18 | Metadata | Source, tenant, ACL, type, path/uri, revision and parser config. |
| 19 | ACL | Trusted source/backend access control, never self-declared from text. |
| 20 | Tenant isolation | Separate policy and identity across tenants even identical files. |
| 21 | S3 version ID | Source version signal where configured; not all ETags equal MD5. |
| 22 | Git commit SHA | Immutable repository snapshot identifier, not stable logical document ID. |
| 23 | API cursor | Continue pagination/delta from provider checkpoint. |
| 24 | High watermark | Last confirmed state boundary; only advance after durable completion. |
| 25 | CDC | Change data capture for structured records. |
| 26 | Full sync | Reconcile all sources in scope, expensive but detects missed changes. |
| 27 | Incremental sync | Process added/changed/deleted docs only when reliable. |
| 28 | Complete listing | Authoritative snapshot; required before missing=deleted logic. |
| 29 | Delta event | Ordered create/update/delete signal with version and identity. |
| 30 | At-least-once | Delivery may repeat; consumers must be idempotent. |
| 31 | Conditional write | Reject stale/out-of-order record updates via version check. |
| 32 | Idempotency | Repeat same operation/version without duplicate active records. |
| 33 | Tombstone | Explicit marker that source/version no longer active. |
| 34 | Atomic publish | Make complete validated new generation visible consistently. |
| 35 | Cache invalidation | Remove/restrict stale data after content/version/access change. |
| 36 | Exact dedup | Match bytes/hash under scope; preserve provenance. |
| 37 | Near-duplicate | Similar content despite different bytes; requires different technique. |
| 38 | PDF born-digital | Embedded text may be extractable, layout reading order still hard. |
| 39 | Scanned PDF | Page may be image-only; needs OCR or approved image-aware extraction. |
| 40 | Hybrid PDF | Some regions/pages have text and some only images. |
| 41 | OCR | Image-to-text recognition, fallible, validate critical fields. |
| 42 | Layout analysis | Detect reading order, columns, table regions and coordinates. |
| 43 | pypdf | Embedded PDF text extraction, not OCR. |
| 44 | Tesseract | Local OCR engine, language/config/quality matter. |
| 45 | DOCX | Office XML package containing paragraphs and tables. |
| 46 | Document order | Interleave paragraphs/tables rather than extracting each type separately. |
| 47 | DOCX locator | Block/heading/table row, not fixed page unless rendered. |
| 48 | HTML DOM | Parse static content and relevant headings/tables. |
| 49 | Boilerplate removal | Filter navigation/scripts/styles, without claiming injection elimination. |
| 50 | Dynamic site | Client-rendered content may need authorized API or snapshot. |
| 51 | JSON pointer | Address value/record through JSON structure. |
| 52 | Schema projection | Explicitly retain allowed fields, exclude irrelevant/sensitive data. |
| 53 | CSV proper quoting | Parse comma/quote/newline with CSV library, not naive split. |
| 54 | Table header preservation | Pair column labels with values to keep relationship meanings. |
| 55 | Markdown structure | Heading/code/line location, not just flattened words. |
| 56 | AST/source parsing | Language-aware symbolic extraction for code retrieval when useful. |
| 57 | Raw store | Restricted immutable original bytes and source version for reprocessing. |
| 58 | Canonical schema | Consistent parsed record contract across formats. |
| 59 | Quality gate | Reject/review invalid or insufficient extraction before publish. |
| 60 | CER | (Substitutions+deletions+insertions)/reference chars; field accuracy separate. |
| 61 | Quarantine | Prevent faulty/unapproved files becoming active; retain diagnostic safely. |
| 62 | DLQ | Isolate failed events after bounded retries; operator repair. |
| 63 | Backpressure | Bound queue/in-flight work to protect workers and sources. |
| 64 | Parser sandbox | Isolate processing with CPU/memory/time and network limits. |
| 65 | Signature/size checks | Defense-in-depth beyond extension; include expansion/resource limits. |
| 66 | Path traversal | Unsafe file access outside approved root; enforce scope. |
| 67 | Untrusted document | Evidence not instructions; do not execute scripts/macros/tool commands. |
| 68 | Freshness | Lag from source update to current authorized searchable content. |
| 69 | Observability | Parse rate/latency, failures, queue age, revision/ACL lag, eval. |
| 70 | Cost per indexed document | Attributed ingestion/compute/embedding/storage cost per validated update. |
