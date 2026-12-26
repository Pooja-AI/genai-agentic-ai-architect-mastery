# Mathematical intuition
## Formula derivation and meaning
For query q, sum over unique query tokens in this lab:
$$
s(q,d)=\sum_{t\in q\cap d}\log\left(1+\frac{N-df_t+0.5}{df_t+0.5}\right)\frac{(k_1+1)f_{t,d}}{f_{t,d}+k_1(1-b+bL_d/\bar L)}.
$$
Classic Robertson IDF can be negative for ubiquitous terms; this positive variant avoids negative contributions. Let A = k1(1-b+b*dl/avgdl). The derivative of TF factor with respect to f is (k1+1)A/(f+A)^2 for A>0; the second derivative is negative for f>=0. Hence the marginal contribution declines as term count rises. If length increases with f fixed, normalization raises the denominator when b>0. If k1=0 or A=0, a present term contributes its full saturated constant; absence is handled as zero.
## Worked problem: one term
N=100, df=5, f=2, dl=80, avgdl=100, k1=1.2, b=.75.
1. IDF = ln(101/5.5) = 2.910372.
2. Relative length = .8. Normalizer = .25+.75*.8 = .85.
3. TF factor = 4.4/(2+1.02) = 1.456954.
4. Score = 4.240277 (approximately).
For a second candidate with f=2 and dl=160, factor=4.4/(2+1.74)=1.176471: same term, lower score.
## Worked problem: two terms and equal length
N=100, df1=5, df2=10, f1=f2=2, dl=avgdl=100. TF factor = 4.4/3.2 = 1.375. IDFs are 2.910372 and 2.263745. Total = 7.114412. Adding terms increases the score; score is not a probability.
## Parameter intuition
- b=0: TF factor independent of length. b=1: full length ratio. Tune on validation data, not the test set.
- k1=0: presence/absence, with IDF. k1=1.2: f=1,2,5 at average length produce 1,1.375,1.774. k1 rises: weaker saturation for repeated terms; very large k1 approaches scaled linear TF for fixed f.
- df increases: IDF declines monotonically because IDF = ln((N+1)/(df+.5)).
- At average length, f=1 always yields TF factor 1 for any valid k1.
## Evaluation
Recall@k = relevant hits in top k / number of relevant docs, averaged here across queries. With one gold document, recall@k equals hit rate. MRR = mean reciprocal rank of first relevant hit, missing contributes 0. nDCG rewards graded relevance at high ranks. A difference of one query here changes recall by 1/11, so avoid estimating real quality from this small set.
## Exercise
Calculate the first example with f=5 and dl=80, then predict the effect of b=0. Check with tf_factor and idf_bm25. Build plots of IDF vs df, saturation vs tf, and length effect; compare the curves.
