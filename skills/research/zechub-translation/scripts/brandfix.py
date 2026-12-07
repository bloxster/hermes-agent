#!/usr/bin/env python3
"""Fix brand-spelling findings on touched pages, in English and its translations.

Usage: brandfix.py <worktree> <findings.txt>   (lines: site/<page>|wrong|right)
Build findings from check-brand-spelling.mjs: `write "<right>", not "<wrong>"`.
Replaces WRONG with RIGHT as a whole word (ASCII boundaries, so CJK/Arabic
neighbours still match), never inside a link target, tag or bare URL.
Forms glued after `_` or before `-` are NOT matched: fix those by hand.
"""
import glob, os, re, sys
WT, FIND = sys.argv[1:3]
pairs = {}
for ln in open(FIND):
    f, wrong, right = ln.strip().split("|")
    pairs.setdefault(f, set()).add((wrong, right))
TARGET = re.compile(r"\]\([^)]*\)|<[^>]*>|https?://\S+")
total = 0
for f, ps in pairs.items():
    rel = f[len("site/"):]
    for path in [os.path.join(WT, f)] + sorted(glob.glob(os.path.join(WT, "translations/*/site", rel))):
        with open(path, encoding="utf-8", newline="") as fh: text = fh.read()
        keep = []
        def stash(m):
            keep.append(m.group(0)); return f"\x00{len(keep)-1}\x00"
        masked = TARGET.sub(stash, text)
        for wrong, right in ps:
            rx = re.compile(r"(?<![A-Za-z0-9_/.-])" + re.escape(wrong) + r"(?![A-Za-z0-9_-])")
            masked, n = rx.subn(right, masked); total += n
        out = re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], masked)
        if out != text:
            with open(path, "w", encoding="utf-8", newline="") as fh: fh.write(out)
print("replacements:", total)
