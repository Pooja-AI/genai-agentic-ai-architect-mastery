# Capstone — enterprise GenAI and Java dependency remediation platform
## Requirements
A private enterprise assistant answers authorized documentation/repository questions and proposes Java 21/Maven dependency upgrades. Separate interactive responses from long builds. Input task includes approved repository/branch and dependency. Verified outcomes: correct discovery of direct/transitive/parent-managed dependencies, validated patch, deterministic build/test evidence, a single authorized PR, redacted audit report. LLM cannot approve its own write. RAG for current docs/policies; fine-tune only if measured recurring behavior gap warrants it. Select decoder-only instruction model with evaluated tool/schema/coding skill, retrieval encoder/reranker as separate components. No real production traffic or GPU benchmark is assumed.

## Whiteboard
```text
User/service -> API Gateway (SSO, quota, tenant ID)
    -> Durable orchestration / task state
        |-- ACL retrieval -> embeddings + source docs -> citations
        |-- Model gateway -> approved router -> warm GPU inference pools
        |                                      zone A | zone B | zone C
        |-- Tool policy (schema, scope, approval) -> isolated workers
              read: discovery/Maven tree
              propose: deterministic patch + isolated build/test
              approve: exact diff, repo, branch; invalidate on change
              execute: branch/commit/push/PR with operation ledger
        -> status/stream, audit, eval metrics, rollback controls
```
Async queue for repository batches; build workers CPU/storage scale separately. No GPU occupied while waiting for builds. Model runtime tokenizer, prompt prefill K/V, sample first token; cache decode; continuous batching and paged cache. Evaluate GQA, quantization (tool quality regression!), prefix caching isolated by trust, chunked prefill and output/context limits; flash kernels for supported models. Durable workflow checkpoints outside KV, stable operation keys, conditional state updates; ambiguous writes reconcile remote before retry. Tool ACL and human approval enforced external to model. Treat retrieved repository text as untrusted; isolate build sandbox and scoped credentials. Protect inference and admin endpoints.

## Worked sizing
3 tasks/s ×4 average calls including planned retry traffic =12 req/s; mean1200 input,150 output tokens =>14,400 and 1,800 tok/s offered. Actual distribution differs. Hypothetical benchmark2.5 good req/s per replica at target workload, reserve20% ->2 planned good req/s; six survive =>3/zone, 9 across 3 zones. If TP=2, 18 GPUs. Target short traffic P95 TTFT≤1s, P95 TPOT≤50ms, 99% valid attempts successfully completed, quality separately ≥95% verified tasks (illustrative); define long-workflow targets separately. Weights example 8B BF16 14.9 GiB plus KV raw .5 GiB per 4096 cached positions at L32/GQA8/Dh128. Runtime and headroom require profiling; not production sizing certification. Separate latency-critical pool/batch capacity; queue/token admission, per-tenant budgets, bounded retries, timeout/cancel, ready/warm replicas. HPA and GPU nodes separate, account for cold loads. DR/RTO/RPO policy and failure test; cross-region fallback only approved.

## Model lifecycle and proof
Gold datasets for dependency mediation, code changes, build evidence, no unauthorized actions; retrieval permissions, injection, structured output, duplicate timeout and cache isolation tests. Baseline same model/tokenizer/template/engine/precision/hardware/arrival/prompt/output and cache conditions, p95 TTFT/TPOT, valid success, goodput, GPU and KV, end-to-end task traces; control variables. Fail zone, tool timeout, cancellation, load burst, unsafe input and candidate regressions. Canary limited cohort, hard security gates, measured quality/cost budget, rollback complete pinned bundle. Keep release and ledger compatible. Compute cost per successful authorized task including model, workers, retrieval, network, retries and overhead. Hypothetical infra 9*$2 +4=$22/hour, 10,260 successes/hour -> ~$0.002144/task if assumptions hold; not actual price.

## 90-second pitch
Requirements, traffic, quality, trust, SLO and budget first. Choose measured model and authorized retrieval. Design secure gateway/agent/model runtime and separate tool authorization, private warm replicas, durable workflow. Size using measured SLO goodput and zone-loss reserve; optimize cache/batching/precision with benchmark, isolate long jobs, apply admission and deadlines. Validate actual outputs and tool policy, idempotent actions, end-to-end traces, canary/rollback, failover and cost/success. Explain what data is assumed vs measured.
