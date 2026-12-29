# Optional AWS security architecture exercise — conceptual
No resources provisioned. Use only approved sandbox accounts/fictional data.
Read AWS Bedrock managed knowledge base ACL docs:
https://docs.aws.amazon.com/bedrock/latest/userguide/kb-managed-acl.html
Use verified identity and policy service to establish scope before filtering;
feature filters supplied identity, not authorization itself. Separate tenants
and IAM roles when needed; least privilege and encryption + key policy.
Test source connector ACL revocation, stale indexes, graph and cache reuse,
citation scope, malformed output and approval. Do not send confidential data
to unapproved model endpoints. Guardrails supplement rather than replace
ACL, provenance, tool authorization and independent review.
Create a threat model, test plan, incident/runbook and IaC review; do not
deploy actual write tools until review and secure configuration.
