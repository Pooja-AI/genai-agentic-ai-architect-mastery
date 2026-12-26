# Parallel ML, DL, NLP revision (10 minutes)
- ML (4 min): precision/recall, representative eval slices, distribution shift and calibration. A 96% success baseline vs 95% candidate is not proof of equivalent quality; compare sample sizes and intervals; safety-critical failures need separate handling.
- DL (3 min): weight vs activation vs KV memory; data/TP/PP/EP. A 2-GPU tensor-parallel replica is one serving replica, not two independent capacity units. Bandwidth-limited decode can be helped by batching and GQA; evaluate quality and latency.
- NLP (3 min): tokenizer, context truncation, prompt template, RAG grounding. Token counts depend on model/template; truncation can omit authorization or useful evidence if not designed properly. Keep access policy external.
Recall Day 15 prefill/decode, Day 16 quantization, Day 17 efficient transformers and Day 18 serving. Explain which optimization addresses each bottleneck, not just a list.
