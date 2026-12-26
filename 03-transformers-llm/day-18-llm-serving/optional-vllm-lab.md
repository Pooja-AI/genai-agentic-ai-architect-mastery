# Optional live serving lab — compatible Linux GPU or WSL2 environment
This is optional and not executed in the preparation environment. CPU exercises require no model or GPU. See official GPU requirements and installation procedure for your hardware: https://docs.vllm.ai/en/stable/getting_started/installation/gpu/index.html
On Windows, use a supported WSL2 Linux environment and verified GPU passthrough, or a private Linux GPU host. Do not expose this lab to the internet. Check `nvidia-smi` for NVIDIA setups, driver/CUDA compatibility, free memory, checkpoint license and disk access. Follow official installation instructions for the selected platform rather than blindly upgrading drivers. Pin versions and approved model revisions for repeatable tests. Example checkpoint is small for learning, not a recommendation for production.

## 1. Start the local server
In a compatible dedicated virtual environment, install vLLM according to hardware-specific docs, then:
```bash
vllm --version
vllm serve Qwen/Qwen2.5-0.5B-Instruct --host 127.0.0.1 --port 8000 --max-model-len 2048
```
Verify options with `vllm serve --help`. Model download requires network access; the model ID/example assumes backend and chat template support and sufficient GPU memory. Use only approved weights. If model loading fails check available VRAM, GPU support, revision and engine logs. Production: private network plus authenticated TLS gateway, restrict all endpoints, pin revision, protect secrets; loopback sample is a development test only.

## 2. Inspect model and call endpoint
```bash
curl -s http://127.0.0.1:8000/v1/models
curl -s http://127.0.0.1:8000/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"Qwen/Qwen2.5-0.5B-Instruct","messages":[{"role":"user","content":"Explain prefill in one sentence."}],"temperature":0,"max_tokens":64}'
```
Set stream=true to inspect SSE chunks. Streaming content chunks can hold multiple tokens; ignore role-only, usage-only and empty chunks for first-text measurements. Do not expose prompts/tokens in telemetry or logs. OpenAI-compatible does not imply feature parity; validate template, tool-calling parser/model config, stop and usage semantics.

## 3. Benchmark
Use the installed release's `vllm bench serve --help` for parameters. Example for a local OpenAI completions endpoint (not chat):
```bash
vllm bench serve --backend openai --model Qwen/Qwen2.5-0.5B-Instruct \
  --base-url http://127.0.0.1:8000 --endpoint /v1/completions \
  --dataset-name random --random-input-len 256 --random-output-len 64 \
  --num-prompts 50 --request-rate 2
```
Check model-specific endpoint and benchmark flags; use help if the release differs. Synthetic random prompts do not test answer quality, agent tool calls, authorization or retrieval. Try 1, 2, 4, 8 requests/s on your private host after warmup; stop increasing rate when errors, queue growth or SLO violations emerge. Track successful throughput, output tokens/s, p50/p95/p99 TTFT/TPOT/E2E, goodput, memory, and failures/rejections. For cache tests compare warmed same-prefix traffic with cache-cold unique prefixes; keep output length and quality workload comparable. Record GPU, engine/model revisions, cache state and flags. A default flag may already be enabled; inspect actual config. Evaluate `--max-num-batched-tokens`, `--max-num-seqs`, prefix caching and precision one at a time, using documented supported values.

| Run | Config | Load (req/s) | P95 TTFT | P95 TPOT | Good req/s | Errors | GPU memory | Notes |
|---|---|---:|---|---|---|---|---|---|
| baseline | | | | | | | | |
| higher rate | | | | | | | | |
| tuned budget | | | | | | | | |
| repeated prefix | | | | | | | | |

## 4. Client
`python optional-stream-client.py` while the local server runs. It measures first *content chunk* and inter-content-chunk gaps, not exact token timings. No credentials are required by the loopback demo. Stop server with Ctrl+C at end, release unneeded GPU resources and keep any model artifacts according to local policy.

References: https://docs.vllm.ai/en/stable/serving/openai_compatible_server/ and https://docs.vllm.ai/en/stable/benchmarking/cli/
