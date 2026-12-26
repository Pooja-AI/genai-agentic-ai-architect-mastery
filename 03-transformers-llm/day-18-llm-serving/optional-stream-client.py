"""Optional loopback SSE client. Syntax checked only; requires a live local vLLM server."""
import json
import time
import urllib.request

def main():
    body = {"model":"Qwen/Qwen2.5-0.5B-Instruct",
            "messages":[{"role":"user","content":"Explain continuous batching in two sentences."}],
            "max_tokens":64,"temperature":0,"stream":True}
    req = urllib.request.Request("http://127.0.0.1:8000/v1/chat/completions",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type":"application/json","Accept":"text/event-stream"})
    start=time.perf_counter()
    timestamps=[]
    parts=[]
    with urllib.request.urlopen(req,timeout=60) as response:
        # This small example expects single-line SSE JSON data frames.
        for raw in response:
            line=raw.decode().strip()
            if not line.startswith("data:"):
                continue
            data=line[5:].strip()
            if data=="[DONE]":
                break
            event=json.loads(data)
            for choice in event.get("choices",[]):
                text=choice.get("delta",{}).get("content")
                if text:
                    timestamps.append(time.perf_counter())
                    parts.append(text)
    end=time.perf_counter()
    if timestamps:
        print("".join(parts))
        print("Time to first content chunk (s):",timestamps[0]-start)
        if len(timestamps)>1:
            print("Mean inter-content chunk gap (s):",(timestamps[-1]-timestamps[0])/(len(timestamps)-1))
    else:
        print("No text chunks received.")
    print("End-to-end seconds:",end-start)
    print("Chunks are not necessarily tokens; use benchmark CLI for TPOT.")
if __name__=="__main__":
    main()
