# Mathematical intuition — worked examples

## 1. Precision, Recall, F1
K=5, relevant corpus IDs {A,B,C,D}, retrieved [X,A,Y,B,Z], 2 hits.
$$P@5=2/5=.4,\quad R@5=2/4=.5$$
$$F1=2PR/(P+R)=.4444$$
P@K denominator here requested K; alternative uses returned result count.
F1 balances P/R, not evidence completeness. Zero positives -> separate slice.

## 2. Reciprocal rank and MRR
First hit at rank 2 -> RR=1/2=.5. Three queries with ranks 1,2,none:
$$MRR=(1+1/2+0)/3=.5$$
Even at RR=1, missing required second source means incomplete evidence.

## 3. AP and MAP
AP@K = sum(P@i * rel_i) / min(K,R) (our convention), R total relevant.
For [X,A,Y,B,Z], hits at positions 2 and 4 -> AP=(1/2+2/4)/4=.25.
Mean across queries is MAP. Other AP conventions divide by total relevant
even if R>K; always document it. Ragas context precision can divide by number
of relevant retrieved chunks instead; in this example (.5+.5)/2=.5.

## 4. nDCG
For graded ranking [1,3,0] at K=3:
$$DCG=\sum_{i=1}^K(2^{rel_i}-1)/\log_2(i+1)$$
DCG=1+7/log2(3)+0=5.4165. IDCG with [3,1,0] = 7+1/log2(3)=7.6309.
nDCG≈.7098. Reordering to ideal gives 1; all irrelevant/no-positive -> undefined
by lab convention. Exponential gain penalizes misses of highly relevant docs.

## 5. Faithfulness versus reference quality
Reference {build, gate, review, no-self}. Retrieved {build, gate}, answer
{build, gate}. Faithfulness=2/2=1; reference precision=2/2=1,
recall=2/4=.5, F1=.6667. Context coverage=.5.
If answer has all four facts but retrieval only build/gate:
Faithfulness=.5; reference precision/recall/F1=1. A fact being present in
context doesn't guarantee source correctness, validity or permissions.

## 6. Citation quality
Answer has 4 claims. Three valid claim-to-source links covering 2 distinct
claims and one invalid link. Citation precision=3/4=.75;
coverage=2/4=.5. Distinguish link-level and claim-level denominators.
An unauthorized citation is a hard security defect even with good averages.

## 7. Macro vs micro
Query A has 1/1 correct, B has 2/4 correct. Macro=(1+.5)/2=.75.
Micro=(1+2)/(1+4)=.6. Slices and weighting should reflect product goals.
For abstaining, report coverage (fraction of eligible requests answered),
accuracy among answered and correctness of abstention. Example 80/100 answered,
72 correct: conditional accuracy=.9, unconditional correct-answer rate=.72.
Unknown/unanswerable requests may correctly abstain; define task success.

## 8. Paired delta and bootstrap
For baseline a_i and candidate b_i on same queries, delta = mean(b_i-a_i).
Resample query IDs with replacement, recompute delta many times. Percentile
interval is e.g. 2.5th and 97.5th percentiles of resampled deltas. Lab +.0667,
[0,.1667] from 1,000 seeded samples. Small authored corpus, nonrepresentative.
Don't interpret as proof candidate is superior in production.

## 9. Tail latency and cost
Illustrative 100 requests: 95 at 100ms, 5 at 1000ms.
Nearest-rank p95 is 100ms; linear interpolation (type 7, code convention)
is 145ms. Exact percentile convention matters. p99 is 1000ms in both;
actual distributions require enough data. TTFT vs total time differ.
Don't sum stage percentiles as if they were request percentiles.
Hypothetical prices $2/1M input tokens and $8/1M output tokens, 1000 input,
500 output: (1000*2+500*8)/1e6=$.006, excluding other costs.
At 10k requests, model-only illustrative cost $60. If 80% succeed,
model-only cost/success=$.0075. Include retry and judge costs separately.

## 10. Judge calibration
On 100 human-labeled answers, assume TP=45, FP=10, FN=5, TN=40.
Precision=45/55=.818, recall=45/50=.9, specificity=40/50=.8,
accuracy=.85, F1=.857. For binary pass/fail, expected chance agreement with
human positive fraction .5 and judge positive fraction .55 is .5.
Cohen's kappa=(.85-.5)/(1-.5)=.7. These are hypothetical figures, not actual
judge validation. Choose thresholds considering asymmetric error costs and
uncertainty; high-risk cases need human review.
