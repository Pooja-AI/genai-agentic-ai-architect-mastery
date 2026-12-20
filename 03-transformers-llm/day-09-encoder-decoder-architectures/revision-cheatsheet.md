# Complete revision cheat sheet

| Concept | Takeaway |
|---|---|
| Encoder | Contextual source states |
| Decoder | Target generation states |
| Encoder-only | Representation learning |
| Decoder-only | Causal generation |
| Encoder-decoder | Separate source and target stacks |
| BERT | Encoder-only |
| RoBERTa | Modified BERT training |
| GPT | Decoder-only |
| Llama | Decoder-only family |
| T5 | Text-to-text Seq2Seq |
| BART | Denoising Seq2Seq |
| FLAN-T5 | Instruction-tuned T5 |
| Bidirectional attention | Both sides |
| Causal attention | Current and past |
| Self-attention | Same sequence QKV |
| Cross-attention | Different Q and KV sequences |
| Encoder query | Source states |
| Decoder query | Target states |
| Cross-attention key | Encoder states |
| Cross-attention value | Encoder states |
| Source sequence | Input |
| Target sequence | Desired output |
| Contextual representation | Context-dependent state |
| Task-specific head | Downstream output layer |
| Classification head | Class logits |
| Token classification | Per-token labels |
| Extractive QA | Answer positions |
| Generative QA | Answer tokens |
| MLM | Selected corrupted tokens |
| CLM | Next-token prediction |
| NSP | Next sentence prediction |
| Span corruption | Reconstruct missing spans |
| Sentinel token | Marks missing span |
| Seq2Seq | Conditional generation |
| Teacher forcing | Ground-truth history |
| Exposure bias | Training-inference history mismatch |
| BOS | Beginning token |
| EOS | Ending token |
| Shifted targets | Next-token labels |
| Autoregressive factorization | Product of conditional probabilities |
| Conditional generation | Generate given source |
| Vocabulary logits | Unnormalized token scores |
| Cross-entropy | Prediction loss |
| CLS pooling | Designated state |
| Mean pooling | Average valid states |
| Sentence embedding | Fixed-width sequence vector |
| Contrastive learning | Train similarity relationships |
| Bi-encoder | Independent encoding |
| Cross-encoder | Joint relevance scoring |
| Vector retrieval | Indexed vector search |
| Reranking | Reorder candidates |
| RAG | Retrieval-augmented generation |
| KV cache | Runtime key/value activations |
| Encoder memory | Source states |
| Cross-attention cache | Reusable source KV |
| Prefill | Initial prompt processing |
| Decode | Incremental generation |
| Intent classification | Request category |
| Agent orchestration | Planning and tools |
| Architecture selection | Match model to task |

# Mathematical intuition
| Concept | Formula |
|---|---|
| Encoder | H_enc = Encoder(X) |
| Decoder | H_dec = Decoder(Y,H_enc) |
| Self-attention | Q=XWQ, K=XWK, V=XWV |
| Cross query | Q=H_dec WQ |
| Cross key/value | K=H_enc WK, V=H_enc WV |
| Attention | softmax(QK^T/sqrt(dk)+M)V |
| Cross scores shape | B × H × T × S |
| Causal mask | 0 for j<=i, -inf otherwise |
| MLM loss | -sum over selected i log P(x_i given corrupted X) |
| CLM probability | product_t P(x_t given x_<t) |
| CLM loss | -sum_t log P(x_t given x_<t) |
| Seq2Seq probability | product_t P(y_t given y_<t,X) |
| Seq2Seq loss | -sum_t log P(y_t given y_<t,X) |
| Masked pooling | sum(m_i H_i)/sum(m_i) |
| Encoder attention | O(S²d) |
| Decoder attention | O(T²d) |
| Cross-attention | O(STd) |
| MHA weights | 4d² |
| FFN weights | 2d*dff |
| Encoder/causal block | 4d²+2d*dff |
| Seq2Seq decoder block | 8d²+2d*dff |

For d=768,dff=3072: MHA=2,359,296; FFN=4,718,592; encoder/causal block=7,077,888; cross-attending decoder=9,437,184. Excludes biases/norm, assumes conventional MHA and equal widths. Dense attention arithmetic for Seq2Seq: O(Ne*S²*d+Nd*T²*d+Nd*S*T*d); not total model compute.

Worked cross-attention: Q=[1,2], K=[[1,0],[0,1],[1,1]], V=[[10,0],[0,10],[10,10]]. Scores [1,2,3]/sqrt(2); softmax approximately [.140,.284,.576]; output approximately [7.16,8.60].

## Traps
- Not every Transformer has both stacks.
- BERT/GPT differ in connectivity and objectives, not just size.
- Causal models can understand preceding documents.
- Encoder states are not automatically sentence embeddings.
- Mean pooling alone does not guarantee retrieval quality.
- Standard GPT lacks encoder cross-attention.
- Cross Q is target; KV source.
- Cross scores may be rectangular.
- Source mask is not normally causal.
- Cross-encoder is not encoder-decoder.
- Cross-encoder can use self-attention.
- Teacher forcing permits parallel training.
- MLM loss uses selected positions.
- MLM differs from CLM.
- Decoder embeddings are possible.
- Translation quality is model-dependent.
- Seq2Seq is not always larger.
- Both generative families can cache KV.
- Not every task needs an LLM.
- Architecture alone does not guarantee tool use.
