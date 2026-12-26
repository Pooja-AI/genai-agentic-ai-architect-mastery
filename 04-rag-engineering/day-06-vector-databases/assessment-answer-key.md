# Day 06 answer key
1. (4) Encoder maps text to vector (1); index accelerates similarity (1); DB manages vectors/metadata/lifecycle/persistence (2).
2. (4) Group with vector config (1), ID+vector record (1), metadata payload (1), model/metric/dim contract (1).
3. (4) Upsert insert/update (1), update changes fields (1), replace full record/source generation per policy (1), delete remove/tombstone (1).
4. (4) Pre/integrated filter eligible before top-k (2); post-filter may miss eligible; authenticated scope and canonical reauth (2).
5. (4) Shard portions data (1); replica copy (1); backup independent historical recovery (2).
6. (6) 30.72GB unique (3), 92.16GB raw replicated (2); excludes other overhead (1).
7. (6) ≤40 (2); any item outside local top k has k better in disjoint shard (3); same score/tie/snapshot (1).
8. (6) 2,000s=33.33m (4); parsing/network/retries/index/freshness omitted (2).
9. (6) 2+2>3 => intersection (3); not sufficient guarantee of linearizability/concurrent write ordering (3).
10. (6) 100k eligible (2); 76.8M multiply-adds (2); 7.68B unfiltered (2).
11. (10) IDs/version & locator (2); tenant/ACL/model (2); atomic source snapshot or publish manifest (2); monotonic immutable events/tombstones (2); reconcile stale/caches/parents (2).
12. (10) Assess workload and relational workload (2), exact lexical/artifact filters (2), compare library vs DB/manage ops (2), security/region/licenses (2), gold relevance/latency/cost (2).
13. (10) Authentication/trusted policy (2), isolation and secure filters (2), parent/citation/cache reauth (2), revocations/deletes (2), negative tests (2).
14. (10) estimate bytes + overhead (2), disjoint shards and RF (2), merge/completeness (2), consistency/lag (2), backups RPO/RTO/fault domains (2).
15. (10) separate v2 model/index (2), backfill and manifests (2), shadow quality/security/latency (2), atomic query+index route (2), safe rollback/reconcile current ACL (2).
85–100 strong; 70–84 target gaps; below 70 repeat lab.
