# Module 03 Final Architect Assessment — 40 questions, 100 marks
**Time: 90 minutes | Target: 85/100 | Attempt without notes.**
Section A 30 single-choice questions × 1 = 30; B 8 worked questions × 5 = 40; C 2 system designs ×15 =30. Record answers privately. Do not open answer key until complete.

## A. Concepts (30 marks)
1. What is vocabulary size? A) Number of layers B) Number of distinct token IDs C) Total model weight scalars D) Number of attention heads
2. A common BPE tokenizer builds merges based on what? A) Frequent adjacent symbol pairs B) Embedding cosine alone C) GPU cache occupancy D) Output token temperature
3. In [B,T,d] embedding tensor, d means: A) Context window B) Vocabulary C) Vector width D) Number of GPU replicas
4. Which operation characterizes RoPE? A) Scale V by temperature B) Add fixed bias to vocabulary C) Quantize embedding rows D) Rotate projected Q/K by position
5. Why scale QKᵀ by sqrt(Dh)? A) Stabilize score scale as head dimension grows B) Increase sequence length C) Compress weights to INT8 D) Avoid learning Wq
6. What axis does attention softmax normalize? A) GPU index B) Layer index C) Key positions per query/head D) Vocabulary IDs
7. In causal self-attention, which positions are masked for query position t? A) All past B) Future positions >t C) Current only D) All valid tokens
8. Cross-attention queries and K/V typically come from: A) Always same token B) Random vocabulary IDs C) One scalar per head D) Target stream and encoder/source stream
9. Which stage performs position-wise nonlinear transformations? A) FFN B) Mask C) Tokenizer D) Cache allocator
10. Which architecture is typically best starting point for open-ended autoregressive generation? A) Linear SVM B) Encoder-only MLM C) Decoder-only language model D) Untrained vector index
11. What is T5's common architecture? A) Decoder-only B) Encoder-decoder C) Expert router alone D) Static embedding table
12. Why shift labels during causal pretraining? A) To store embeddings B) To increase vocabulary C) To bypass softmax D) To predict next token from previous context
13. Perplexity is: A) exp(mean negative log-likelihood) B) 1−accuracy C) Number of layers D) Reciprocal of cache length
14. What does LoRA freeze in its usual formulation? A) Training examples B) Adapter weights C) Pretrained base weights D) Loss function
15. What is QLoRA? A) All tensors always trained in INT4 B) Quantized frozen base and trainable low-rank adapters C) KV cache only D) Reward model
16. Which approach supplies changing enterprise facts without updating weights? A) RAG with authorized retrieval B) Full fine-tuning every query C) Increase temperature D) Add beam width
17. DPO original objective typically uses: A) A vector database B) Greedy-only decoding C) Unlabeled image data D) Chosen/rejected responses relative to reference policy
18. A lower positive temperature usually: A) Enlarges vocab B) Sharpens token probability distribution C) Increases number of layers D) Creates KV cache
19. Top-p sampling selects: A) Exactly p tokens B) Random sample of GPUs C) Smallest ranked set reaching cumulative probability p D) Maximum hidden coordinates
20. Where can first generated token logits come from? A) Last prompt position during prefill B) External DB only C) Always second complete prompt pass D) KV cache alone without LM head
21. What does KV caching avoid? A) All attention to older tokens B) All model weight reads C) Future token dependency D) Recomputing earlier K/V representations during generation
22. With BF16 weights, is cache automatically BF16? A) Always B) Depends on KV dtype configuration C) Always 4-bit D) Cache stores labels only
23. Which architecture has one shared KV head? A) MHA B) Encoder-decoder C) MQA D) MoE
24. What does FlashAttention primarily optimize? A) Attention IO/memory materialization B) Authorization C) Number of experts D) Token vocabulary
25. Is dense FlashAttention quadratic arithmetic unchanged in T? A) No, all attention linear B) No, only embeddings C) Depends on tenant policy D) Yes, tiled exact dense attention still computes pairwise interactions
26. MoE top-2 of 8 means: A) Two full standalone chatbots B) Two expert FFNs selected per token per applicable layer C) Two tokens per prompt D) Two GPUs always
27. PagedAttention maps: A) User groups to tool permissions B) Raw text to embeddings C) Logical KV blocks to physical blocks D) Preferences to reward values
28. Continuous batching permits: A) Refill active slots across iterations B) GPU weight training C) All prompts unbounded D) No request scheduling
29. Which metric measures successful requests meeting defined latency SLOs per time? A) Vocabulary B) Queue depth C) GPU memory D) Goodput
30. Which is safest after a PR-create timeout with unknown result? A) Blindly retry B) Reconcile operation with remote state using persisted operation identity C) Let LLM guess D) Disable approval

## B. Mathematical / implementation reasoning (40 marks; 5 each)
31. Model V=32,000,d=4096,Hq=32,Hkv=8; batch=1,prompt length=4. Compute embedding parameters, Dh, group size and Q,K,V,score shapes (use [B,H,T,Dh]).
32. q=[1,0], K=[[1,0],[0,1]], V=[2,4], Dh=2. Compute scaled scores, normalized attention weights and output. Why is softmax along keys?
33. Two next-token correct probabilities .8,.5. Compute mean cross-entropy and perplexity. For a 4096×4096 weight with LoRA rank8, compute trainable parameters and percentage of original. Why not compare perplexity across incompatible tokenizers?
34. Logits [2,1,0,-1], T=1, top-p=.8. Compute original softmax (approx), kept tokens and re-normalized probabilities. Contrast top-k=1. Does this change trained weights?
35. Model L32,Hq32,Hkv8,Dh128,BF16 KV, cached context4096. Compute KV bytes per token and GiB/request. Compare raw MHA and MQA at same geometry; 16-position blocks, sequence70: slots + unused.
36. 8B dense params BF16 and 24 GiB GPU; hypothetical 3 GiB runtime reserve, KV=128 KiB/token. Compute raw model GiB, residual, 16-token block-rounded slots, maximum independent 4096-position sequences by memory only. Explain caveat.
37. First token arrives .8s, 201 output tokens, mean subsequent gap .03s, no trailing overhead. Calculate E2E and per-sequence approximate decode rate. In 10-second load interval 20 attempts, 18 success, 15 SLO-good and 900 generated successful tokens: req/s, output tok/s, goodput, attainment.
38. Three tasks/s × four model calls/task, benchmark 2.5 SLO-good req/s per replica, 80% planning derate, three evenly loaded zones, tolerate one zone loss. Calculate model calls/s, surviving/total replicas. On 1M valid attempts, 99.9% success target, recent bad rate1%: allowed bad and burn rate.

## C. Architecture (30 marks; 15 each)
39. Design a private enterprise GenAI platform for interactive document Q&A and authorized Java dependency remediation (Maven builds and PRs). Discuss model architecture choice/task eval, RAG vs fine-tuning, API/model gateway, inference phases/optimizations, multi-AZ sizing using Q38, long-job isolation, independent tool policy, approval/idempotency, observability, rollback, cost and QA. Show request lifecycle and tradeoffs.
40. Production incident: long prompts increase TTFT and TPOT, KV preemption rises, throughput rises but goodput falls; a candidate quantized model has tool schema regressions and a cross-tenant cache concern. Diagnose causes using metrics/traces, propose safe immediate containment then staged experiments, quality/security gates, rollback and capacity validation. Explain why FlashAttention, GQA, paging and quantization solve different problems. State assumptions and success criteria.
