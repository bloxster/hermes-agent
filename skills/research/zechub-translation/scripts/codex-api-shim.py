#!/usr/bin/env python3
"""Fake `codex` for the model trial: forwards `codex exec -m <model> ... -o <file> -`
to an OpenAI-compatible chat API (NEAR AI Cloud since 2026-11-13; Venice before), so
translate_page.sh and mask_repair.py run unchanged.

Env: MT_BASE_URL, MT_API_KEY, MT_USAGE_LOG, MT_REASONING (reasoning_effort, optional),
MT_STOP_FILE (touched on HTTP 402 so the driver stops the arm), MT_LOC/MT_PAGE (log tags).
`claude*` model ids without a provider prefix still go to `hermes -z --provider anthropic`
(old arms); NEAR's `anthropic/...` ids go to the API like every other model.
Previous Venice version: codex.venice-20261018.bak.
"""
import json, os, re, sys, time, urllib.request, urllib.error

args = sys.argv[1:]
if not args or args[0] != "exec":
    sys.exit("shim: only `exec` supported")
model = out = None
i = 1
while i < len(args):
    a = args[i]
    if a == "-m": model = args[i + 1]; i += 2; continue
    if a == "-o": out = args[i + 1]; i += 2; continue
    if a in ("-s", "-C", "--color", "-c"): i += 2; continue
    i += 1
prompt = sys.stdin.read()
log = os.environ.get("MT_USAGE_LOG")


def write_log(rec):
    if log:
        rec.update(model=model, loc=os.environ.get("MT_LOC"), page=os.environ.get("MT_PAGE"),
                   reasoning_effort=os.environ.get("MT_REASONING") or None)
        with open(log, "a") as f:
            f.write(json.dumps(rec) + "\n")


if model and model.startswith("claude"):
    import subprocess
    t0 = time.time()
    r = subprocess.run(["hermes", "-z", prompt, "-m", model, "--provider", "anthropic"],
                       capture_output=True, text=True, timeout=840, check=False)
    if r.returncode != 0 or not r.stdout.strip():
        sys.stderr.write(f"shim hermes error rc={r.returncode}: {r.stderr[-300:]}\n"); sys.exit(1)
    with open(out, "w", encoding="utf-8") as f:
        f.write(r.stdout.rstrip("\n") + "\n")
    write_log({"prompt_chars": len(prompt), "completion_chars": len(r.stdout), "secs": round(time.time() - t0, 1)})
    sys.exit(0)

stop = os.environ.get("MT_STOP_FILE")
if stop and os.path.exists(stop):
    sys.stderr.write("shim: arm stopped (402 earlier)\n"); sys.exit(1)
url = os.environ.get("MT_BASE_URL", "https://api.venice.ai/api/v1").rstrip("/") + "/chat/completions"
body = {"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.2}
if os.environ.get("MT_MAX_TOKENS"):
    # NEAR's Anthropic route defaults to 4096 output tokens and returns EMPTY content
    # when it hits the cap, so every arm sets the model's own max (capped at 65536)
    body["max_tokens"] = int(os.environ["MT_MAX_TOKENS"])
if os.environ.get("MT_REASONING"):
    if (model or "").startswith("anthropic/"):
        # NEAR's Claude route rejects reasoning_effort; it passes Anthropic's own controls
        body["thinking"] = {"type": "disabled"}
        body["output_config"] = {"effort": os.environ["MT_REASONING"]}
    else:
        body["reasoning_effort"] = os.environ["MT_REASONING"]
if "venice.ai" in url:
    body["venice_parameters"] = {"include_venice_system_prompt": False, "strip_thinking_response": True}
t0 = time.time()
last = None
d = None
attempt = 0
while attempt < 5:
    attempt += 1
    try:
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={
            "Content-Type": "application/json", "Authorization": "Bearer " + os.environ["MT_API_KEY"]})
        with urllib.request.urlopen(req, timeout=840) as r:
            d = json.loads(r.read())
        break
    except urllib.error.HTTPError as e:
        msg = e.read()[:400].decode("utf-8", "replace")
        last = f"HTTP {e.code}: {msg}"
        if e.code == 400 and "temperature" in body and "temperature" in msg.lower():
            body.pop("temperature"); attempt -= 1; continue  # model rejects sampling params
        if e.code == 400 and body.get("max_tokens", 0) > 8192 and "max" in msg.lower() and "token" in msg.lower():
            body["max_tokens"] = 8192; attempt -= 1; continue
        if e.code == 402:
            if stop:
                open(stop, "w").write(last + "\n")
            write_log({"error": last, "secs": round(time.time() - t0, 1)})
            sys.stderr.write(f"shim error: {last}\n"); sys.exit(1)
        if e.code not in (429, 500, 502, 503, 504): break
    except Exception as e:
        last = repr(e)[:300]
    time.sleep(15 * attempt)
if not d or "choices" not in d:
    write_log({"error": last, "secs": round(time.time() - t0, 1)})
    sys.stderr.write(f"shim error: {last}\n"); sys.exit(1)
msg = d["choices"][0].get("message") or {}
text = msg.get("content") or ""
if isinstance(text, list):
    text = "".join(p.get("text", "") for p in text if isinstance(p, dict))
text = re.sub(r"^\s*<think>.*?</think>\s*", "", text, flags=re.DOTALL)
with open(out, "w", encoding="utf-8") as f:
    f.write(text)
u = d.get("usage") or {}
cd = u.get("completion_tokens_details") or {}
pd = u.get("prompt_tokens_details") or {}
write_log({"prompt_tokens": u.get("prompt_tokens"), "cached_tokens": pd.get("cached_tokens"),
           "completion_tokens": u.get("completion_tokens"), "reasoning_tokens": cd.get("reasoning_tokens"),
           "finish": d["choices"][0].get("finish_reason"), "temperature": body.get("temperature"),
           "out_chars": len(text), "secs": round(time.time() - t0, 1)})
