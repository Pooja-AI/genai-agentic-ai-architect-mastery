# Mathematical intuition — cross-encoders and reranking
## 1. Bi-encoder versus cross-encoder
Bi: u=f(q), v=g(d), s=(u·v)/(||u|| ||v||). For u=[1,0], doc A=[0.8,0.6], doc B=[0.6,0.8], scores .8 and .6. Both doc vectors are reusable. Cross: h=Transformer([CLS] q [SEP] d [SEP]); z=w·h_cls+b. Query-conditioned document states cannot be reused as standalone ANN vectors. 
## 2. Scaled dot-product attention
For a query token q=[1,0], keys k1=[1,0], k2=[0,1], and values v1=[1,2], v2=[3,0], d_k=2. Logits [1/sqrt(2),0]=[.7071,0]; stable softmax gives [.66976,.33024]. Output=.66976*[1,2]+.33024*[3,0]=[1.66048,1.33952]. Change k/v of the document and output changes. In the notebook, a toy joint attention head makes the query state change when doc tokens change. This is not a trained relevance model.
## 3. Logits and the sigmoid
Let z=w·h+b=2. Sigmoid(z)=1/(1+exp(-z))≈.8808. Sigmoid is monotonic so ranking by z and sigmoid is identical. It is not automatically a calibrated probability of relevance. Pointwise BCE: for y=1 loss=-ln(sigmoid(z))≈.1269; for y=0 loss=-ln(1-sigmoid(z))≈2.1269. Implement with stable softplus logaddexp. Pairwise loss log(1+exp(-(z_plus-z_minus))). If positive z=2 and negative z=0.5, margin=1.5, loss≈.2014; gradient rewards larger margin. Binary labels cannot distinguish primary from secondary relevance.
## 4. Candidate recall ceiling and metrics
Gold A grade 2 and B grade 1; candidate [X,A] misses B, ceiling=.5. Any reorder limited to recall=.5. If candidates instead [X,A,B], reorder [A,B,X]; fixed Precision@3=2/3, Recall@3=1, MRR@3=1; nDCG@3=1. Before reorder [X,A,B], DCG=3/log2(3)+1/2≈2.39279; ideal=3+1/log2(3)≈3.63093; nDCG≈.659. Reranking improves ordering with no change to candidate membership. 
## 5. Compute and latency example
If a pair has combined length 256, attention score matrix has 65,536 elements per head; at 512, 262,144, 4x. N=50, batch size=10 gives 5 batches. Illustrative 18 ms per batch serially gives 90 ms reranking; retrieval 40 ms + rerank 90 ms + generation 300 ms = 430 ms excluding overhead. Do not assume batches scale linearly or add independent P95s. 
## 6. Exercises
Calculate sigmoid at -2, pairwise loss at margin -1, nDCG for [B,A,X], and attention matrix size at 768 tokens. Answer: .1192, 1.3133, (1+3/log2(3))/(3+1/log2(3))≈.7967, 589,824. Sweep shortlist sizes and explain candidate ceiling. Inspect learned feature weights and compare a logit to its contribution sum.
