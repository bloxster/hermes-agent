#!/usr/bin/env python3
"""Apply codex line fixes with skeleton checks.
Usage: lead-review-apply.py <worktree> <items.json> <outdir> <report.json> [locale]
Rejects a line when URLs, inline code, markup chars ([]()`*_<>|#) or protected-name counts change,
or when the file line changed since collection. report.json lists applied (id, old, new) and rejected."""
import json, sys, re, pathlib, collections
wt = pathlib.Path(sys.argv[1]); items = json.load(open(sys.argv[2])); outdir = pathlib.Path(sys.argv[3])
loc = sys.argv[5] if len(sys.argv) > 5 else "el"
idx = {f"{x['page']}:{x['line']}": x for x in items}
fixes = {}
for f in sorted(outdir.glob("b*.json")):
    raw = re.sub(r"^```(json)?|```$", "", f.read_text(encoding="utf-8").strip(), flags=re.MULTILINE).strip()
    try:
        fixes.update(json.loads(raw))
    except Exception as e:
        print("BAD JSON", f, e)
NAMES = ["Zcash", "ZEC", "ZecHub", "Zebra", "Zashi", "Zingo", "Orchard", "Sapling", "Ledger", "Keystone", "NEAR",
         "Zkool", "Zallet", "Zaino", "Ywallet", "UA", "ZIP"]
def skel(s):
    urls = re.findall(r"\]\(([^)]*)\)", s) + re.findall(r'(?:src|href)="([^"]*)"', s)
    return urls, collections.Counter(c for c in s if c in "[]()`*_<>|#"), re.findall(r"`[^`]*`", s)
def names(s):
    return {n: len(re.findall(r"(?<![A-Za-z])" + re.escape(n), s)) for n in NAMES}
ok, rej = [], []
for k, new in fixes.items():
    x = idx.get(k)
    if not x:
        rej.append((k, "unknown id")); continue
    old = x["el"]
    if new == old:
        continue
    so, sn = skel(old), skel(new); why = []
    if so[0] != sn[0]: why.append("urls")
    if so[2] != sn[2]: why.append("code")
    if so[1] != sn[1]: why.append(f"markup {dict(so[1] - sn[1])}->{dict(sn[1] - so[1])}")
    no, nn = names(old), names(new)
    lost = {n: (no[n], nn[n]) for n in NAMES if nn[n] < no[n]}
    if lost: why.append(f"names {lost}")
    if why:
        rej.append((k, "; ".join(why), old, new)); continue
    ok.append((k, old, new))
by_page = collections.defaultdict(list)
for k, old, new in ok:
    page, line = k.rsplit(":", 1); by_page[page].append((int(line), old, new))
applied = 0
for page, lst in by_page.items():
    p = wt / f"translations/{loc}/site" / page
    L = p.read_text(encoding="utf-8").split("\n")
    for line, old, new in lst:
        if L[line - 1] == old:
            L[line - 1] = new; applied += 1
        else:
            rej.append((f"{page}:{line}", "line changed since collect", old, new))
    p.write_text("\n".join(L), encoding="utf-8")
json.dump({"applied": ok, "rejected": rej}, open(sys.argv[4], "w"), ensure_ascii=False, indent=1)
print("fixes", len(fixes), "applied", applied, "pages", len(by_page), "rejected", len(rej))
