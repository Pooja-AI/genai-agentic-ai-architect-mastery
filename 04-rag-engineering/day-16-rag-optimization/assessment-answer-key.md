# Answer key
1 C — remove noise without losing evidence.
2 B — search exploration breadth.
3 C — candidate set limits reranking.
4 D — reuse prefix computation.
5 B — similarity is not equivalence.
6 C — 20/30.
7 B — immediate authorization/revision check/invalidation.
8 C — max(90,110), plus overhead in reality.
9 C — measure end-to-end, not summed percentiles.
10 B — quality and cost together.
5 points per correct answer.

11 (10): 17.6 words saved (2), 28.62% savings (2), ratio 61.5/43.9≈1.40 (2);
word proxy not actual tokens (2); authored fixture/independent quality and
latency tests needed (2).
12 (10): 3+.7*10+.3*100=40ms (4); p95 may include slow misses and other
stages (2); key principal/scope/revision and policy/index/retriever/query/K
(4).
13 (10): baseline .008+.004=.012 (3); new .005+.004+.0015=.0105 (3);
relative reduction .0015/.012=.125 =12.5% (3); hypothetical, other costs (1).
14 (10): Little's Law L=50*.4=20 (3); speedup=1/(.8+.2/4)=1.1765 (4);
mean steady state, throughput requests/sec vs elapsed per request, queue/limits (3).
15 (10): bounded route & ANN/rerank (2); scoped versioned exact cache (2);
TTL/invalidation/recheck (1); complete source-anchored bundles (1);
independent quality and security gates (2); end-to-end p95/cost/load and
canary/rollback (2).

Self-study rubric: 90–100 strong; 75–89 revisit gaps; 60–74 repeat lab;
below 60 revisit foundations. Not a certification score.
