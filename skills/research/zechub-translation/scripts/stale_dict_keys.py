#!/usr/bin/env python3
"""List website dictionary keys whose ENGLISH changed after a locale translated them.

The dictionary sync only fills MISSING keys, so an English string that is edited
later stays old in every locale forever. This compares git-blame commit times
of each leaf key line in dictionaries/en.json vs dictionaries/<loc>.json on
origin/main: a key is stale when the English line is newer (60 s slack).

Usage: stale_dict_keys.py <zechub-wiki clone> <loc> [<loc> ...]
Writes stale_keys.json in the cwd and prints counts + most common keys.
menuLabels.* keys contain dots; handle them separately when mapping back.
"""
import collections, json, re, subprocess, sys

R = sys.argv[1]

def blame(f):
    out = subprocess.run(['git', '-C', R, 'blame', '--line-porcelain', 'origin/main', '--', f],
                         capture_output=True, text=True, check=False).stdout
    res, t = [], None
    for l in out.split('\n'):
        if l.startswith('committer-time '):
            t = int(l.split()[1])
        elif l.startswith('\t'):
            res.append((t, l[1:]))
    return res

def keyed(f):
    stack, m = [], {}
    for t, line in blame(f):
        s = line.strip()
        mm = re.match(r'"((?:[^"\\]|\\.)*)"\s*:\s*(.*)$', s)
        if mm:
            k, rest = mm.groups()
            if rest.startswith('{'):
                stack.append(k); continue
            m['.'.join(stack + [k])] = t
        elif s.startswith('}') and stack:
            stack.pop()
    return m

en = keyed('dictionaries/en.json')
summary = {}
for loc in sys.argv[2:]:
    lo = keyed(f'dictionaries/{loc}.json')
    summary[loc] = [k for k, t in en.items() if k in lo and t > lo[k] + 60]
json.dump(summary, open('stale_keys.json', 'w'), indent=1)
for loc, v in summary.items():
    print(loc, len(v))
print('most common:', collections.Counter(k for v in summary.values() for k in v).most_common(25))
