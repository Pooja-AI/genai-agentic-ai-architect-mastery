# Day 02 assessment key and rubric
A: 1 B, 2 C, 3 A, 4 D, 5 B, 6 C, 7 A, 8 D, 9 B, 10 C. 4 marks each.
B:
11. Current100,100 (1), unchanged99,600 (1), reparse500 plus retract100 (2), full200,200,000 tokens (2), incremental1,000,000 (1), reduction (1−1m/200.2m)*100≈99.50% (1); ACL changes must deny promptly and update metadata/cache, re-embedding optional only safe (2).
12. ideal16 docs/s (2), 3125s≈52.08min (2); OCR service6s/doc, 4/6≈.667 docs/s (2), 7500s=125min (2); variable layout/IO/queue/CPU/memory/worker/rate limits (2).
13. 95% exact coverage and 5% failures/missing (2), CER10/200=5% (2), critical exact versions/negation/table integrity can fail despite low CER, validate source (3); 25,000,000 KiB/1,048,576≈23.842 GiB (3).
C:
14. Scoped connector/registry raw version, type and provenance (3); PDF native/OCR, DOCX ordered table headers, HTML structure/JSON allowlist/CSV quotes+Git paths (4); canonical schema and trust metadata (2); incremental manifest/idempotent/tombstone and ACL propagation (3); exact Maven source not retrieval guess (1); quality/freshness/queue/security tests (2).
15. Immediately deny revoked access, contain stale/affected route + audit (3); no inferred deletes on partial listing, retain authorized known state with current policy, retry/reconcile (3); quarantine failed revised source, conservative no stale use without policy (3); idempotent version checks/stage/activate/retract/cache invalidate (3); verify current rights/versions, negative tests and lag/errors/DLQ alerts (3).
Score ____/100. ≥85 strong foundation; 70–84 review gaps; <70 repeat lab. Fix authorization/source integrity failures regardless of aggregate.
