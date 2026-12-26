# Day 17 — mathematics and worked examples

## 1. Head sharing geometry
d_model=4096, Hq=32, Dh=128. For B=1,T=4, Q=[1,32,4,128], K,V MHA=[1,32,4,128], GQA=[1,8,4,128], MQA=[1,1,4,128]. Logical attention score [1,32,4,4] in all. Map g(h)=floor(h/(Hq/Hkv)). For 32/8, group size 4, h=11→g=2. Cache physical KV heads, not replicated heads.
Projection params (without bias, regular d=Hq Dh) =2d²+2d Hkv Dh. MHA=4d²=67,108,864; GQA8=41,943,040; MQA1=34,603,008.
MHA cache=2×32 layers×32 heads×128×2 bytes×4096 tokens=2 GiB. GQA8=.5 GiB, MQA1=.0625 GiB (raw cache). Using GQA doesn't reduce query-head count or attention score dimensions.

## 2. FlashAttention online softmax
For streamed score block s_B and value rows V_B:
m'=max(m,max(s_B)); a=exp(m−m'); w=exp(s_B−m'); l'=a l+Σw; u'=a u+Σ w_i v_i. Init m=−∞, l=0,u=0. Output u/l. Skip entirely masked rows in tile; reject no valid keys. Exact in real arithmetic.
Example s=[0,1,2,3], scalar values [1,3,2,4], tile 2. After tile [0,1]: m=1, l=e^−1+1≈1.367879, u=e^−1×1+3≈3.367879. After tile [2,3]: m'=3, a=e^−2≈.135335; l'=a×1.367879+e^−1+1≈1.553002; u'=a×3.367879+2e^−1+4≈5.191552. Output ≈3.342914; check precise executed calculation. Masked scores get zero mass.
Naive logical score tensor bytes = B H T² dtype_bytes; B1,H32,T4096 BF16=1 GiB. T32768 ->64 GiB. For query tile bq=64,key tile bk=64, one head score tile has 4096 entries, 8 KiB if BF16 stored (FP32 accumulation may differ). This illustrates why avoid full materialized scores; not full GPU shared memory usage. Dense QK/PV ≈4 B H T² Dh FLOPs counting multiply-add as 2 for full attention, causal ideal pair work about half at large T. Tiling does not remove pair dependence.

## 3. MoE top-k routing
Router logits [2,1,.1,-1], select top2 indices 0,1; normalized gate = softmax([2,1])=[.731059,.268941]. With expert outputs [2,0] and [0,4], merged result [.731059×2,.268941×4]=[1.462117,1.075766]. 
For standard gated FFN, P_expert=3*d*d_ff (two input projections + one output, bias excluded). d=4096,d_ff=11008,E=8,k=2: per expert 135,266,304, total expert weights 1,082,130,432, active/token 270,532,608. Router d×E=32,768. Shared layers/weights not counted. Expert params storage ratio E/k=4, not guaranteed 4× throughput improvement; full bank still provisioned.
Toy capacity: assignments N×k; expected even per expert=N*k/E. For N=64,k=2,E=8, C=1.25 →ceil(20)=20 assignment slots/expert. Overflow handling implementation-specific. Illustrative auxiliary load statistic E Σ f_i p_i; f fractions of assignment slots, p mean softmax; uniform yields 1. Load imbalance can increase communication and expert queue time.
