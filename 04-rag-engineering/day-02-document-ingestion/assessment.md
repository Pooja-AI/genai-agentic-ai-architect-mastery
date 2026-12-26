# Day 02 mock assessment — 15 questions /100 marks
40–60 minutes, target 85/100. Separate answer key.
## A. 10 × 4 =40
1. Which operation happens before chunking? A) Generation B) Parsing and preserving structure C) Decoding D) Reranking
2. Image-only PDF requires which technique for text? A) Cosine B) TF-IDF C) OCR or image-aware extraction D) DPO
3. Why retain table headers? A) Preserve meaning of row values B) Increase vocabulary C) Reduce parameters D) Disable ACL
4. Which is true of DOCX? A) Fixed page refs always available from paragraphs B) No tables C) Source of truth always vector DB D) Document order of paragraphs/tables matters
5. Best CSV parsing? A) Split all commas B) Use CSV-aware dialect/quote parser C) Decode as image D) Concatenate all rows
6. Same raw bytes, changed ACL. Action? A) Ignore B) Ignore until model refresh C) Immediately enforce new ACL and propagate metadata/cache changes D) Trust prompt
7. A connector fails midway through a listing. Can missing items be deleted? A) No, incomplete not proof of deletion B) Yes, all missing C) Yes, after changing temperature D) Always delete entire tenant
8. Why deterministic record IDs? A) Increase model depth B) Improve OCR by themselves C) Remove access control D) Idempotent upsert and traceability
9. Word-level OCR result misreads 6.2.10 as 6.2.19. Best? A) Accept due to low average error B) Validate critical field against authorized authoritative evidence C) Let generator guess D) Ignore source
10. What is secure file ingest? A) Execute macros B) Trust extension only C) Type/size/scan/isolation/ACL/validation defense in depth D) Prompt-based filter only
## B. 3 ×10=30
11. Previous 100k docs: 200 new, 300 changed, 100 deleted disjoint; mean 2000 embedding tokens/doc. Compute current/unchanged docs, reparse count and full vs incremental token load and percent reduction. Why ACL-only update cannot be ignored?
12. 50k docs, 0.5s/doc, 8 independent workers. Calculate ideal throughput and makespan. 5k scanned docs, 3 pages each, 2s/page, 4 OCR workers: throughput and time. Why actual throughput differs?
13. 100 golden fields: 95 correct, 3 wrong and 2 missing. Calculate exact-match coverage and failures; also compute CER for 6 subs, 2 deletes, 2 insertions over 200 chars. Explain why CER not suffices for policy/version field. 100k docs×250 KiB raw size in GiB?
## C. 2 ×15=30
14. Design enterprise Java remediation knowledge ingestion from PDF/Word, HTML, Git, JSON/CSV. Include source IDs/version/ACL, file-specific processing, OCR and row structure, canonical record, incremental updates/delete, exact structured dependency search, safety and freshness/quality metrics.
15. Incident: a source connector fails halfway, many documents disappear from partial results, new ACL metadata denies prior role, parser can't read revised PDF, stale policy still returned. Prioritize containment, current authorization and stale handling, reconciliation and typed quarantine, idempotent recovery, cache/index validation and monitoring.
