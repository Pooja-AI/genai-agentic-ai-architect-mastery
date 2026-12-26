# Parallel fundamentals revision (10 minutes)
- ML (3 min): latency vs accuracy, validation sets, distribution shift. Why is a benchmark on synthetic random prompts insufficient to certify agent task success? Answer: measures serving workload, not correctness/generalization on representative labeled tasks.
- DL (4 min): matrix multiplication, memory bandwidth, throughput, batch dimension. Explain roofline: if AI=10 FLOPs/byte and B=1 TB/s, memory-bound ceiling ≈10 TFLOP/s under toy assumptions. Discuss why mixed precision can change quality.
- NLP (3 min): model-specific tokenization and chat template; BPE/subwords; token count and context constraints. Same string can yield different counts across tokenizers; HTTP stream chunks may hold partial or several token strings.

Repeat Day 15 KV cache, Day 16 quantization, Day 17 GQA and FlashAttention. Explain why cache dtype and weight dtype are independent and why attention still reads past K/V with caching.
