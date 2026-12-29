# Mock assessment — 100 marks, 30 minutes
1–10 each 5 marks, 11–15 each 10 marks. Attempt before answer key.

1. Which signal links retrieval and generation latency for one request? A) trace B) token cost C) accuracy D) histogram alone.
2. Parallel search children 40ms and 70ms, no join overhead. Parent latency? A) 110 B) 40 C) 70 D) 30.
3. How aggregate p95 across servers? A) average their p95 B) use combined raw/distribution data, compatible histograms C) max mean D) sum p95.
4. Tail sample keeps all errors plus 10% normal. Best SLO denominator? A) retained spans B) evaluated answers only C) all full eligible event counters D) raw prompts.
5. SLO 99%, bad request ratio 4%. Burn? A) .04x B) 1x C) 2x D) 4x.
6. Safe abstention returns within SLO but no answer. Correct evaluation? A) separate service SLI and task disposition B) always fail service C) always perfect faithfulness D) ignore.
7. Unsampled quality must be recorded as: A) 0 B) 1 C) null/unknown with sample count D) average.
8. Confirmed unauthorized output, SLO otherwise high. Best action? A) ignore B) contain and investigate separately from error budget C) increase sampling only D) reduce K.
9. Which is appropriate trace metric dimension? A) raw prompts B) credentials C) unrestricted user ID D) bounded route/version.
10. p95 rises to deadline while timeout rate increases. Best interpretation? A) healthy latency plateau B) censored latency and technical failure; investigate C) no more regression D) average stage p95.
11. Baseline 109/110 good, regression 72/110 good. Calculate both SLIs and burn rates for 99% SLO. Explain why regression is not proof of actual production performance.
12. 50 slow of 1000 requests, retain all slow plus 10% normal. Calculate expected trace count and slow share in sample. Explain selection bias.
13. 3 sampled answerable requests each require 4 facts; recovered 4,2,0. Two answered assert 4 and 3, support 4 and 2. Compute macro coverage/faithfulness; explain denominator.
14. 4000 input at $2/M and 500 output at $8/M, two searches at $.0002 each. Compute request cost. Explain cost per successful task vs per answer and which rates actual billing requires.
15. Design enterprise RAG observability and incident response for Maven assistant. Include trace tree, metrics/quality, sample privacy, multiwindow SLO burn, security alerts, versions/canary/rollback, independent judge calibration.
