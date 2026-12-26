# Day 02 — worked ingestion calculations
## 1. Incremental versus full sync
Previous 100,000 docs. New 200, changed 300, deleted 100 (disjoint), unchanged 99,600? Check: previous = changed300+deleted100+unchanged99,600 = 100,000. Current = 99,600+300+200 =100,100. Reparse 500 documents, retract 100 deletes, skip 99,600. If mean 2,000 embedding-input tokens/doc after chunking: full current 200,200,000 tokens; incremental 1,000,000 tokens. Approx 99.5% token reduction vs full under assumptions. Metadata-only updates may avoid embedding if content/config unchanged and access update applied safely.
## 2. Throughput/backlog
50,000 docs, average 0.5s parser job service time, 8 independent CPU workers, ideal throughput 8/0.5=16 docs/s, makespan 50,000/16=3,125s≈52.08 min. If OCR is bottleneck: 5,000 scans, 2s/page ×3 pages=6s/doc, 4 OCR workers -> ideal 0.667 doc/s, 7,500s=125min. Not summed for parallel pipelines; actual scheduling, memory, IO, retries, rate limits and variance matter.
## 3. Queue
Incoming 20 docs/s, sustainable parse16 docs/s for 120s, backlog increase (20−16)*120=480 docs. After arrivals drop to12/s, net drain4/s ->120s. Bound queue and backpressure/scheduling; lag and age matter.
## 4. Extraction quality
100 labeled critical fields, 95 match authoritative source, 3 incorrect, 2 missing -> exact-match coverage 95%, 5% failed/missing; report table/OCR/format slices and distinguish missing vs incorrect. Character error rate (S+D+I)/N; 6 substituted, 2 deleted, 2 inserted characters over 200 reference chars = 10/200=5%. For version "6.2.10" vs "6.2.19", one wrong digit can be unacceptable even if CER low.
## 5. Raw/parsed/later embedding storage
100,000 docs ×250 KiB = 25,000,000 KiB≈23.842 GiB raw. Parsed ~20 KiB/doc =1.907 GiB. Later 10 chunks/doc ×768-d FP32 ×1M =3,072,000,000 B=2.861 GiB raw vectors. Not an actual cost quote; include index links, metadata, text duplicates, object versions, retention, replicas and overhead separately.
## 6. Format cost as hypothetical
2M embedding tokens at illustrative $0.10/M=$0.20; 20k OCR pages at assumed $0.002/page=$40. No actual service pricing: measure actual contract and workload. Reprocess changed files only; policy changes must propagate even though embeddings may be reusable.
