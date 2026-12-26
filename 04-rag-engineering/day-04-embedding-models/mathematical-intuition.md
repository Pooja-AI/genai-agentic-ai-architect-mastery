# Mathematical intuition — Day 04

## Token embeddings vs document embeddings
Let vocabulary V=50,000, hidden size h=768. A token-embedding matrix E∈R^(V×h) has 38.4M scalar weights. A token ID selects one row; the encoder contextualizes the sequence. A retrieval model may return one d-dimensional vector per passage after pooling/projection. h and d can differ.

If sequence length L=128 and hidden h=768, encoder final hidden state H shape [128,768] (batch ignored); masked mean gives [768]. Projection W shape [768,384] gives [384] = one document vector. W has 294,912 weights, optional bias 384. One vector is not the model's parameters.
For a batch B=32, output [32,384]. Compare 32 queries to 100 documents: score matrix [32,100].

## Masked mean pooling
z = sum_i m_i H_i / sum_i m_i, where m_i=1 for valid token and 0 for padding. If H=[[1,2],[3,4],[100,100]], mask=[1,1,0], z=[2,3]. Empty inputs must be handled explicitly (lab returns zero; production usually rejects empty).
CLS pooling takes a special token's final state only when training supports it; mean pooling is not always best.

## Normalize and score
e = z/||z||_2. z=[3,4], norm=5, e=[.6,.8].
For unit vectors, cosine equals dot product, and squared Euclidean distance = 2−2cos. For a=[1,0], b=[.6,.8], cosine=.6, squared distance=.8. Signed cosine in [-1,1] is not probability. Always align metric and normalization with model contract; zero vector is undefined for cosine.

## Contrastive learning (InfoNCE / in-batch negatives)
For B matched (query, document) training pairs, q_i and d_i are normalized. S_ij = q_i·d_j/τ. τ is temperature >0. For row i its positive is j=i, others treated as negative. L = −(1/B) sum_i log [exp(S_ii)/sum_j exp(S_ij)].
With similarities positive .8 and negatives .3, .1 and τ=.2, logits [4,1.5,.5]. Probability = exp(4)/(exp(4)+exp(1.5)+exp(.5))≈.899; loss≈.1064. This softmax is a training distribution over batch candidates, not probability of answer truth.
Gradient with respect to scaled logits: (softmax(S)−I)/B. Lower τ sharpens logits and changes gradients. For L on q·d, gradient includes division by τ. For z normalized to v, derivative wrt z given upstream g is (g−v(v·g))/||z||. Notebook calculates this exactly for a linear dual encoder; finite-difference unit test.
Triplet margin: max(0, m + sim(q,neg) − sim(q,pos)). With margin .2, negative .65, positive .75 -> loss .10. Hard negatives are confusable but genuinely irrelevant; false negatives penalize true evidence and must be filtered.

## Storage and costs
One million d=768 float32 vectors: N×d×4=3.072GB decimal (≈2.86GiB), excluding metadata, text, graph and replicas. d=384 halves raw bytes; float16 halves them again, but validate retrieval impact. Dimensions are not a direct quality guarantee.
If 4M chunks average 300 model tokens, input =1.2B tokens; hypothetical rate $0.05/million -> $60 embedding cost. Add retries, headers, updates, storage and query embedding. Prices are illustrative, not vendor quotes.
Batching improves throughput but raises queuing and memory. Ingestion and online query workloads often need different latency/throughput objectives.

## Evaluation
Recall@k = relevant documents retrieved in top k / all relevant documents, averaged per query. With one judged relevant item, Recall@k equals hit@k. MRR = mean reciprocal rank of first relevant result (0 for miss). For ranks [1,2,none,4], Recall@1=.25, Recall@3=.5, MRR=(1+.5+0+.25)/4=.4375. nDCG rewards graded relevant results near the top; answer faithfulness is a separate generation evaluation.
