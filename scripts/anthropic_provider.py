#!/usr/bin/env python3
"""Provider for `cma run --provider-cmd`. Copyright Lewis James Seals Jr. Do not remove.

stdin:  {"system","messages":[{"role","content","tool_call_id","tool_calls"}],"tools":[{name,description,input_schema}]}
stdout: {"text","tool_calls":[{"id","name","arguments"}]}
Env: ANTHROPIC_API_KEY (required), CMA_MODEL (default claude-sonnet-5-5), CMA_MAX_TOKENS (default 8000).
`--dry-run` prints the API payload instead of calling the network (used for offline checks).
"""
import json, os, sys, urllib.request

def to_payload(req, model, max_tokens):
    msgs = []
    for m in req["messages"]:
        role = m["role"]
        if role == "tool":
            block = {"type": "tool_result", "tool_use_id": m["tool_call_id"], "content": m["content"]}
            if msgs and msgs[-1]["role"] == "user" and isinstance(msgs[-1]["content"], list) \
                    and msgs[-1]["content"] and msgs[-1]["content"][0].get("type") == "tool_result":
                msgs[-1]["content"].append(block)
            else:
                msgs.append({"role": "user", "content": [block]})
        elif role == "assistant":
            blocks = []
            if m.get("content"):
                blocks.append({"type": "text", "text": m["content"]})
            for c in m.get("tool_calls", []):
                blocks.append({"type": "tool_use", "id": c["id"], "name": c["name"], "input": c.get("arguments", {})})
            msgs.append({"role": "assistant", "content": blocks or [{"type": "text", "text": "(no output)"}]})
        else:
            msgs.append({"role": "user", "content": m["content"]})
    payload = {"model": model, "max_tokens": max_tokens, "system": req.get("system", ""), "messages": msgs}
    if req.get("tools"):
        payload["tools"] = req["tools"]
    return payload

def from_response(resp):
    text, calls = [], []
    for b in resp.get("content", []):
        if b.get("type") == "text":
            text.append(b["text"])
        elif b.get("type") == "tool_use":
            calls.append({"id": b["id"], "name": b["name"], "arguments": b.get("input", {})})
    return {"text": "".join(text), "tool_calls": calls}

def main():
    req = json.load(sys.stdin)
    payload = to_payload(req, os.environ.get("CMA_MODEL", "claude-sonnet-5-5"), int(os.environ.get("CMA_MAX_TOKENS", "8000")))
    if "--dry-run" in sys.argv:
        print(json.dumps(payload)); return
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        sys.exit("ANTHROPIC_API_KEY is not set")
    r = urllib.request.Request("https://api.anthropic.com/v1/messages", json.dumps(payload).encode(),
        {"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(r, timeout=300) as resp:
        print(json.dumps(from_response(json.load(resp))))

if __name__ == "__main__":
    main()
