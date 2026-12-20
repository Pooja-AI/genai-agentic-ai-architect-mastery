# Mathematics — LLM quantization

## Symmetric narrow-range INT
For b≥2, qmax=2^(b−1)−1; qmin=−qmax. s=max(|x|)/qmax (all zero use a safe nonzero scale). q=clip(round(x/s),qmin,qmax); x_hat=sq.
For [-1,-.31,0,.52,1], b=4: s=1/7, q=[-7,-2,0,4,7], reconstructed [-1,-.285714,0,.571429,1].
MSE=(1/n)Σ(x−x_hat)², max absolute error, output MSE. In-range rounding |error| ≤ s/2 up to ties/numerics; clipped values may exceed. For same range, INT8 step=1/127≈.007874 vs INT4=.142857. Narrow-range avoids asymmetric signed extrema (one unused code).
Asymmetric b=4 UINT: qmin=0,qmax=15, range [-1,3], s=4/15, z=round(1/s)=4. q=clip(round(x/s)+z,0,15); reconstruct s(q−z); real zero maps to q=4 exactly. Min/max approximate due to rounding z.

## Quantized dot product
For symmetric scales s_w,s_x and integer q_w,q_x: wᵀx≈s_w s_x Σ q_w q_x. With affine zero-points use Σ(q_w−z_w)(q_x−z_x). Accumulation may need int32 or wider; cannot sum products safely in int8. For W8A8, demonstrate int32 accumulator; W4A16 usually reconstruct/tile multiply with higher-precision activations. 
W=[.8,-.4,1.2], x=[.2,.8,-.5], float dot=.16−.32−.60=−.76. Quantize both in INT8 independently, integer dot and scale; compare actual output in notebook.

## Group scales and memory
Raw weights = N×bits/8 bytes. 8B weights: FP32 32 GB, FP16/BF16 16 GB, INT8 8 GB, INT4 4 GB (decimal). 70B: BF16 140GB, INT4 35GB. 8B INT4 with one FP16 scale (2B) per 128 weights: N/128×2=125,000,000 bytes=0.125 GB; raw packed+scale=4.125 GB, effective 4.125 bits/weight. Zero-points, nonquantized tensors, padding, indices, runtime overhead omitted. Actual checkpoint/allocated memory may differ. N odd needs ceil(N/2) packed bytes, plus group padding/layout.
Example nibble packing: two signed int4 codes represented as 4-bit two's complement; q1=-7 binary 1001, q2=3 binary 0011. Low nibble first, packed byte 00111001 = 0x39 = 57. Unpack and sign-extend codes ≥8 as code−16.

## Activation-aware scaling and second-order insight
With W shape [out,in], h input, positive diagonal S, Wx=(WS)(S⁻¹x). Scale channels with high activation influence, quantize transformed W using compatible scales; inverse-scale input to preserve floating function before quantization. This algebra illustrates AWQ, not its full calibration/scale search.
Output reconstruction loss for one row: δwᵀHδw where H=XᵀX for calibration samples X [samples,in], δw=quantized−original. If H=[[2,1],[1,2]], first weight fixed error e0=.2, optimum unconstrained second error e1=−H10/H11 e0=−.1. Loss without compensation=.08, with compensation=.06. This shows how correlated features allow compensation; actual GPTQ uses approximate inverse curvature, sequential quantization, damping, blocks and packing.

## Capacity using prior day's KV formula
Illustrative 24 GiB device: BF16 reservation 16 GiB, alternative low-bit reservation 5 GiB (not a measured model), overhead/safety 4 GiB. Available KV ≈4 GiB vs 15 GiB. For prior Day 15 GQA .5 GiB raw per 4096-token sequence: floor(4/.5)=8 vs floor(15/.5)=30 analytical independent sequences, not serving guarantees. INT4 weights do not automatically reduce KV cache. Benchmark actual engine and SLO. 
