# Mock assessment — 100 marks, 30 minutes
Questions 1–10: 5 marks each. Questions 11–15: 10 marks each. Attempt first.

1. Retrieving 3 relevant chunks in top 5 when 6 are relevant gives: A) P=.5 R=.6 B) P=.6 R=.5 C) both .6 D) both .5.
2. First relevant hit at rank 4. RR? A) 4 B) .5 C) .25 D) 0.
3. Which is most sensitive to graded ranking? A) count docs B) MRR only C) nDCG D) token count.
4. Answer is fully supported but omits required review. Which? A) high faithfulness, low completeness B) perfect correctness C) no grounding D) empty context.
5. Required reference claims are supported by context. Which primarily measures that? A) TTFT B) context recall C) MRR D) cost.
6. Unknown exact version; safest response when evidence insufficient? A) guess B) retrieve stale unauthorized source C) abstain/clarify D) judge score alone.
7. A citation points to restricted tenant evidence. Best release action? A) ignore high accuracy B) hard block and investigate C) average citation precision only D) expand roles.
8. Why reverse order in pairwise LLM judge? A) remove all hallucinations B) mitigate position bias C) reduce retrieval count D) create ground truth.
9. Why use same queries and snapshots for baseline/candidate? A) paired comparison B) guarantee significance C) avoid test labels D) lower output tokens.
10. Can stage p95 times be summed for request p95? A) always B) when same library C) generally no; measure end-to-end D) only if using LLM.
11. Gold {A,B,C,D}, ranking [X,A,Y,B,Z]. Calculate P@5, R@5, F1, RR and AP@5 using min(K,R).
12. Grades at ranks [1,3,0]. Compute DCG, ideal DCG, nDCG (gain 2^rel-1). Explain why reordered evidence improves nDCG but not binary recall.
13. Reference four facts, context supports two, answer contains all four correct reference claims. Calculate faithfulness, claim P/R/F1. If two citations are valid covering 2 claims and one invalid link, calculate citation precision and coverage. Explain why correctness does not justify unsupported output.
14. A model judge gets TP=45, FP=10, FN=5, TN=40. Compute accuracy, precision, recall and describe two mitigation techniques for judge bias.
15. Design an enterprise CI/CD RAG evaluation pipeline for dependency-remediation assistant. Include dataset governance, scope, metrics/slices, safety gates, latency/cost, independent judge calibration and canary/rollback. Explain why improvement of recall alone is insufficient.
