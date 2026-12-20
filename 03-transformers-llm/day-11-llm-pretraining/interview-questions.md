# Day 11 — 50 architect interview questions and answers

| # | Question | Interview-ready answer |
|---:|---|---|
| 1 | What is LLM pretraining? | Learning model parameters from a large corpus, often via causal next-token prediction; it creates a broadly useful foundation model. |
| 2 | Why self-supervised? | The next observed token provides the label; no separate human labeling is required for this objective. |
| 3 | What is a parameter vs token? | A parameter is a learned numerical weight. A token is a discrete vocabulary unit used to encode text. |
| 4 | What happens to weights at inference? | Standard inference keeps them fixed; context and activations change, not learned parameters. |
| 5 | What is continued pretraining? | Resume language-model training from existing weights on a new corpus; evaluate domain gains and forgetting. |
| 6 | Pretraining vs SFT? | Pretraining learns broad token distributions; SFT adapts behavior using instruction-response examples. |
| 7 | What is a causal mask? | Prevents a position from attending to future positions, avoiding label leakage during next-token prediction. |
| 8 | Why shifted labels? | At each position, the next token is the target rather than the current token. |
| 9 | What is teacher forcing? | Train using ground-truth preceding tokens, allowing parallel prediction across positions. |
| 10 | How do you select training data? | Define rights, quality, language/domain balance, source provenance, privacy and evaluation target; validate mixture empirically. |
| 11 | Why exact dedup? | Removes repeated normalized documents; reduces redundancy, sampling distortions and leakage. |
| 12 | How detect near duplicates? | Shingling, MinHash/LSH or similar retrieval, then threshold and verify; cluster before splitting. |
| 13 | What is contamination? | Evaluation material appears in training data, invalidating claims of generalization. |
| 14 | When split data? | After grouped dedup/contamination screening but before repetition, windowing and packing, by document or source group. |
| 15 | What is sequence packing? | Fill fixed-size blocks with token sequences to reduce padding; manage boundaries and masks deliberately. |
| 16 | What is tokenization? | Map text to discrete IDs using a fixed vocabulary/algorithm; embeddings then map IDs to continuous vectors. |
| 17 | Context length vs hidden size? | Context length is number of input positions; hidden size is vector width at each position. |
| 18 | What are logits? | Unnormalized vocabulary scores; apply softmax to obtain probabilities. |
| 19 | Why stable softmax? | Subtract max logit before exponentiation to avoid overflow without changing the distribution. |
| 20 | What is cross entropy? | Mean negative log probability of the correct targets; optimize it to increase their likelihood. |
| 21 | CE of probability .1? | -ln(.1)≈2.303 nats. |
| 22 | Gradient of softmax + CE? | For one target, p-y; for a masked mean, divide by valid target count. |
| 23 | Why pass logits to torch CE? | It combines stable log-softmax and negative log-likelihood; applying softmax first distorts the loss. |
| 24 | What is backpropagation? | Efficient chain-rule computation of loss derivatives through the model graph. |
| 25 | Backprop vs optimizer? | Backprop computes gradients; optimizer changes parameters using them. |
| 26 | SGD vs Adam? | SGD uses a scaled gradient (possibly momentum); Adam adapts by first and second moment estimates. |
| 27 | Why AdamW? | Decouples weight decay from the adaptive gradient update; a common transformer optimizer. |
| 28 | What is bias correction? | Adjusts early moment estimates initialized at zero by factors 1-β^t. |
| 29 | Why LR warmup? | Gradually increases step size from low values during early training; can improve stability. |
| 30 | Why cosine decay? | Smoothly decreases LR toward a floor; useful to reduce late-stage step sizes. |
| 31 | Why clip gradients? | Limit global gradient norm and extreme updates; it is not a cure for all instability. |
| 32 | What is gradient accumulation? | Sum scaled microbatch gradients before one optimizer step, increasing effective batch without holding all activations. |
| 33 | Global batch for micro=2, accum=8, DP=16? | 256 sequences, or 1,048,576 positions of length 4096 before masks. |
| 34 | Unequal microbatch lengths? | Use summed losses normalized by total valid targets; account for DDP averaging. |
| 35 | Epoch vs optimizer step? | Epoch is one nominal dataset pass; optimizer step is a parameter update after one or more microbatches. |
| 36 | What is perplexity? | exp(mean token NLL); compare only with consistent tokenization/data/masking. |
| 37 | Loss decreases but validation worsens? | Suspect overfitting, distribution mismatch or leakage; check held-out slices and stop/regularize. |
| 38 | Approximate dense training FLOPs? | 6ND for N parameters and D processed tokens; estimate only, excludes architecture-dependent effects. |
| 39 | Chinchilla-style scaling intuition? | Under fixed compute, balance capacity and training tokens; historical ratio roughly 20 tokens/parameter, not universal. |
| 40 | 8B model state at 16 bytes/param? | 128 GB decimal aggregate before activations, buffers and overhead. Actual optimizer setup may vary. |
| 41 | What is data parallelism? | Replicas process different samples and synchronize gradients; state replication limits size. |
| 42 | Tensor vs pipeline parallelism? | Tensor splits matrix operations; pipeline assigns layer stages and schedules microbatches. |
| 43 | ZeRO stages? | Stage 1 shards optimizer state; stage 2 also gradients; stage 3 also parameters. |
| 44 | FSDP vs ordinary DDP? | Full sharding distributes states and gathers parameters as needed; DDP typically replicates all states. |
| 45 | BF16 vs FP16? | BF16 wider exponent range; FP16 more mantissa bits but narrower range, often requires loss scaling. |
| 46 | Activation checkpointing? | Recompute selected intermediate activations during backward, trading compute for memory. |
| 47 | What must a resumable checkpoint include? | Weights, optimizer, scheduler/scaler, RNG, data cursor, step, tokenizer/config; verify restore. |
| 48 | How estimate cost? | FLOPs divided by measured effective cluster FLOP/s; multiply wall hours by devices and hourly rate; add data/storage/network/ops. |
| 49 | Design a training platform? | Govern sources, preprocess into versioned shards, isolate holdout, distributed train, evaluate, checkpoint, gate registry/deployment, monitor spend and recoverability. |
| 50 | Pretraining, RAG or agent tools for enterprise data? | RAG for fresh evidence; tools for live deterministic actions; SFT for behavior; continued pretraining for domain patterns; scratch training only when justified. |
