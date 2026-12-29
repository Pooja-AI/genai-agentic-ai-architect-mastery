# Mathematical revision — know the formula, intuition and limitations

| Concept | Formula | Worked example / interview note |
|---|---|---|
| Chunk stride | size - overlap | 512 tokens, 64 overlap => 448 stride |
| Chunk count approximation | max(1, 1+ceil((N-size)/stride)) for N>0 | N=2000 => 5 chunks; empty input 0; actual chunker depends on structure |
| Dot product | sum(q_i*d_i) | [1,2] dot [3,4] = 11 |
| L2 norm | sqrt(sum(x_i²)) | [3,4] => 5 |
| Cosine | dot(q,d)/(norm(q)*norm(d)) | [1,1] and [1,0] => 1/sqrt(2)=0.707 |
| L2 distance | sqrt(sum((q_i-d_i)²)) | [1,1] vs [1,0] => 1 |
| Unit vectors | squared L2 = 2-2*cosine | same rankings by cosine/dot/highest and L2/lowest for unit vectors |
| BM25 IDF | ln(1+(N-df+0.5)/(df+0.5)) | N=10, df=2 => ln(4.4)=1.482 |
| BM25 | sum IDF * tf*(k1+1)/(tf+k1*(1-b+b*len/avglen)) | tf=3, k1=1.2, len=avg => 2.33 contribution |
| RRF | sum 1/(k0+rank_i) | ranks 1 and 3, k0=60 => 0.03227 |
| Precision@K | relevant items in top K / K | 2 relevant in top 5 => 0.4 |
| Recall@K | retrieved relevant / all gold relevant | 2 of 4 => 0.5 |
| Reciprocal rank | 1/first relevant rank (0 if none) | rank 3 => 0.333; MRR averages cases |
| DCG | sum (2^grade_i-1)/log2(i+1) with rank i starting at 1 | binary gains used in lab |
| NDCG@K | DCG@K / ideal DCG@K | [0,1,1] vs [1,1,0] => (0.631+0.5)/(1+0.631)=0.693 |
| ANN recall@K | overlap with exact top K / K | 8 of 10 => 0.8; distinct from labeled relevance recall |
| Claim support | supported claims / evaluated claims | 9/10 => 90%; denominator explicit |
| Fact coverage | supported required facts / gold required facts | 2/3 => 66.7% |
| Answerable success | successful answerable cases / answerable cases | 15 of 20 => 75% |
| Correct abstention | suitable abstentions / unanswerable cases | 8/10 => 80% |
| Daily QPS | DAU * requests/user / 86400 | 10k * 8 => 0.926 average |
| Little's Law | L = arrival rate * mean time | 30/s * 1.2s => 36 mean in flight under stable conditions |
| Vector storage | N * dim * bytes * total copies * overhead | 1M*768*4*2*1.5=9.216 decimal GB; estimate only |
| Model cost | R*(1-h)*(Tin*Pin+Tout*Pout)/1e6 | 2.4M, h=25%, 1800/300, $1/$4 => $5400 |
| Good SLI | good eligible requests / eligible requests | 999/1000 = 99.9% |
| Error budget fraction | 1-SLO | 99.9% => 0.001 |
| Burn rate | observed bad fraction / budget fraction | 0.005 / 0.001 = 5x |
| Latency percentile | quantile of observed durations | P95 = value at cumulative 95% (method varies). Do not sum stage percentiles. |

All prices are hypothetical per million tokens. One model call per cache miss, no embedding/retrieval/infra/retry costs. Lab cosine uses zero-vector convention 0; true mathematical cosine is undefined for a zero vector. For empty gold sets, measure abstention separately rather than dividing by zero.
