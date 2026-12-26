# Day 02 — 50 interview questions
## Ingestion foundations
1. **What is document ingestion?** Authorized source discovery/fetch, parse, normalize, add provenance/access metadata, quality gate, chunk/encode/index and maintain updates/deletes.
2. **Why is ingestion critical?** Incorrect or missing source evidence propagates through retrieval and generation; fluent LLM does not fix extraction.
3. **Loader vs parser vs chunker?** Fetch bytes, interpret format/structure, then create retrieval-sized passages respectively.
4. **Which sources can be ingested?** Approved PDFs, DOCX, HTML, repository docs, JSON/CSV and source connectors; structured data may stay in exact APIs.
5. **What is source of truth?** Authoritative source system/current revision, not retrieved vector or model answer.
6. **What metadata retain?** Source ID, rev/hash, path/locator, tenant/ACL, type, parser/chunk/model config and lifecycle timestamps.
7. **Why preserve raw bytes?** Reparse after parser improvements, provenance/audit, retention-controlled recovery; not publicly expose.
8. **What is canonical record?** Consistent schema for parsed blocks with text, structured labels, locator, revision and access scope.
9. **Can you embed raw PDF?** Typical text RAG parses first; multimodal models may take images/pages under different architecture, evaluate.
10. **What is normalization?** Conservative Unicode/line/whitespace cleanup preserving meaningful symbols and structure; not destructive blanket preprocessing.
## File parsing
11. **Born-digital vs scanned PDF?** Embedded text can be extracted; image-only requires OCR; hybrid page/region needs selective processing.
12. **Does pypdf run OCR?** No; extract existing text layer, render/recognize image with OCR tool if needed.
13. **Why empty-page heuristic inadequate?** Hybrid page may have partial text but scanned content, diagrams or table regions missing; assess layout/coverage.
14. **OCR pipeline?** Render page at suitable DPI, preprocess as needed, recognize using language/layout, retain coords/page, validate critical fields.
15. **How assess OCR?** CER/WER and exact field/table accuracy, per format and source; critical version digit requires correct validation regardless of average.
16. **How preserve PDF table?** Layout-aware table extraction incl headers/units/rows, trace page/coordinates and verify with source; naive text order can corrupt relations.
17. **How parse DOCX?** Use Open XML-aware lib, preserve interleaved paragraph/table, headings and fields; nested shapes/revisions may need additional parser.
18. **Why DOCX page location tricky?** Depends on rendering/fonts/layout, use stable block/section positions without renderer.
19. **How parse HTML?** DOM, select main/article, preserve heading/tables/links and locations, omit irrelevant scripts/nav; static parser no JS execution.
20. **How handle dynamic page?** Approved structured API/connector or controlled rendered snapshot, auth and content boundaries.
21. **JSON flattening risks?** Losing relationships or indexing secret/debug fields; use schema-selected labeled values and stable pointer/record identity.
22. **Why not split CSV by comma?** Quotes and embedded commas/newlines, dialect and column integrity need proper parser.
23. **How ingest tables?** Keep named columns with values, preserve row/units and source; exact structured queries for aggregation.
24. **How ingest code?** Scope repository/commit, preserve language symbols and paths, use AST/symbol-aware parsing, avoid generated/secrets.
25. **Can POM parsing prove all transitive dependencies?** No; effective POM/Maven resolver and scoped live repository/build are authoritative.
## Changes and reliability
26. **What is stable source ID?** Logical identity scoped to tenant, e.g. provider item ID or repo/branch/path. Revision separate.
27. **What is SHA-256 used for?** Byte digest for deterministic change/dedup checks. Not authenticity signature or semantic equivalence.
28. **Why fingerprint beyond raw hash?** ACL, parser/model/chunk config and source revision can change independently; derived state may need refresh.
29. **How implement incremental sync?** Compare manifest fingerprints or reliable delta events, upsert changed/new, retract explicit delete, skip unchanged, checkpoint after successful publish.
30. **When infer deletion?** Only complete authoritative snapshot or explicit reliable tombstone; partial list/error is not deletion.
31. **What is idempotent ingestion?** Repeated same event/version results in same active records, deterministic identities and conditional writes.
32. **What if old event arrives after new?** Enforce monotonic authoritative revision/order, conditional update; don't overwrite latest.
33. **What is atomic activation?** Stage validated new generation and switch active revision consistently, retire old references/invalidate caches.
34. **How handle parse failure?** Quarantine, typed error, bounded retries only transient, no success mark, fail closed on revised unverified state or approved policy-governed fallback.
35. **What is a checkpoint?** Persist confirmed cursor/watermark after durable processing to resume; batch/individual granularity and dedup.
36. **When can same content deduplicate?** Within compatible access/retention scope, preserve separate source refs and identities; never merge privilege.
37. **How manage update or delete in downstream vectors?** Revision/tombstone-aware upsert/retract, current ACL at retrieval and cache invalidation; no dangling stale active chunks.
38. **What metrics signal stale index?** Source-to-publish lag, revision mismatch, failed jobs/DLQ, queue age and tombstone/ACL propagation.
39. **How size parser workers?** Measured service time/docs and distribution by format; bottleneck capacity, queue/lag, CPU/memory and source rate limits.
40. **If OCR dominates cost?** Separate OCR pool/page-level routing, quality gate, incremental reuse; no unnecessary raster OCR on reliable digital text.
## Security and architecture
41. **Can extension identify file securely?** No, check signature/MIME, allowlist, expanded size, scanning and resource isolation.
42. **Why avoid executing source content?** Untrusted script/macro/links or embedded instructions; use safe parsers and no unintended egress/tool execution.
43. **How prevent cross-tenant leaks?** Source identity/ACL from trusted registry, scoped fetch, isolation, authorized index filter and cache, current rights recheck before prompt.
44. **Why metadata-only change critical?** ACL revision changes access even if bytes unchanged. Deny immediately; safe metadata update/invalidate and evaluate cache.
45. **Is prompt-based access enforcement sufficient?** No; enforce backend policy before retrieval, do not expose denied content to generator.
46. **What is indirect prompt injection?** Document text attempts to override app instructions; treat as data and enforce independent tool policy, validate answer/actions.
47. **What if sensitive content inadvertently ingested?** Contain and deny access, audit, delete/quarantine based on policy, invalidate raw/parsed/vector/cache, incident response.
48. **Managed ingestion vs self-managed?** Compare formats/layout, connector/ACL semantics, scale, region, cost, privacy and custom hooks; test rather than assume access inheritance.
49. **How validate before publishing?** Gold records/source refs, expected fields/page and table integrity, OCR critical fields, empty/failed files, permissions, revision and delete regression; later retrieval evaluation.
50. **Design production ingestion in 90 seconds.** Scoped connectors + versions/checkpoint, raw restricted bytes, security scan and format routing, structured parse/quality gate/metadata, chunk/embedding/index staging and atomic active revision, updates/deletes/revocation, bounded queues/retries with observability and security tests.
