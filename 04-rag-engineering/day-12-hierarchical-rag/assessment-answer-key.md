# Answer key — 100 marks
1. (5) Precise small search unit (2) plus sufficient neighboring context/qualification (3).
2. (5) Document/root, section parent, child evidence span (3); stable versioned links and offsets (2).
3. (5) Parent text ranked directly (2); child ranks drive parent expansion (3).
4. (5) Avoid duplicate context/cost and correlated hits (3); child references ground precise citations (2).
5. (5) Structural source hierarchy (2); RAPTOR recursive embedding/clustering/summarization (3).
6. (5) Top-down chooses coarse routes then descendants, may prune relevant root (3); bottom-up leaf hits expand, may miss broader topics or flood context (2).
7. (5) Rerank reorders (2); extractive retains source spans (2); abstractive generates summary, fidelity risk (1).
8. (5) Mixed ACL/tenant/revision can differ (3); recheck and materialize eligible spans only (2).
9. (5) Negation/conditions can change meaning (3); offsets map to source (2).
10. (5) Synthetic, authored links and gold, word proxy, no actual LLM/vector benchmark (3); independent labels, actual tokenizer and load tests (2).
11. (10) Child stride150, count11 (4), parent count2 (2), raw (11+2)*768*4=39,936 bytes (4).
12. (10) 5000 evidence tokens (4), floor(5000/800)=6 parents (2), (1200-450)/1200=62.5% (4).
13. (10) A,X: recall .5, precision .5, complete0, density20/80=.25 (3); A,B,X: recall1, precision2/3, complete1, density40/100=.4 (3); A,B: recall1, precision1, complete1, density1 (3); compare why qualifier matters (1).
14. (10) versioned stable IDs+offsets (2); trusted ACL before search/rehydration (3); preserve complete linked bundles+citation (2); shorter safe bundle or abstain, suppress forbidden qualifier-dependent anchor (3).
15. (10) independent labels and comparable budgets (2); span recall/precision/complete/coverage (3); citation/faithfulness and ACL negative tests (3); tokenizer counts, P95/cost and load (2).
90–100 strong on topic; 80–89 revise; 65–79 repeat lab; below 65 revisit fundamentals. Not hiring prediction.
