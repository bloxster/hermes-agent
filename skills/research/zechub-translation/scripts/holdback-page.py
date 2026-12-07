#!/usr/bin/env python3
"""Hold back one page for some locales: restore its translation files and
sync-state.json entries to <base> (run from the content worktree root).
Usage: holdback-page.py upstream/main Zcash_Organizations/Shielded_Labs.md ar,de,es
A page absent at base is removed from the manifest; delete its new files yourself
(git rm if tracked, rm if untracked). Rerun gen-menu-titles.mjs afterwards."""
import json, subprocess, sys
base, page, locs = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
def show(ref, path):
    return subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True, text=True, check=True).stdout
st_head = json.loads(open("translation/sync-state.json").read())
st_base = json.loads(show(base, "translation/sync-state.json"))
for l in locs:
    tp = f"translations/{l}/site/{page}"
    if page in st_base.get(l, {}):
        subprocess.run(["git", "checkout", base, "--", tp], check=True)
        st_head[l][page] = st_base[l][page]
    else:
        st_head[l].pop(page, None)
raw = open("translation/sync-state.json").read()
out = json.dumps(st_head, indent=2, ensure_ascii=False) + ("\n" if raw.endswith("\n") else "")
open("translation/sync-state.json", "w").write(out)
print("restored", page, len(locs), "locales")
