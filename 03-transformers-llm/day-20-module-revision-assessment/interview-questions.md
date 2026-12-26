# Module 03 — 60 interview questions with answer models
## Foundations (1–12)
1. **What is an LLM?** A large parameterized neural model of language/token distributions; many modern LLMs use transformers and autoregressive generation.
2. **Vocabulary vs parameter count?** Vocabulary is possible token IDs. Parameters are all learned scalar weights, embeddings, norms, projections and expert weights; billions of params do not mean billions of vocabulary tokens.
3. **Does tokenizer split on spaces?** Not uniformly. Algorithm, normalization, vocabulary and language determine pieces; use exact deployed tokenizer/template.
4. **How is an embedding obtained?** Lookup row E[id] from learned V×d table, then position/context layers transform it.
5. **Does 4096-dimensional mean 4096 tokens?** No, vector width. For T tokens input tensor is B×T×4096.
6. **Token embedding vs RAG embedding?** Initial token lookup vs representation of text/chunk trained for retrieval. Contextual token state evolves per layer.
7. **How calculate cosine?** Dot divided by product of norms; undefined at zero norm; [1,2] and [2,1] have .8.
8. **Why position information?** Attention compares tokens but requires positional structure for order; causal constraints and position representations contribute.
9. **RoPE vs absolute embedding?** RoPE rotates Q/K by position with relative angle structure; learned/sinusoidal absolute positions add features to stream.
10. **How does LLM store knowledge?** Training adjusts distributed weights, not a document database; generation can be wrong. Retrieve evidence for current facts.
11. **Is bigger always better?** No, data, architecture, training, eval, latency and use case matter; choose tested model.
12. **Context vs vocabulary?** Context bounds sequence positions; vocabulary determines possible token IDs. Prompt+generation limited by context policy/model.

## Attention and model architectures (13–24)
13. **Explain Q, K, V.** Learned projections; Q matches K via scaled dot product; weighted V combines information per query.
14. **Why sqrt(Dh)?** With independent unit variance components, dot variance grows ~Dh; scaling moderates logits and softmax saturation.
15. **What axis is softmax?** Key positions for each query/head. LM head softmax across vocabulary is distinct.
16. **Causal mask?** Disallow future keys so shifted prediction cannot see future labels. Padding excludes padded positions separately.
17. **Self vs cross-attention?** Q/K/V same stream vs Q from one stream and K/V from another.
18. **32 heads and hidden4096?** Head dim128 under typical equal dimensions; Hq and Hkv may differ.
19. **Why multi-head?** Learn diverse projected relations in parallel; concat and mix outputs.
20. **Attention shape B1,H32,T4?** Scores [1,32,4,4], output concat [1,4,4096], assuming full 4-position prefill.
21. **FFN vs attention?** FFN nonlinear per-position transform; attention mixes contextual positions.
22. **Residual and normalization?** Residual aids information/gradient paths; normalization stabilizes scale; pre/post-norm vary.
23. **BERT vs GPT vs T5?** Encoder bidirectional MLM, causal decoder next-token, encoder-decoder text-to-text respectively (model variants exist).
24. **Does training generate tokens sequentially?** Teacher-forced shifted labels let positions train in parallel under causal mask; inference has autoregressive dependency.

## Training and alignment (25–36)
25. **What is pretraining?** Learn general weights with self-supervised objective across large corpus; optimize validation, compute and data.
26. **Cross-entropy formula?** -ln p(target), mean over valid labels; stable logsumexp minus target logits.
27. **Perplexity meaning?** exp(mean NLL); compares predictive uncertainty only within consistent tokenizer and dataset, not factuality.
28. **What changes during inference?** Hidden states and KV cache, not model weights unless explicitly doing online learning.
29. **Full fine-tuning vs SFT?** SFT objective demonstration data; can use full parameter updates or parameter-efficient methods.
30. **LoRA math?** W_eff=W+(alpha/r)BA with B dout×r and A r×din for column-vector convention; rank8 square4096 adds 65,536 trainable params.
31. **QLoRA differs how?** Frozen base low-bit (e.g. NF4), LoRA adapter trained using supported compute dtype; not all operations 4-bit.
32. **RAG vs fine-tuning?** RAG supplies changing evidence at inference; fine-tuning adapts behavior/learned weights; combine for domain behavior plus current data.
33. **RLHF typical steps?** SFT, preference data/reward model, policy optimize often PPO with reference KL, evaluate; variants exist.
34. **DPO vs PPO?** DPO direct pairwise logistic objective relative to reference, no explicit online PPO/reward model step in original; PPO update with sampled rewards/value estimates typically.
35. **GRPO?** Compare rewards among outputs for a prompt, compute group-relative advantages, update policy; critic often not needed; quality depends on reward/implementation.
36. **Does alignment guarantee safety?** No; model output untrusted. Enforce access, schema, tool policy, approvals, monitoring and evaluation separately.

## Inference and optimization (37–49)
37. **Temperature effect?** Scale logits by 1/T; lower T sharpens; higher flattens. Greedy not guaranteed factual.
38. **Top-k vs top-p?** Fixed count vs smallest descending set reaching cumulative probability; renormalize.
39. **Greedy vs beam?** Greedy one highest token; beam retains competing sequence hypotheses, length scoring matters; neither guarantees correctness.
40. **Prefill exactly?** Process prompt positions causal, store layer K/V, last prompt logits sample first output token.
41. **Decode exactly?** Consume sampled token and prior K/V, compute new K/V, append and predict subsequent token; repeat until stop.
42. **Why KV cache and no Q cache?** Prior K/V used by future queries; earlier queries not required for standard next-token calculation. Still read previous K/V.
43. **KV memory calculation?** 2*L*positions*Hkv*Dh*bytes: 32,4096,8,128,2 -> 512 MiB.
44. **MHA, GQA, MQA?** Hkv=Hq, intermediate grouped sharing, or 1. 32/8/1 -> raw cache 2/.5/.0625 GiB for 4K at given L,Dh,dtype.
45. **FlashAttention vs PagedAttention?** Tile to reduce GPU memory IO for exact dense attention; block mapping to manage KV memory respectively.
46. **Why Flash is not O(n) dense arithmetic?** Tiling reduces score materialization and HBM traffic, still computes dense pair interactions.
47. **MoE total vs active?** All expert weights need provisioning but selected experts process each token; shared layers and router still compute, communication and balance matter.
48. **INT4 memory and speed?** 8B weights ideal 3.725 GiB raw; metadata/other precision/runtime add overhead, supported kernels/quality determine speed. KV dtype independent.
49. **Speculative decoding?** Draft predicts candidates target verifies, correction for rejections; gains depend on acceptance and workload.

## Production architect (50–60)
50. **vLLM responsibilities?** Checkpoint execution, scheduling, paged cache, sampling and API streaming, not model/training/agent logic.
51. **Static vs continuous batching?** Fixed cohort waits versus refill at iteration boundaries subject to token/sequence budgets.
52. **Prefix caching?** Identical compatible resident full prefix blocks reused; no semantic match; protects trust boundaries and version.
53. **Chunked prefill?** Process long input chunks alongside decode; trade TTFT and ITL/goodput.
54. **TTFT, TPOT and goodput?** Send-to-first; average time after first; successful on-SLO requests/sec. One-token TPOT undefined; chunks may not equal tokens.
55. **Size production GPU capacity?** Weights + KV + runtime buffers + reserve, then benchmark workload for SLO-goodput; memory upper bound not concurrency guarantee.
56. **TP vs PP vs replica?** TP distributes layers' tensors, PP distributes layer stages, replica handles independent requests; one replica may span GPUs.
57. **12 req/s with planned2 per replica, three AZs and loss of one?** Six survivors, three per zone, nine total if symmetric; validate failover and dependencies.
58. **Production overload?** Check queue age/tokens, cache preemption and latency. Bound admission, deadlines, load shed, isolate batch, warm autoscale, monitor failures/goodput.
59. **Governance for an authorized repo agent?** ACL before retrieval, scoped tool credentials, validated operation, approval of exact diff/target, durable operation ledger and ambiguity reconciliation; no blind tool retry.
60. **Design enterprise GenAI in 90 seconds.** Clarify tasks, traffic, sensitivity and success, size verified quality/goodput, gateway with approved routing and private runtime, retrieval and external tool policy, HA, queue/deadline, evaluation, tracing, cost/success, canary rollback. Explicit assumptions.
