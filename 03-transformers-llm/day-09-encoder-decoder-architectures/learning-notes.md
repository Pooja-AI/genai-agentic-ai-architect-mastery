# Day 09 — Encoder, decoder and encoder-decoder
Target: GenAI Architect | 180 minutes | mastery 85%.

An encoder reads the complete valid input and returns contextual token states. A causal decoder predicts the next token from the preceding context. An encoder-decoder separately encodes a source and generates a target through cross-attention. These are architectural tendencies, not exclusive task capabilities.

| Feature | Encoder-only | Decoder-only | Encoder-decoder |
|---|---|---|---|
| Examples | BERT, RoBERTa | GPT, Llama | T5, BART |
| Attention | Bidirectional | Causal | Bidirectional source, causal target, cross-attention |
| Objective | MLM or retrieval training | CLM | Conditional generation |
| Typical output | Hidden states or task logits | Vocabulary logits | Target vocabulary logits |
| Uses | Classification, retrieval, NER | Generation, tools, reasoning | Translation, summarization |

## Encoder
Token and positional embeddings → bidirectional attention → residual/norm → FFN → contextual states → task head. For B=2,L=128,d=768,H=12, hidden states [2,128,768], scores [2,12,128,128], pooled [2,768], binary logits [2,2]. CLS, masked mean, max or learned pooling can produce a sentence vector. Raw BERT pooling is not automatically a strong retrieval model. Contrastive training helps.

## Objectives
Original BERT selects about 15% of tokens; among selected tokens 80% become MASK, 10% random, 10% unchanged. Loss applies to selected positions. Original BERT also uses NSP. GPT uses shifted next-token labels: [10,20,30,40] → [20,30,40,50]. Do not shift twice if the framework does it. Teacher forcing uses known previous targets; inference uses generated history, creating exposure bias. Causal training is parallel across known positions, generation sequential. T5 uses span corruption: `I love <extra_id_0> AI` → `<extra_id_0> learning about <extra_id_1>` (illustrative). BART uses denoising. FLAN-T5 is instruction tuned.

## Decoder and cross-attention
GPT-style blocks omit the original decoder's separate encoder cross-attention. A final prompt position can access the entire preceding document. In Seq2Seq, Q comes from target states, K/V from source states; source padding is masked, not normally future source positions. Source length S and target length T may differ. With B=2,H=12,S=128,T=32,head=64, scores [2,12,32,128], output [2,12,32,64]. Encoder outputs and projected cross-attention K/V can be reused during generation. Decoder self-attention can also use KV caching.

## Enterprise design
Use retrieval-trained bi-encoders for indexed candidate search, cross-encoders for joint query-document reranking, instruction-tuned generative models for supervision and tool use. A cross-encoder can use ordinary bidirectional self-attention; it is not synonymous with cross-attention. Choose based on measured quality, latency, throughput, memory and cost. Tool capability also depends on training, schemas, authorization, validation and orchestration. For financial operations: classify requests, retrieve authorized policies, rerank, analyze, execute validated tools, generate reports and independently check sensitive outputs.
