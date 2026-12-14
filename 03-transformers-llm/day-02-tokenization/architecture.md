# Enterprise architecture
| Scenario | Design decision | Validation |
|---|---|---|
| RAG | Chunk with retrieval tokenizer; enforce generation budget separately | Recall, groundedness, truncation rate |
| Multi-agent | Budget each step and total trajectory; cap loops | Tokens per successful task |
| Multilingual | Benchmark token fertility by language | Quality and cost by language |
| Gateway | Count serialized prompts, reserve output, reject or summarize oversized requests | Budget violations, latency |
| Serving | Bucket by length, mask padding, monitor prefill/decode separately | TTFT, throughput, memory |
| Fine-tuning | Preserve tokenizer/checkpoint compatibility | Domain quality and regressions |
| Security | Validate Unicode and untrusted content; separate data from instructions | Injection and parser tests |

## Example: enterprise incident assistant
Retrieve exact error codes using lexical search plus semantic retrieval. Deduplicate results and pack relevant passages into a token budget. Preserve document boundaries and source IDs. Reserve output tokens and account for tool definitions. If evidence exceeds the budget, rerank or summarize with provenance rather than silently truncating critical policy. Log token counts and model/tokenizer versions, not sensitive prompt content by default.

Tokenization is not a security boundary: prompt injection requires authorization, tool controls and validation beyond text filtering.
