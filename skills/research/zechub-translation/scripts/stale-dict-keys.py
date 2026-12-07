#!/usr/bin/env python3
"""Find website dictionary keys whose ENGLISH changed after a locale translated them.

The zechub-wiki dictionary sync only fills MISSING keys, so an edited English
string keeps its old translation forever. A key is stale when its en.json line
(git blame commit time) is newer by >60 s than the same key's line in <locale>.json.

Usage: stale-dict-keys.py <zechub-wiki clone> <ref, e.g. origin/main> <locale>...
Writes stale_keys.json ({locale: [dotted keys]}) in CWD, prints counts and the
most common stale keys. menuLabels.* keys contain dots: treat them separately.
"""
import collections, json, re, subprocess, sys

repo, ref, *locs = sys.argv[1:]

def keyed(path):
    out = subprocess.run(['git', '-C', repo, 'blame', '--line-porcelain', ref, '--', path],
                         capture_output=True, text=True, check=True).stdout
    lines, t = [], None
    for l in out.split('\n'):
        if l.startswith('committer-time '):
            t = int(l.split()[1])
        elif l.startswith('\t'):
            lines.append((t, l[1:]))
    stack, m = [], {}
    for t, line in lines:
        s = line.strip()
        mm = re.match(r'"((?:[^"\\]|\\.)*)"\s*:\s*(.*)$', s)
        if mm:
            k, rest = mm.groups()
            if rest.startswith('{'):
                stack.append(k)
                continue
            m['.'.join(stack + [k])] = t
        elif s.startswith('}') and stack:
            stack.pop()
    return m

en = keyed('dictionaries/en.json')
res = {}
for l in locs:
    lo = keyed(f'dictionaries/{l}.json')
    res[l] = [k for k, t in en.items() if k in lo and t > lo[k] + 60]
json.dump(res, open('stale_keys.json', 'w'), indent=1)
for l, v in res.items():
    print(l, len(v))
print('most common:', collections.Counter(k for v in res.values() for k in v).most_common(25))
