#!/usr/bin/env python3
"""Restamp sync-state entries after a mechanical link/name fix, only where safe.

Usage: restamp-linkfix.py <worktree> <base-ref> <commit>
For every curated English page changed since <base-ref>, a locale entry is
restamped (src -> new English hash, src_commit -> <commit>, tool += +handfix)
only if (a) its src equalled the English hash at <base-ref> (up to date) and
(b) the translation's link-target delta equals the English one. Touched but
already-stale entries get +linkrepair (provenance for check-invariants) and stay
stale for the translation routine. Prints what it left stale.
Needs node on PATH (uses translation/lib/normalize-hash.mjs hashPage).
"""
import json, re, subprocess, sys
from collections import Counter

WT, BASE, COMMIT = sys.argv[1:4]
def git(*a): return subprocess.run(["git", "-C", WT, *a], capture_output=True, text=True, check=False).stdout
def show(ref, path):
    r = subprocess.run(["git", "-C", WT, "show", f"{ref}:{path}"], capture_output=True, check=False)
    return r.stdout.decode("utf-8") if r.returncode == 0 else None
def hashes(texts):
    js = ("import {hashPage} from './translation/lib/normalize-hash.mjs';let d='';"
          "process.stdin.on('data',c=>d+=c).on('end',()=>{console.log(JSON.stringify(JSON.parse(d).map(hashPage)))})")
    r = subprocess.run(["node", "--input-type=module", "-e", js], cwd=WT, input=json.dumps(texts), capture_output=True, text=True, check=False)
    return json.loads(r.stdout)
LINK = re.compile(r"\]\(([^)\s]+)\)|href=\"([^\"]+)\"")
def links(t): return Counter(a or b for a, b in LINK.findall(t or ""))
def delta(a, b):
    d = links(b); d.subtract(links(a)); return {k: v for k, v in d.items() if v}

curated = {l.strip() for l in open(f"{WT}/translation/curated-pages.txt") if l.strip() and not l.startswith("#")}
changed = [p[5:] for p in git("diff", "--name-only", BASE, "HEAD", "--", "site").split("\n") if p.startswith("site/")]
pages = [p for p in changed if p in curated]
raw = open(f"{WT}/translation/sync-state.json").read(); state = json.loads(raw)
olds = hashes([show(BASE, "site/" + p) for p in pages]); news = hashes([show("HEAD", "site/" + p) for p in pages])
done, skipped = 0, []
for p, ho, hn in zip(pages, olds, news):
    en_delta = delta(show(BASE, "site/" + p), show("HEAD", "site/" + p))
    for loc, ent in state.items():
        e = ent.get(p)
        if not e: continue
        tp = f"translations/{loc}/site/{p}"
        if e["src"] != ho:
            if show(BASE, tp) != show("HEAD", tp) and "+linkrepair" not in e["tool"]:
                e["tool"] += "+linkrepair"
            skipped.append((loc, p, "already stale")); continue
        if delta(show(BASE, tp), show("HEAD", tp)) != en_delta:
            skipped.append((loc, p, "link change differs from English")); continue
        e["src"] = hn; e["src_commit"] = COMMIT
        if "+handfix" not in e["tool"]: e["tool"] += "+handfix"
        done += 1
open(f"{WT}/translation/sync-state.json", "w").write(json.dumps(state, ensure_ascii=False, indent=2) + ("\n" if raw.endswith("\n") else ""))
print(f"curated pages changed: {len(pages)}, entries restamped: {done}")
for s in skipped: print("left stale:", *s)
