# Optional OpenTelemetry + LangSmith exercise — conceptual, not executed
The offline lab has typed spans but is not OTel export format or SDK.
Read official OTel traces/context propagation and LangSmith evaluation docs
linked in notes. A standard instrumented implementation conceptually creates
request/root context, sets child spans around retrieval calls, rerank and
model, correlates across service boundaries through supported propagation.
Use SDK/provider/collector/exporter with configured backend, pin versions,
secure transport, restrictive attributes and retention. Follow current GenAI
semantic conventions (verify version/support before integration).
 
Pseudocode (not runnable SDK integration):
```python
with tracer.start_as_current_span("rag.request"):
    with tracer.start_as_current_span("rag.retrieve") as span:
        results = scoped_retrieve(verified_identity, query)
        span.set_attribute("app.rag.result_count", len(results))
    # Capture duration histogram/counter before trace sampling.
    # Do NOT attach raw prompt, results, credentials or model text.
```
Custom attribute app.rag.result_count illustrative, not official semantic
convention. Don't send real data unless authorized. For LangSmith configure
approved tracing and online evaluator, redact/limit contents, calibrate
judges to labeled set, record sampling and versions, check retention
settings and vendor governance. Use code evaluators for deterministic scope
and schema, independent review for high risk. No SDK installed/executed,
no telemetry export. AWS CloudWatch model invocation logging may capture
content; configure only after authorization and privacy review.
