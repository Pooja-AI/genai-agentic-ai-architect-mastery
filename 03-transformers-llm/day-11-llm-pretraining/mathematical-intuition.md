# Mathematical intuition and worked calculations

## Softmax and next-token CE
For vocabulary logits z, p_i = exp(z_i - max(z)) / Σ_j exp(z_j - max(z)). Subtraction leaves probabilities unchanged and improves numerical stability.
For [2,1,0,-1,0.5], probabilities ≈ [0.563021,0.207124,0.076197,0.028031,0.125627].
If class 0 is correct, loss = -ln(0.563021) ≈ 0.574438 nats.
If correct probability is 0.1, CE ≈2.302585. For true probabilities .8,.5,.2, mean CE = -(ln .8 + ln .5 + ln .2)/3 = .84190955.

With one-hot targets y, per-token CE = -Σ y_i log p_i; derivative with respect to z_i is p_i - y_i. For the above logits, gradient ≈ [-.436979,.207124,.076197,.028031,.125627]. For mean CE, divide by the number of valid target tokens. Mask pads and boundaries as required.

## Backprop and gradient descent
Let x=2, w=3, target=10, prediction=wx=6. Squared loss L=(wx-10)^2=16.
dL/dw=2(wx-10)x=-16.
Update w_new=w-η∂L/∂w=3-.1(-16)=4.6; new loss=(9.2-10)^2=.64.
For two layers h=w1*x; pred=w2*h, with x=2,w1=3,w2=2,target=10, pred=12, loss=4. Chain rule: dL/dpred=4; dL/dw2=4*6=24; dL/dw1=4*2*2=16. Backprop stores/recomputes intermediates and propagates derivatives; the optimizer applies the updates.

## AdamW
m_t=β1 m_(t-1)+(1-β1)g_t; v_t=β2 v_(t-1)+(1-β2)g_t².
m_hat=m_t/(1-β1^t); v_hat=v_t/(1-β2^t).
w_new=(1-ηλ)w-η m_hat/(sqrt(v_hat)+ε).
Moment estimates and bias correction make updates adaptive. Decoupled weight decay is not the same as adding L2 to the gradient in adaptive Adam.

Warmup 100 steps: lr=3e-4·step/100, followed by cosine decay to 3e-5 at step 1000. At step 550, lr=1.65e-4. Global-norm clipping scales g by min(1,c/||g||). A gradient [3,4] clipped to norm 1 becomes [.6,.8].

## Batching
Effective sequences = microbatch × accumulation × data-parallel replicas = 2×8×16=256. At length 4096, effective tokens=1,048,576 if all valid. Equal-sized microbatch means can be divided by accumulation steps. With unequal valid token counts, use sums and divide by total valid tokens across the update group; account for distributed gradient averaging. Epoch: one nominal pass over dataset; an optimizer step may consume many microbatches. Streaming runs often specify token budgets instead.

## PPL, scaling, cost and memory
PPL=exp(mean NLL). At loss 2, PPL=7.389056. A uniform V-class predictor has PPL=V for those targets.
Conceptual scaling fit: validation loss ≈ E + A/N^α + B/D^β, positive fitted constants, not a universal formula. Historical compute-optimal rule of thumb ≈20 tokens per parameter; for 8B parameters, 160B tokens under that illustrative ratio.
C≈6ND; N=8×10^9, D=10^12 ⇒ C≈4.8×10^22 FLOPs.
Hypothetical 128 GPUs each peak 10^15 FLOP/s, 40% achieved utilization: effective rate=5.12×10^16 FLOP/s; time≈937,500 s=260.4167 h=10.8507 days. GPU-hours≈33,333.33; assumed $3/GPU-hour ⇒ $100,000 accelerator rental only. This is hypothetical, not a live quote or full training cost.
Illustrative mixed-precision AdamW state: BF16 weights 2 + BF16 grads 2 + FP32 master weights 4 + FP32 first/second moments 8 =16 bytes per parameter. For 8B, 128 GB decimal before activations, buffers, communication and fragmentation. Actual precision and optimizer layout may differ. Sharding reduces per-rank state, not aggregate state.
