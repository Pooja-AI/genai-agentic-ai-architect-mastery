# Architecture
```text
IDs → embeddings → [Norm → QKV → positional mechanism → causal attention → output projection → residual → Norm → FFN → residual] × N → final norm → LM head → logits
```
| Stage | Shape (B=2,L=128,d=4096,Hq=32,Hkv=8,f=14336) |
|---|---|
| IDs | [2,128] |
| Hidden / norm / residual | [2,128,4096] |
| Q heads | [2,32,128,128] |
| K,V heads | [2,8,128,128] |
| Logical scores | [2,32,128,128] |
| Gate/up | [2,128,14336] |
| Down | [2,128,4096] |
| Logits (V=128000) | [2,128,128000] |

For ten 16K sequences, raw FP16 weights plus FP16 KV ≈34.95 GiB; ideal INT4 weights plus same cache ≈23.74 GiB. Budget extra runtime memory and benchmark domain accuracy, tool success, TTFT and throughput. MiniGPT uses MHA and learned positions rather than GQA/RoPE, and no KV caching.
