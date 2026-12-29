# Optional AWS and serving optimization guide (conceptual, not executed)
Read official Bedrock Knowledge Bases query configuration and reranking docs
linked in learning-notes.md. Experiment in approved sandbox with:
- Same query/test set, different candidate count and rerank count.
- Metadata filter from trusted tenant/revision scope.
- Compare actual retrieved IDs and token count, not only generated answer.
- Profile warm/cold, cache hit/miss, p95/p99 and model usage.
- Verify ACL/citations and source revision before passing any evidence to model.
- Set bounded timeouts, quotas and spending controls; do not expose credentials.

ANN index tunables depend on database/engine. Compare approximate top K against
exact scoped search, then evaluate user relevance. Tune efSearch/nprobe and
compression only with representative quality/cost/latency tests. Do not assume
provider prefix cache is application response cache or available on every model.
No cloud resources, live model or actual prices are used in the offline lab.
