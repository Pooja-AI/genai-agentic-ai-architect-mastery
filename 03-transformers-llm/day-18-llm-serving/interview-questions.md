# Day 18 — 50 interview questions and model answers

## Fundamentals (1–15)
1. **What is LLM serving?** Delivering model inference to concurrent clients via a runtime and service layer, including admission, scheduling, streaming, resource management and observability.
2. **Is vLLM a model?** No; it loads supported checkpoints and exposes inference with a scheduler, cache manager and GPU workers. The model determines learned behavior.
3. **What happens after sending messages to a chat endpoint?** Validate/auth, apply template and tokenize, admit into queue, prefill, sample first token, repeatedly decode/sample, stream and release references.
4. **Does first output require another complete prompt pass?** No; the last prompt position's logits predict the first new token. The next forward uses that sampled token.
5. **What does KV cache store?** Layer-specific K/V states for processed token positions, not token logits or entire responses.
6. **Why is decode sequential?** Each next token depends on generated context. Requests can be processed together; speculative schemes can verify proposals in groups.
7. **Why is prefill often compute-bound?** A prompt's many positions permit efficient matrix multiplications and significant attention arithmetic; actual bottleneck depends on workload.
8. **Why is small-batch decode often memory-bound?** A small number of new tokens may require reading large weights and cached KV per iteration, lowering arithmetic intensity.
9. **Does caching remove attention reads?** No. It avoids recomputing historic K/V projections but attention still reads relevant K/V for new queries.
10. **What is static batching?** Form a cohort and hold admission until its work completes in a simple fixed scheme; unequal output lengths leave idle slots.
11. **How does continuous batching differ?** Refills eligible slots at iteration boundaries as requests finish; constrained by scheduling and memory budgets.
12. **What is dynamic arrival-window batching?** Collect arrivals for a bounded interval/max size; not necessarily iteration-level refill.
13. **Why use chunked prefill?** Contain interference from long prompts with ongoing streams. Tune chunk/token budget while monitoring first-token latency and decode cadence.
14. **Is max batched tokens the same as context length?** No; scheduler iteration token budget is aggregate, max context limits a single sequence.
15. **Does streaming make the model generate faster?** Not inherently. It makes first output visible earlier and permits incremental consumption/cancellation.

## Memory and optimization (16–28)
16. **What is PagedAttention?** Block-based KV mapping allowing physical blocks to be noncontiguous while accessed in logical sequence order.
17. **Why does paging help?** On-demand allocation and shared full blocks can reduce reservation waste/external fragmentation; final blocks still have internal waste.
18. **Map token 41 with block size 16 and physical table [2,7,4].** Logical index 2, offset 9; physical block 4.
19. **How many 16-token blocks for 41 tokens?** ceil(41/16)=3 blocks, 48 slots, 7 unused.
20. **When do two sequences share blocks?** Only if prefix identity and relevant config/trust match and blocks are resident; use refcounts, immutable full prefix, copy-on-write if state must change.
21. **What happens at completion?** Release ownership; zero-reference blocks can be reclaimed or remain cached until eviction according to policy.
22. **What causes preemption?** Capacity/scheduler pressure; unfinished work may be interrupted and its state recomputed/restored, affecting latency.
23. **FlashAttention vs PagedAttention?** FlashAttention reduces attention IO via tiles; PagedAttention organizes cache blocks. Distinct but can coexist depending on supported backend.
24. **What is automatic prefix caching?** Reuses compatible cached full prompt prefix KV blocks; not a semantic response cache.
25. **Can an identical paragraph in the middle of a different prompt be reused as an identical prefix?** Not normally; previous context changes K/V and prefix identity.
26. **Calculate 32 layers, 8 KV heads, 128 head dim, BF16: KV per token.** 2*32*8*128*2=131072 bytes =128 KiB.
27. **How much raw KV for 8 sequences of 8192 tokens each?** 8*8192*128 KiB=8 GiB, ignoring sharing/overhead.
28. **Does INT4 weight quantization imply INT4 KV?** No; KV precision is separate. Check metadata/non-quantized weights and quality.

## Metrics, capacity and performance (29–40)
29. **What is TTFT?** Client send to first streamed output; includes queue, prefill and transport plus other overheads.
30. **What is TPOT?** For N>1 and last-token endpoint, (last-first)/(N-1), averaged per request. Single-token TPOT is undefined.
31. **TTFT=.7s and 101 tokens at TPOT=.025s: E2E?** About .7+100*.025=3.2s if no trailing overhead.
32. **ITL vs TPOT?** ITL records gaps between streamed events; TPOT is per-request normalized by output token count; event chunks may contain multiple tokens.
33. **Server reports 600 output tokens/s and 20 concurrent sequences. Is each user guaranteed 30 tokens/s?** No; rates vary by admission, lengths, scheduler, workloads and hardware. 30 is an equal-share arithmetic illustration only.
34. **Define goodput.** Successful requests satisfying defined SLOs per observation time; include failures and misses in attainment denominator.
35. **Why not optimize throughput alone?** More batching can increase tail latency and errors, lowering goodput and user experience.
36. **What does P95=1s TTFT mean?** The 95th-percentile TTFT is 1s for defined population/window and estimator; does not imply all requests are within 1s.
37. **Can P95 E2E be computed by summing P95 queue/prefill/decode?** No. The slow requests for separate components may differ; measure end-to-end distribution.
38. **At stable 6 req/s and average 3s residence, what is average in-flight?** L=6*3=18 by Little's law; not a peak or a replica limit.
39. **How assess GPU capacity?** Weight + KV + activations/runtime/graphs/metadata + margin; check startup profiling and actual peak context/mix; not just parameter count.
40. **What determines speculative decoding speedup?** Draft cost, acceptance, target verification efficiency, load, hardware, state memory and correctness algorithm; benchmark it.

## Architect-level (41–50)
41. **When use replication vs tensor parallel?** Replicate if model and target context fit single device and you need independent capacity; shard via TP if model needs multiple GPUs or measured latency benefits justify communication.
42. **Tensor vs pipeline vs expert parallel?** TP splits within layers; PP splits layer groups; EP distributes MoE experts. Distinct communication patterns and tradeoffs.
43. **How handle P95 TTFT spikes with normal TPOT?** Trace queue, preprocessing and prefill; adjust admission/long-prompt isolation, cache prefix or scale. Verify distribution and errors.
44. **What if ITL spikes whenever long prompts arrive?** Try chunked prefill and isolate workloads; measure TTFT tradeoff, fairness and goodput.
45. **What if GPU becomes OOM on bursts?** Bound token admission, limit context and in-flight sequences, size overhead, cache precision/compatible weights, scale/reroute. Avoid merely retrying into overload.
46. **How design secure multi-tenant serving?** TLS authenticated gateway, scoped model access, quotas, private inference/metrics endpoints, server-controlled cache namespace, isolation, redacted logging; model output cannot grant tool permission.
47. **How measure prefix cache benefit fairly?** Fixed input/output lengths and sampling; compare cold/warm same-prefix workload and unique prefix controls; track reused tokens, TTFT, eviction and goodput.
48. **How prevent duplicate side effects in agents after timeout?** Durable workflow state and idempotency keys, explicit confirmation for writes, retry policy distinguishing partial output and completed actions, reconcile with external system.
49. **When use disaggregated serving?** If separate sizing and reduced prefill/decode interference outweigh KV transfer and scheduling/network cost; benchmark co-located baseline.
50. **Design an enterprise agent serving platform in 60 seconds.** Define quality/workload/SLO, secure API gateway and model router, isolated interactive/batch pools, profiler-sized KV/weights, paged cache + scheduler + safe prefix reuse, capacity and backpressure, tracing/goodput and canary rollback, separate authorized tool workflows. Prove on representative load and failures.
