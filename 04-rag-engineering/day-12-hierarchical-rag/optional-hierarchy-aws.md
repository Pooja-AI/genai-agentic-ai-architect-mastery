# Optional Amazon Bedrock Knowledge Bases hierarchical chunking (not executed)
Managed hierarchical chunking uses parent and child sizes and overlap; it can replace retrieved child chunks with parent chunks so fewer results may be returned than numberOfResults. Validate selected vector store/region/model compatibility and authorization policy. AWS docs caution against hierarchical chunking with S3 vector bucket as vector store. 
Illustrative data-source vector ingestion configuration fragment (not full CreateDataSource request; requires real KB ID, approved source configuration, IAM and service compatibility):
```json
{
  "vectorIngestionConfiguration": {
    "chunkingConfiguration": {
      "chunkingStrategy": "HIERARCHICAL",
      "hierarchicalChunkingConfiguration": {
        "levelConfigurations": [
          {"maxTokens": 1200},
          {"maxTokens": 300}
        ],
        "overlapTokens": 60
      }
    }
  }
}
```
These sizes are example starting points, not optimized values. Use real tokenizer/evaluation, check API constraints and vector metadata limits. This fragment does not enforce application tenant isolation. For mixed sensitivity or mandatory qualifier relationships prefer explicit source-store rehydration using authenticated scopes and exact source offsets; do not assume managed parent expansion meets all requirements. 
Reference https://docs.aws.amazon.com/bedrock/latest/userguide/kb-chunking.html and https://docs.aws.amazon.com/bedrock/latest/APIReference/API_agent_HierarchicalChunkingConfiguration.html
## Advanced optional experiments
- Index child embeddings and parent embeddings separately, preserve parent ID. Compare global ANN and parent-routed ANN with the same evidence/token budgets.
- Implement permitted query-aware sentence extraction and evaluate source offsets/qualifier retention; test abstractive compression separately for factual errors and citation fidelity.
- Add recursive summary nodes (RAPTOR-inspired); summarize only permission-homogeneous material, link summary claims to source leaves; do not call this the full RAPTOR algorithm without clustering and recursive summarization.
No AWS calls, model downloads, actual neural embeddings or summaries executed here.
