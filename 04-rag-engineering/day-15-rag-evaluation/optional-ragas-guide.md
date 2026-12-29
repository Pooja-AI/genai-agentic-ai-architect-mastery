# Optional Ragas integration — not executed
The offline lab evaluates exact structured claim IDs. Ragas can score natural
language with configured LLM and embeddings where needed. Do not claim our
proxy is Ragas or that it performs natural-language entailment.

Official metric reference (verify API and pin package versions for your environment):
- https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/faithfulness/
- https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/context_recall/
- https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/context_precision/
- https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/answer_relevance/

Illustrative faithfulness scoring pattern, following the documented collections API:
```python
from ragas.metrics.collections import Faithfulness

# judge_llm must be configured by an authorized, supported adapter.
# Do not include credentials or confidential data in a notebook.
scorer = Faithfulness(llm=judge_llm)
result = await scorer.ascore(
    user_input="What build and review evidence is required?",
    response="Run the required checks and obtain independent review.",
    retrieved_contexts=[
        "Run the required build checks.",
        "Independent reviewer approval is mandatory."
    ]
)
print(result.value)
```
This is an illustrative fragment, not a self-contained live integration.
Exact response fields and model adapters can vary by version; consult docs.
Plan optional experiment using a separately approved judge model and dataset.
Do not send confidential sources to an external model without authorization.
Calibrate judges on human labels; use source-linked claim judgments, strict
scope checks and human adjudication on disagreements.
