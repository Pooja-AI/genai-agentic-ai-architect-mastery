# Day 06 — Mathematical intuition

## Raw vector capacity
N vectors × d dimensions × b bytes/coordinate. At 10M ×768 ×4(float32)=30.72GB decimal≈28.61GiB. 3 replicas total (including primary) ->92.16GB raw replicated bytes. Excludes metadata, graph, logs, text, replication overhead, compaction and backups. Float16 halves raw bytes if supported; recall may change. 4 equal disjoint shards ->7.68GB raw unique vectors/shard; RF=3 ->12 shard copies and 92.16GB aggregate. Not a server memory recommendation; RAM vs disk and partition skew matter.
If metadata average 500 bytes/vector, 10M×500=5GB logical extra before engine overhead/replicas. Index memory depends on engine/config, not universal multiplier. Model/tokenizer overhead not included.

## Throughput and freshness
1M chunks at 500 chunks/s =2,000s≈33.33 minutes in ideal steady state (no parsing, throttling, retries, indexing, lag). For daily updates of 100,000 chunks, 10/s ideal average=10,000s. Capacity > arrival rate for stable queue; bursts/backpressure and worker failure need headroom. Measure durable acknowledgement and searchable visibility separately.

## Shard top-k merge proof
For disjoint S_i scored under one metric/snapshot, if x not in local top-k then k records in its shard outrank it. Therefore x cannot be global top-k (same total tie order). Merge S local result lists, at most S×k candidates; sorting O(Sk log(Sk)), heap merge may reduce cost. For 4 shards k=10 up to40 candidates, not 40 unique results from replicas. If ANN local search approximate, global approximate. Missing shard means incomplete result; explicitly flag or fail. Cross-shard identical scores require stable tie-break and comparable scores.
Tail latency: in parallel fanout, end-to-end ≈ slowest shard + coordinator overhead (not average). If independent shard completion probability within target t is .99, all 4 finish within t with probability .99^4≈.9606; independence is simplified illustrative assumption.

## Replication and quorum
RF=3 copies. Under a simple quorum system where R and W count replicas and N=3, R=2,W=2 => R+W>N, so read/write quorums intersect. This only establishes overlap; protocol, concurrent writes, timestamps/leader, failure semantics matter. Not a proof of linearizability. Replicas not backups. RPO/RTO from requirements.

## Filter selectivity
N=10M, tenant eligible fraction f=.01 ->100k candidates if perfect metadata partition/filter. Exact dot work ~100k×768=76.8M multiply-adds vs7.68B unfiltered (scoring only). Index lookup, I/O, metadata evaluation and routing cost remain. If globally retrieve k=20 with random independent 1% eligibility, expected eligible=.2, thus post-filter can miss candidates. Real ranking/filter distribution not independent.

## Evaluation
Exact filtered top-k baseline under same embedding snapshot/metric. ANN recall=intersection(approx, exact)/size(exact eligible top-k); if none, track empty case. Gold relevance recall=intersection with judged relevant / number gold. Measure both. Capacity estimate plus p95 latency, QPS under concurrent writes, freshness lag, error/retry, index build, completeness and security tests.
