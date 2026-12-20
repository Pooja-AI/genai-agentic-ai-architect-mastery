# Day 11 — LLM Pretraining: from fundamentals to architecture

## 1. What exactly does an LLM learn?

An untrained model is a set of random numerical weights. A tokenizer maps text to vocabulary IDs. The model learns by repeatedly predicting the next token, comparing its probability with the actual next token, and changing parameters to make that token more likely. No person labels the sequence independently: the text itself supplies the target. That is self-supervised learning, not unsupervised clustering.

For the sentence "Transformers learn patterns", pretend each word is a token. Input "Transformers learn" has target "learn patterns" at successive positions. In practice, subword tokenization is common. At position t, a causal attention mask allows access to positions 0…t only. Each token is predicted from preceding tokens; future targets are not visible.

| Stage | Data | Objective | Weight updates? |
|---|---|---|---|
| Full pretraining | Large diverse approved corpus | Next-token likelihood | Yes; random initialization |
| Continued pretraining | Additional domain corpus | Same likelihood | Yes; start from trained weights |
| Supervised fine-tuning (SFT) | Instruction-response pairs | Usually response-token likelihood | Yes; full or adapter |
| Inference | User prompt | Predict/sample next tokens | No; fixed weights |

A **parameter** is a learned weight, not a vocabulary item. An **activation** is a computed intermediate value, not persistent model knowledge. A model can memorize data, and low training loss does not prove reasoning or generalization.

## 2. Data engineering
Source approval and inventory → ingestion → licensing/privacy checks → format parsing → language and quality filters → sensitive-data handling → exact and near dedup → contamination checks → document-level split → train-only mixing/tokenization/packing → immutable shards and manifests.

Exact dedup can hash normalized documents. Near duplicates require approximate similarity (for example shingles, MinHash and locality-sensitive hashing), followed by verification. Dedup and contamination screening must cover train and held-out sources together; split correlated documents by group before repeating or windowing. Never train on the benchmark answer set. Keep source provenance, tokenizer version, preprocessing code, data lineage and deletion policy.
 
Illustrative 1 trillion training tokens: web 40% (400B), books 15% (150B), code 20% (200B), technical 10% (100B), math 10% (100B), multilingual 5% (50B). Categories are sampling buckets, not necessarily disjoint real-world content. This is not a universal optimal mix. Balance quality, language coverage, target capability, repetition, and rights.

## 3. Tokenizer, labels, batches and packing
A character tokenizer is intentionally simple and reversible on known characters. Production tokenizers use subwords or bytes. Fit the tokenizer on approved training data, preserve special-token definitions and version. Example IDs:
```
tokens = [10,20,30,40,50]
x = [10,20,30,40]
y = [20,30,40,50]
```
With context 4 and stride 4, ten IDs yield two complete shifted windows; stride 1 yields overlapping samples. Use EOS/document boundaries, appropriate attention and loss masks; avoid accidental cross-document supervision when required. Padding tokens should not contribute to loss. Sequence packing improves utilization but must preserve intended masking.

Batch size B=8 and sequence length T=2048 yield 16,384 input positions. Width d=4096 means hidden activations [8,2048,4096]. After the V=50,000 vocabulary projection, logits have [8,2048,50000], about 819.2M values or 1.6384 GB at FP16, excluding intermediates. This motivates memory-efficient loss kernels and distributed computation.

## 4. Training loop
1. Fetch and transfer a microbatch; zero or retain accumulated gradients as appropriate.
2. Lookup token and positional embeddings.
3. Run causal attention, residuals, normalization and feed-forward layers.
4. Project final hidden vectors to vocabulary logits.
5. Compute masked cross entropy against shifted IDs; no need to apply softmax before standard fused CE.
6. Backpropagate with the chain rule through the whole computation graph.
7. Accumulate gradients over microbatches; synchronize across data replicas.
8. Unscale FP16 gradients when applicable, check finite values, clip global norm and run AdamW.
9. Advance learning-rate schedule per optimizer step; log tokens, throughput, loss and memory; periodically validate and checkpoint.

Training predicts all positions of the teacher-forced input in parallel. At inference, autoregressive decoding typically emits one token at a time; KV caching accelerates incremental context processing. Teacher forcing does not feed the model's own sampled errors back into training inputs.

## 5. Optimization, evaluation and scaling
Loss measures prediction error. Gradients quantify sensitivity, optimizer changes weights. Learning rate too high can destabilize; too low slows learning. Warmup and cosine decay are examples, not mandatory. AdamW uses moving first/second moments and decoupled weight decay. Gradient clipping limits norm, not loss. Perplexity is exp(mean token NLL); compare at like tokenization, dataset, masking and context. Evaluate by held-out loss, language/domain slices, memorization and contamination tests, downstream tasks, safety and human evaluation. Report training and validation separately.

Scaling involves parameter count N, training tokens D and compute C. Dense transformer approximation C≈6ND counts forward and backward parameter-matrix FLOPs; it is not exact, especially for long context, embeddings, sparse models or recomputation. D is tokens actually processed, not raw corpus size. Classical compute-optimal research suggests balancing model and dataset sizes, but inference cost, data quality and deployment requirements change the choice.

## 6. What an architect must decide
Given an existing strong model, prefer retrieval for rapidly changing enterprise evidence; SFT for response behavior; continued pretraining for broad domain adaptation; training from scratch only with clear strategic need, rights, compute, expertise and measurable acceptance criteria. Choose a baseline, benchmark before and after, enforce release gates, estimate compute and total lifecycle cost, and plan recovery. LLM pretraining is not the same thing as agent tool orchestration.
