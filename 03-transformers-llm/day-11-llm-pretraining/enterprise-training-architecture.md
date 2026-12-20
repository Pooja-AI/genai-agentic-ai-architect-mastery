# Enterprise case study — domain LLM for software engineering

Scenario: an enterprise wants a model to answer engineering questions and assist dependency remediation. Most internal knowledge changes often. First compare a managed or self-hosted base model with RAG + read-only tools. Use SFT for response format/tool selection; consider continued pretraining only if broad domain language understanding remains weak. Full pretraining is the highest-risk option.

```mermaid
flowchart LR
  S[Approved source registry] --> R[Raw object storage]
  R --> P[PII, quality, dedup and contamination checks]
  P --> D[Versioned training shards and holdout]
  D --> T[Distributed GPU training]
  T --> C[Encrypted checkpoints]
  T --> E[Independent evaluation]
  E --> G{Release gate}
  G -->|Pass| M[Model registry and staged deployment]
  G -->|Fail| T
  O[Observability and budget controller] -.-> T
```

Illustrative AWS mapping (service selection must be validated against chosen region, availability and workload): S3 for storage, Glue/EMR for preparation, SageMaker or EC2 GPU cluster for training, FSx for Lustre and EFA where suitable for high-throughput data and communication, ECR for images, CloudWatch for telemetry, IAM/KMS/VPC for isolation, Step Functions for orchestration. Keep approved training and test storage logically separate. Encrypt in transit and at rest, restrict access, document model/data licenses, and track provenance. Secret scanning and redaction precede ingestion. Never treat an assistant's retrieved context as automatically approved training material.

| Decision | Evidence required |
|---|---|
| RAG vs adaptation | Baseline grounded QA accuracy, freshness and tool-reliability gaps |
| Dataset | Rights, PII review, quality, language/domain balance and split integrity |
| Hardware and parallelism | Profile peak memory and achieved throughput on pilot |
| Release | Held-out loss and task metrics, safety, privacy, red-team evaluation, cost/latency |
| Operations | Recovery tests, versioning, observability, budget ceiling and rollback |

For a Java vulnerability remediation agent: deterministic Maven dependency discovery, build/test and Git/PR policies should remain tools/workflows, not be entrusted solely to model weights. A model can help explain compatibility and propose fixes; execution must be validated and approved. 
