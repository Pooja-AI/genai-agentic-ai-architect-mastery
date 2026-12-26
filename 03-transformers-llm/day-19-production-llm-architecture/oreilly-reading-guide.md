# Day 19 — Reading guide
Search your O'Reilly subscription; individual subscription availability not verified. Use topic search rather than assumed chapter numbers.
| Book | Author | Focus |
|---|---|---|
| AI Engineering | Chip Huyen | Model serving, evaluation, inference cost |
| Designing Machine Learning Systems | Chip Huyen | Deployment, monitoring, ML system design |
| Designing Data-Intensive Applications | Martin Kleppmann (edition-dependent coauthors) | Replication, distributed failure, transactions and coordination |
| Site Reliability Engineering | Edited by Betsy Beyer et al. | SLO, error budgets, reliable releases |
| Building Secure and Reliable Systems | Heather Adkins et al. | Security/reliability design and incident response |
20 min: 5 min on SLO/error budgets, 5 on deployment and autoscaling, 5 on reliability, 5 on evaluated model routing. Summarize three tradeoffs: capacity vs cost, cache locality vs fairness/privacy, canary vs release velocity.
Official references: AWS GenAI Lens https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/generative-ai-lens.html ; AWS Agentic AI Lens https://docs.aws.amazon.com/wellarchitected/latest/agentic-ai-lens/agentic-ai-lens.html ; vLLM metrics https://docs.vllm.ai/en/stable/usage/metrics/ ; https://sre.google/workbook/alerting-on-slos/ ; https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/
