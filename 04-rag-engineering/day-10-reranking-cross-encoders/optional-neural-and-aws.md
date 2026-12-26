# Optional real reranker integration (not executed)
The offline lab does not require neural weights. To experiment with an approved real model:
```powershell
python -m pip install sentence-transformers
python optional-cross-encoder.py --model cross-encoder/ms-marco-MiniLM-L6-v2
# If permitted to fetch public model weights:
python optional-cross-encoder.py --allow-download
```
Use local cached model directory when offline. This model and BGE rerankers are examples, not claims about current model quality. Check model license, maximum sequence length, language/domain fit, and hardware requirements. Score activations can differ by model; preserve mapped input IDs and validate returned count/finite scores.
## Managed alternatives
- Cohere Rerank v2 accepts a query, list of text documents, supported model ID and optional top_n, returns result indices and relevance scores. Map indices back to stable source IDs. Do not send unauthorized or sensitive evidence. https://docs.cohere.com/reference/rerank
- Amazon Bedrock Rerank: authorized query and text sources -> supported reranker model -> returned ranked source indices and relevance scores. Bedrock Knowledge Bases also supports reranking in Retrieve/RetrieveAndGenerate with supported configurations. Validate region and model support, IAM, quota and data governance before use. https://docs.aws.amazon.com/bedrock/latest/userguide/rerank.html
- Self-hosted cross-encoder: approved model server -> batching, timeout and size limits, isolation, P95 and cost monitoring. 
No neural runtime was installed here, no API calls made, no credentials requested. The code is provided for optional execution in your environment, not verified live.
