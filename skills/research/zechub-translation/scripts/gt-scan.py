#!/usr/bin/env python3
"""Scan (and optionally repair) Google Translate defects in a sync branch.

Run from the content worktree root after a GT run, BEFORE window-checks:
    python3 gt-scan.py [--base upstream/main] [--locales ak,yo] [--fix]

Checks every translations/<loc>/site/*.md changed since --base, line by line
against the English (line counts match 1:1 for GT output):
  GLUE      link `](url)` or inline `code` followed directly by a letter (GT
            dropped ". ", "). " or " "); --fix inserts exactly the characters
            the English has after the same token.
  LOOP      5 identical consecutive words (GT repetition loop) -> hold the pair
            back: restore main's file AND its sync-state entry.
  AKNUM     bold step heading renumbered `**1. X**` -> `**1.1. X**`; --fix.
  JUNK      stray `1 .` / `. ` between a label colon and a link; --fix.
  BANG      `Name![` where the English has `Name! ([` (image syntax).
  LINECOUNT translation and English line counts differ (no line checks run).
Not covered (use check-numbers + reading): spelled-out or WRONG dates (take
the value from the English line, never from the translated word), invented
or dropped numbers, dropped ". " BEFORE a link.
After --fix: tag every edited pair `+handfix` in translation/sync-state.json.
"""
import argparse, re, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("--base", default="upstream/main")
ap.add_argument("--locales", default="ak,yo")
ap.add_argument("--fix", action="store_true")
a = ap.parse_args()
locs = a.locales.split(",")
files = [f for f in subprocess.check_output(
    ["git", "diff", "--name-only", a.base, "--", "translations/"], text=True).split()
    if f.split("/")[1] in locs and f.endswith(".md")]

LETTER = re.compile(r"[^\W\d_]")

def tokens(t):
    # links, then inline code; finditer is non-overlapping, so backticks pair correctly
    return sorted(list(re.finditer(r"\]\([^)\s]+\)", t)) + list(re.finditer(r"`[^`\n]+`", t)),
                  key=lambda m: m.start())

found = edited = 0
for f in files:
    try:
        en = open(f.split("/", 2)[2], encoding="utf-8").read().split("\n")
        tr = open(f, encoding="utf-8").read().split("\n")
    except FileNotFoundError:
        continue
    if len(en) != len(tr):
        print(f"LINECOUNT {f} en={len(en)} tr={len(tr)}"); found += 1; continue
    changed = False
    for i, t in enumerate(tr):
        e = en[i]
        for _ in range(20):  # GLUE, re-tokenise after each insert
            hit = next((m for m in tokens(t) if m.end() < len(t) and LETTER.match(t[m.end()])), None)
            if not hit:
                break
            tok = hit.group(0); k = e.find(tok)
            pm = re.match(r"([^\w\s`\[]*\s)", e[k + len(tok):]) if k >= 0 else None
            found += 1
            if not pm:
                print(f"GLUE {f}:{i+1} {tok[:40]} (English has no separator here; check by hand)")
                break
            print(f"GLUE {f}:{i+1} +{pm.group(1)!r} after {tok[:40]}")
            if not a.fix:
                break
            t = t[:hit.end()] + pm.group(1) + t[hit.end():]; changed = True
        w = t.split()
        for j in range(len(w) - 4):
            if len(set(w[j:j + 5])) == 1 and len(w[j]) > 2 and not w[j].startswith(("|", "-", "#")):
                print(f"LOOP {f}:{i+1} '{w[j]}' repeated -> hold the pair back"); found += 1; break
        m = re.match(r"\*\*(\d+)\.1\. ", t)
        if m and e.startswith(f"**{m.group(1)}. "):
            print(f"AKNUM {f}:{i+1}"); found += 1
            if a.fix:
                t = f"**{m.group(1)}. " + t[m.end():]; changed = True
        if re.search(r":\s*\d?\s*\.\s+\[", t) and not re.search(r":\s*\d?\s*\.\s+\[", e):
            print(f"JUNK {f}:{i+1} {t[:80]}"); found += 1
            if a.fix:
                t = re.sub(r":\s*\d?\s*\.\s+\[", ": [", t); changed = True
        if re.search(r"\w!\[", t) and not re.search(r"\w!\[", e):
            print(f"BANG {f}:{i+1} (restore the English ' (' before the link)"); found += 1
        tr[i] = t
    if changed:
        open(f, "w", encoding="utf-8").write("\n".join(tr)); edited += 1
print(f"{len(files)} files scanned, {found} finding(s)" + (f", {edited} file(s) edited" if a.fix else ""))
sys.exit(1 if found and not a.fix else 0)
