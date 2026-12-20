# Enterprise architecture
User → intent classifier → supervisor → retrieval / analysis / tool agents → reporting → validation.
| Task | Starting model | Rationale |
|---|---|---|
| Intent, sentiment, NER | trained encoder | efficient discriminative outputs |
| Retrieval | retrieval-trained bi-encoder | precompute document vectors |
| Reranking | cross-encoder | joint query/document scoring |
| Extractive QA | encoder QA head | source spans |
| Translation, summarization | T5/BART or generative LLM | conditional generation |
| Reasoning, supervisor | instruction-tuned LLM | flexible generation |
| Tool calling | tool-trained LLM | structured arguments |
| Reporting | generative LLM | grounded schema output |

Financial operations example: classify incident, retrieve authorized policies, rerank evidence, analyze, execute authorized APIs, validate report. Enforce permissions and schema outside model. Evaluate task accuracy, groundedness, retrieval recall, tool success, p95 latency, throughput, cost per successful task, memory, licensing, security and deployment. Model size alone is not quality. Compare specialized and generative components independently and end-to-end.
