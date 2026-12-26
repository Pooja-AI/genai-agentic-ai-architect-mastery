# Day 18 — Mock assessment (100 marks)
**Time: 60 minutes. Target: 85/100.** Attempt without notes, then check `assessment-answer-key.md`.

## Section A: 10 questions × 4 marks = 40
1. Which runtime stage usually creates context K/V and last prompt logits? A) Prefill B) Detokenization C) Retrieval D) HTTP gateway
2. What happens in continuous batching? A) Always process one user B) Replace eligible completed sequences across iterations C) Pad every request to context maximum D) Cache responses by keyword
3. Which statement about PagedAttention is correct? A) Eliminates all memory use B) Is quantization C) Maps sequence KV through block tables D) Changes model weights
4. Which operation primarily benefits from exact-prefix reuse? A) Every future decode step equally B) RAG search C) Network authentication D) Recomputed prefill for shared cached tokens
5. 32 layers, 8 KV heads, 128 head dim, 2 bytes/element. Raw bytes/token? A) 32768 B) 65536 C) 131072 D) 262144
6. TTFT=0.5s, 51 tokens, TPOT=20ms. E2E with no trailing overhead? A) 1.0s B) 1.5s C) 1.52s D) 2s
7. Which metric counts requests meeting SLOs per unit time? A) Goodput B) GPU utilization C) P99 D) Parameter count
8. Which claim about batching and latency is valid? A) Higher batch always improves TPOT B) Higher batch always lowers cache use C) Throughput and tail latency may trade off D) Batching changes trained weights
9. What does tensor parallelism distribute? A) User identity B) In-layer model tensor computation C) Prompt text across users D) Retrieved documents
10. If N=1 generated token, what is TPOT from (last-first)/(N-1)? A) 0 B) 1 C) TTFT D) Undefined

## Section B: 3 × 10 = 30
11. Block size 16, sequences 17,31,50 tokens. Find per-sequence block counts, total allocated positions, used, waste, occupancy. Explain one remaining KV memory cost not shown.
12. For 8B decimal parameters BF16, a 24 GiB accessible GPU, 3 GiB reserved other memory and 128 KiB/token KV, compute weight GiB, approximate residual GiB, ideal block-rounded capacity with 16-token blocks, and maximum unshared 4K requests by memory only. State why real concurrency may differ.
13. During a 10-second window, 20 attempts, 18 successful completions, each with 50 output tokens; 15 meet both TTFT/TPOT SLOs. Calculate successful request/s, successful output tokens/s, goodput, attainment and fraction not completed successfully. State what to report if two were still running rather than failed.

## Section C: 2 × 15 = 30
14. Design a model serving service for an enterprise agent with 4 requests/s, short-prompt P95 TTFT ≤1s and P95 TPOT ≤50ms, approved repository-write tools and mixed long-context jobs. Benchmark indicates 1.6 SLO-good req/s per replica. Size replicas with one-replica failure tolerance and specify serving runtime, admission, observability, tenant/tool protection and failure/canary handling. State assumptions.
15. Incident: throughput is rising but P95 TTFT and ITL worsen when long prompts arrive; prefix cache hit rate falls and block preemptions increase. Propose hypotheses, metrics/traces, a controlled experiment and prioritized mitigations including tradeoffs and rollback criteria. Avoid claiming all issues have one cause.
