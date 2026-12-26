# Optional real LLM planner contract and AWS example (not executed)
## Planner prompt (adapt to approved LLM)
System: You generate retrieval probes, not answers or tool calls. Return one JSON object with route direct|rewrite|multi|decompose|hyde|clarify, and at most three tasks with search text, facet label and type hybrid|dense|exact. Preserve literal identifiers, explicit versions, negation, date bounds and needed facets. Do not add facts or access scope. Resolve pronouns only from authorized history. Use clarify for uncertain reference or unsupported exact constraints. A HyDE text is hypothetical, not evidence. No tools, URLs or SQL.
Application: supply user question, allowed history, immutable constraint references, allowed routes and budget. Validate schema and semantics outside the LLM; enforce server-side auth, exact lookup, approved stores, allowed filters, task count/length/time, source verification. Reject unexpected properties and invented identifiers. A correct JSON schema is not permission/security verification. Log route and outcome. 
Example output for independent facets:
```json
{"route":"decompose","tasks":[{"type":"hybrid","facet":"dependency_path","text":"Maven dependency tree transitive library path"},{"type":"hybrid","facet":"managed_version","text":"parent POM dependencyManagement managed version"}]}
```
The actual demo does not call a model: it uses deterministic templates and a narrow parser. A production planner needs evaluation on independent cases, including adversarial input and multilingual queries. If external model is authorized, send only minimal scoped data.
## Amazon Bedrock Knowledge Bases
For supported configurations, enable query decomposition in orchestration. Illustrative partial RetrieveAndGenerate request fragment, not a complete invocation (requires actual knowledge base/model identifiers, permission/region and supported config).
```json
{
  "retrieveAndGenerateConfiguration": {
    "type": "KNOWLEDGE_BASE",
    "knowledgeBaseConfiguration": {
      "knowledgeBaseId": "<AUTHORIZED_KB_ID>",
      "modelArn": "<SUPPORTED_MODEL_ARN>",
      "orchestrationConfiguration": {
        "queryTransformationConfiguration": {
          "type": "QUERY_DECOMPOSITION"
        }
      }
    }
  },
  "input": {"text": "How do I trace an indirect dependency and locate its centrally managed version?"}
}
```
Configure authorization and retrieval metadata constraints independently; this fragment does not establish tenant isolation. Documentation: https://docs.aws.amazon.com/bedrock/latest/userguide/kb-test-config.html and https://docs.aws.amazon.com/bedrock/latest/APIReference/API_agent-runtime_QueryTransformationConfiguration.html. No API keys, model downloads or service calls performed.
