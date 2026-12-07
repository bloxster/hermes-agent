#!/usr/bin/env python3
"""Codex line-fix pass. Usage: lead-review-fixpass.py <items.json> <outdir> [batch_size] [rules.md]
items.json: [{page, line, el, en}] (el = current translated line, en = aligned English or null).
rules.md: the lead's rules as numbered rules + hard constraints (keep markup/URLs/names, return whole line).
Writes outdir/bNN.json = {"page:line": corrected_line} with only changed lines. Cached per batch.
Needs codex on PATH (export PATH=$HOME/.nvm/versions/node/v22.19.0/bin:$PATH)."""
import json, sys, pathlib, subprocess, concurrent.futures as cf
items = json.load(open(sys.argv[1])); out = pathlib.Path(sys.argv[2]); out.mkdir(exist_ok=True)
B = int(sys.argv[3]) if len(sys.argv) > 3 else 70
rules_path = pathlib.Path(sys.argv[4]) if len(sys.argv) > 4 else pathlib.Path(sys.argv[1]).with_name("rules.md")
RULES = rules_path.read_text(encoding="utf-8")
batches = [items[i:i + B] for i in range(0, len(items), B)]

def run(k):
    res = out / f"b{k:02d}.json"
    if res.exists() and res.stat().st_size > 2:
        return k, "cached"
    payload = [{"id": f"{x['page']}:{x['line']}", "el": x["el"], "en": x["en"]} for x in batches[k]]
    brief = RULES + "\n\nLINES (JSON):\n" + json.dumps(payload, ensure_ascii=False, indent=0) + \
        "\n\nReturn ONLY a JSON object {id: corrected_line} containing ONLY the lines you changed. No prose, no code fence."
    p = subprocess.run(["codex", "exec", "-m", "gpt-5.6-terra", "-s", "read-only", "--ephemeral",
                        "--skip-git-repo-check", "-o", str(res), "-"], input=brief, text=True,
                       capture_output=True, timeout=1500, check=False)
    return k, p.returncode

with cf.ThreadPoolExecutor(4) as ex:
    for k, rc in ex.map(run, range(len(batches))):
        print("batch", k, rc, flush=True)
