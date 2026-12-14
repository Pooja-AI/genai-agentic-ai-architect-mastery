# Interview questions and model answers

1. **Can AI exist without ML?** Yes, search, planning and expert rules can implement intelligent behavior without fitting parameters.
2. **What does a model learn?** Parameters that optimize a training objective, not necessarily explicit facts or causal relationships.
3. **Parameters vs hyperparameters?** Weights are learned; learning rate and architecture are typically configured or selected externally.
4. **Why nonlinear activations?** Otherwise stacked affine layers collapse to one affine layer.
5. **Backpropagation vs optimizer?** Backpropagation computes gradients; optimizer updates parameters.
6. **Why self-supervised learning?** Targets come from data itself, enabling large-scale learning without manual labels.
7. **Why not use accuracy for fraud?** Rare positives can be ignored while accuracy stays high; use precision, recall and cost-based thresholds.
8. **What is overfitting?** Learning training-specific patterns that generalize poorly; assess held-out data.
9. **Does RAG train the LLM?** Normally no; it adds retrieved context during inference.
10. **Why does temperature zero not prevent hallucination?** The most probable token can still be factually wrong.
11. **When choose fine-tuning over RAG?** For measured behavior or task adaptation; RAG for fresh external knowledge and citations. They can complement each other.
12. **Agent vs RL agent?** Application agents may use fixed pretrained models and tools without any reward-based learning.
13. **When avoid multi-agent systems?** When a single model or deterministic workflow meets requirements with lower cost, latency and complexity.
14. **How secure tool calls?** Enforce identity and authorization outside the model, validate arguments, use least privilege, approvals and audit logs.
15. **How evaluate an enterprise agent?** Task success, tool correctness, groundedness, unsafe actions, cost, latency, recovery and human review on representative scenarios.
16. **How investigate production degradation?** Compare input distribution, model/prompt versions, retrieval quality, traces, tool errors and latency; reproduce on golden cases before rollback or remediation.
17. **Explain an architecture choice from your resume.** State the business problem, constraints, alternatives, decision, trade-offs, actual evidence and your contribution.
