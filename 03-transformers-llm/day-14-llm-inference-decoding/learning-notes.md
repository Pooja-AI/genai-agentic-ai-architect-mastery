# Day 14 — How LLM inference creates text

## 1. Training vs inference
Training updates parameters via loss, backward propagation and optimizer. Inference keeps learned weights fixed and computes activations from input. It predicts distributions over vocabulary tokens. Decoding determines which token or candidate sequence to return. A decode strategy changes output without changing model weights. Inference is not searching the training corpus; a dense vocabulary projection computes scores for known vocabulary IDs from the current hidden representation.

Example prompt: "Krishna Allu is a". The exact tokenizer split depends on the model. Suppose the token IDs obtained from the tokenizer are [11,42,8,2] (illustrative, not real IDs).
1. Format the conversation according to the model's chat template, append generation marker if needed.
2. Tokenize to integer IDs; apply context/budget and attention mask.
3. Embedding lookup maps each ID to a vector; position mechanism provides order information.
4. Prefill runs the prompt through causal Transformer layers. Attention, residuals, normalization and FFN transform hidden states; a KV cache may be built. Fully explain the cache on Day 15.
5. The final relevant prompt position's hidden vector h has width d. Vocabulary head W_out of shape [V,d] produces z=W_out h+b (if bias used), shape [V]. With batch B and prompt T, model may return logits [B,T,V]; only the last valid position is needed for next-token prediction (careful with padding).
6. Transform logits with constraints and optional penalties/temperature/truncation, then choose token via argmax or sampling. Beam maintains multiple sequences.
7. Append token ID to the sequence. For subsequent steps run model conditioned on all previous tokens, commonly with cached K/V rather than recomputing the full prefix.
8. Check EOS, stop sequences, max_new_tokens, context, timeout/cancellation, application constraints. Return decoded text/stream incrementally. No weight update.

Example output vocabulary subset for intuition only:
engineer .40; architect .30; developer .15; manager .10; student .05. In a real model all eligible vocabulary IDs (often thousands) have logits. Probabilities reflect conditional language-model likelihood, not factual confidence.

## 2. Logits, softmax and sequence probabilities
A logit is a real-valued unnormalized score; softmax normalizes over vocabulary. Stable softmax subtracts max(logit) before exponentiating. Top-K and Top-P generally set excluded logits to negative infinity or zero their probability; remaining mass is renormalized. Log probabilities prevent underflow when accumulating sequence likelihood. If P(y1|x)=.6 and P(y2|x,y1)=.3, joint probability=.18 and log probability=ln .6+ln .3. Decoding usually generates one next token at a time; hidden states and distributions change as newly selected IDs are appended. Training teacher-forces true prefixes instead.

## 3. Greedy decoding
At each step choose argmax(logits), equivalent to argmax(softmax) for positive temperature absent changes to ordering. No random sampling. Fast and simple, but local maxima can lead to repetitive or mediocre long responses. Greedy does not globally maximize sequence probability. Hardware/tie-breaking and runtime nondeterminism can affect exact reproducibility.

Counterexample: start A=.6, B=.4. After A: X=.5,Y=.5; after B: X=.99,Y=.01. Greedy picks A then X (.6×.5=.30), but B X has probability .4×.99=.396. Beam width 2 can discover it.

## 4. Beam search
Maintain B best partial hypotheses ranked by cumulative log probability (or length-adjusted heuristic). Expand each using conditional next-token probabilities, retain top B children, manage finished sequences/EOS separately according to implementation. Return best completed hypothesis or length-capped candidate according to score/stopping policy. Width 1 resembles greedy under simple matching termination/scoring, tie-breaking; beam is approximate, not exhaustive. Beam increases work/state and may favor repetitive or generic outputs. Length penalty changes ranking; raw sequence probability tends to favor shorter sequences because each additional conditional probability ≤1. Beam is useful for tasks with a well-defined target, e.g. translation, but always benchmark quality and latency.

## 5. Temperature
For positive τ, p_i=exp(z_i/τ)/Σ exp(z_j/τ). τ=1 unchanged; 0<τ<1 sharpens; τ>1 flattens. Order of logits preserved unless ties/numerical issues; temperature alone doesn't change greedy argmax. τ=0 is not valid in division; some APIs use 0 to select deterministic decoding, while others require do_sample=False. Temperature controls sampling distribution, not model knowledge, safety or confidence. Very low temperature is not hallucination prevention.

## 6. Top-K sampling
Keep K tokens with highest scores after any prior transforms; discard all others and normalize. Sample randomly within top K, not necessarily the K-th token. K=1 behaves like greedy if deterministic tie-breaking. Larger K allows more possible outcomes. For [0.4,.3,.15,.1,.05], K=3 retains first 3 with mass .85 -> [.470588,.352941,.176471]. Fixed K ignores shape: may include poor tail in peaked distribution or cut viable tokens in flat distribution.

## 7. Top-P / nucleus sampling
Sort probability descending and choose smallest prefix whose cumulative mass reaches or exceeds p. Retain the threshold-crossing token, renormalize, sample. For p=.8 with [.4,.3,.15,.1,.05], cumulative [.4,.7,.85,.95,1]; retain three, total .85. For p=.7 retain two, accounting for floating point. Candidate count changes with distribution: peaked [.8,.1,.05,.03,.02] and p=.9 retains two; flat five ×.2 and p=.9 retains five. The retained mass may exceed p. Holtzman et al. motivated nucleus sampling as dynamic truncation for text generation (https://arxiv.org/abs/1904.09751); not a guarantee of factuality.

## 8. Combine controls and constraints
Generic sampled pipeline: logit processors (hard masks, history penalties) → temperature → Top-K → Top-P → renormalize → categorical draw. Implementations may use different order or controls; applying Top-K before Top-P changes the probability distribution used to compute cumulative mass. Configure explicit controls, check provider support and evaluate. For deterministic greedy/beam mode sampling controls are typically inactive. 
Repetition penalty is distinct from frequency/presence penalties. A common sign-aware repetition transformation on previously used token IDs divides positive logits and multiplies negative logits by penalty >1, reducing their score. Some APIs apply to prompt+generated tokens, others differently. No-repeat n-gram is hard filtering; can block necessary repeated phrases. Do not apply naive division to negative logits. Min-P relative threshold, typical sampling (entropy-based), contrastive search (degeneration penalty + model confidence) are alternate methods, not today's core exercises.
Constrained decoding restricts next tokens to legal continuations of a schema/grammar. It can guarantee syntax only if the grammar, tokenization, termination and implementation enforce it; it cannot guarantee semantic correctness, appropriate tool selection or authorization. Validate outputs and permission independently.

## 9. Termination, streaming and reproducibility
EOS token stops generation when emitted (according to configuration); BOS begins sequence, PAD batches. Stop strings can span token boundaries; match decoded stream or tokenizer-aware stopping, avoid leaking partial stop strings to clients. max_new_tokens counts output budget for common generation APIs, unlike max_length which can count prompt+output for decoder-only models; exact semantics vary. Context limit must accommodate prompt plus generated tokens; never blindly raise cap. A max token stop can truncate JSON; check finish reason, parse and validate, then bounded retry/repair or fail closed. Streaming sends partial output; buffered lookahead for stop strings and validated tool payloads is necessary. Seed controls sampling RNG, but batching, kernels, hardware, precision, model revision and backend can alter results; log configuration, version and seed where supported. No guarantee of byte-identical managed API outputs.

## 10. Architect's decision process
Start baseline, define task-specific metric, sweep temperature/top-p/K/output budget, compare same prompts, use several seeds for sampling and evaluate uncertainty. For structured agent outputs use schema/grammar plus deterministic or low-variance generation as baseline; never execute tool calls before policy, schema, argument and approval checks. For creative text allow more diversity; for long-form summarization inspect coverage, factuality and repetition; for code run tests. A token's probability is not a reliable standalone factual or safety score. Measure prompt/output lengths, finish reason, TTFT, time per output token, throughput, cost/latency and tool success. Day 15 deep dives prefill/decode and KV cache; Day 18 Serving and batching.
