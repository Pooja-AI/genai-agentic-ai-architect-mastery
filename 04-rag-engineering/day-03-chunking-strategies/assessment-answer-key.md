# Answer key — Day 03
Score partial credit for correct components.

1. (4) Retrieval units from parsed content (2); tokenization converts text to token IDs (2).
2. (4) Small: fragment evidence (2); large: topic dilution/context cost (2).
3. (4) Protect cross-boundary evidence (2); duplicate vectors/token processing and redundant retrieval (1+1).
4. (4) Prefer structural delimiters (1); recurse/fallback on oversized units (2); merge/bound size and keep spans (1).
5. (4) Semantic chunking determines segmentation (2); semantic retrieval compares query against existing units (2).
6. (6) S=400 (2); N=1+ceil(2500/400)=8 (2); indexed tokens=3000+7×100=3700 (2).
7. (6) 1/(1−0.25)=1.333 (3); approximate for large T fixed windows, tail effects/variable chunks differ (3).
8. (6) a·b=0.6 -> distance 0.4 (2); b·c=0.8 -> 0.2 (2); split a/b only at 0.3 (2).
9. (6) 500,000×1,536×4=3,072,000,000 bytes=3.072 decimal GB (4); excludes ANN graph, text/metadata, replicas (2).
10. (6) B=11,384 (3); proposed evidence 6×1,800+600=11,400; exceeds by 16 (3).
11. (10) Java AST method/class (2); POM complete dependency XML + management links (2); PDF section and page (2); keep source/revision/ACL/locators (2); hard token cap and structure-aware fallback (2).
12. (10) Reject wrong role/revision (3); current server-side ACL checks on child/parent (3); stable dedup and lineage (2); context budget and valid citation (2).
13. (10) Inspect overlap and near-duplicate patterns (2); reduce overlap/tune size (2); dedup compatible spans or parents (2); annotated relevance and context-budget comparison (2); cost and latency (2).
14. (10) Frozen corpus, held-out labeled queries (2); same model/policy/retrieval settings and context budget (2); span recall/MRR (2); answer faithfulness/citations/no-answer (2); index size, latency and ingestion spend (2).
15. (10) New parser/chunker/embedding manifest and IDs (2); backfill versioned index with idempotent writes/deletions (2); current ACL throughout (2); shadow validation and atomic alias change (2); rollback within authorized retention and no stale evidence (2).

85–100: ready for high-depth interview practice. 70–84: revisit weak areas. Below 70: repeat lab and teach back.
