#!/usr/bin/env python3
"""Compact ZecHub translation status, for cheap routine checks.

    zechub_status.py stale      # stale/missing pages per locale + incoming PRs
    zechub_status.py glossary   # glossary + menus (website dictionaries) per locale
    zechub_status.py all

Read-only on GitHub. Locally it only fetches and moves a dedicated detached
worktree (~/zechub-translations/_status) to upstream/main, so it never disturbs
_sync or a running window. Output is a short plain-text summary meant to be read
by a model (or Gianni) without opening the repos.
"""
import collections, json, os, re, subprocess, sys, tempfile
from pathlib import Path

HOME = Path.home()
SYNC = HOME / "zechub-translations" / "_sync"          # main content clone (has the remotes)
STATUS_WT = HOME / "zechub-translations" / "_status"   # dedicated read-only worktree
WIKI = HOME / "zechub-wiki-fork"                       # website clone (remote 'upstream')
REVIEW = HOME / "zechub-translations" / "review-kits" / "ASSIGNMENTS.md"
SKILL_SCRIPTS = Path(__file__).resolve().parent
NODE_BIN = HOME / ".nvm" / "versions" / "node" / "v22.19.0" / "bin"
MENU_PREFIXES = ("menuLabels.", "exploreMenu.", "navigation.", "sideMenu.", "sectionBanners.")
GT_LOCALES = {"ak", "yo"}  # sw codex 2026-10-31 (#2581), ee 2026-11-07, ig 2026-11-09


def sh(cmd, cwd=None, check=True, timeout=600):
    env = dict(os.environ)
    if NODE_BIN.exists():
        env["PATH"] = f"{NODE_BIN}:{env['PATH']}"
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env, check=False)
    if check and r.returncode != 0:
        raise RuntimeError(f"{' '.join(map(str, cmd))} failed: {r.stderr.strip()[-300:]}")
    return r


def refresh_content():
    """Fetch upstream main and park the status worktree on it. Returns short sha + date."""
    sh(["git", "fetch", "-q", "upstream", "main"], cwd=SYNC)
    if not STATUS_WT.exists():
        sh(["git", "worktree", "add", "-q", "--detach", str(STATUS_WT), "upstream/main"], cwd=SYNC)
    sh(["git", "checkout", "-q", "--detach", "--force", "upstream/main"], cwd=STATUS_WT)
    return sh(["git", "log", "-1", "--format=%h %cd", "--date=short"], cwd=STATUS_WT).stdout.strip()


# ---------------------------------------------------------------- stale pages
def report_stale():
    head = refresh_content()
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "st.json"
        sh(["node", "translation/detect-staleness.mjs", "--json", str(out)], cwd=STATUS_WT)
        d = json.load(open(out))
    t = d["totals"]
    print(f"== STALE PAGES (upstream/main {head}) ==")
    print(f"curated {t['curatedPages']} pages x {t['locales']} locales: "
          f"stale {t['stale']}, missing {t['missing']}, high-severity {t['highSeverity']}, "
          f"orphan {t['orphan']}, decurated {t['decurated']}")
    clean, dirty = [], []
    for loc, v in sorted(d["perLocale"].items()):
        n = v["stale"] + v["missing"] + v["orphan"] + v["decurated"]
        (dirty if n else clean).append((loc, v))
    print(f"in sync ({len(clean)}): {' '.join(l for l, _ in clean) or '-'}")
    for loc, v in dirty:
        tag = " [GT]" if loc in GT_LOCALES else ""
        print(f"  {loc}{tag}: stale {v['stale']}, missing {v['missing']}, high {v['highSeverity']}"
              + (f", orphan {v['orphan']}" if v["orphan"] else "")
              + (f", decurated {v['decurated']}" if v["decurated"] else ""))

    by_page = collections.defaultdict(lambda: {"locs": set(), "high": False, "missing": set()})
    for f in d["findings"]:
        if f["status"] not in ("stale", "missing"):
            continue
        p = by_page[f["page"]]
        (p["missing"] if f["status"] == "missing" else p["locs"]).add(f["locale"])
        p["high"] |= bool(f.get("highSeverity"))
    if by_page:
        gt_only = [pg for pg, p in by_page.items() if (p["locs"] | p["missing"]) <= GT_LOCALES]
        other = [pg for pg in by_page if pg not in gt_only]
        print(f"pages affected: {len(by_page)} ({len(gt_only)} only in GT locales, {len(other)} also in LLM locales)")
        for pg in sorted(other, key=lambda x: (-len(by_page[x]['locs'] | by_page[x]['missing']), x))[:15]:
            p = by_page[pg]
            print(f"  {'!' if p['high'] else ' '} {pg}: stale {','.join(sorted(p['locs'])) or '-'}"
                  + (f" | missing {','.join(sorted(p['missing']))}" if p["missing"] else ""))
        if len(other) > 15:
            print(f"  ... {len(other) - 15} more")
        if gt_only:
            high = sum(by_page[p]["high"] for p in gt_only)
            print(f"  GT-only backlog: {len(gt_only)} pages ({high} high-severity), held for native glossaries unless decided otherwise")
    unc = d.get("uncuratedSourcePages") or []
    unc = [u for u in unc if not str(u).startswith("site/zechubglobal/") and "zechubglobal/" not in str(u)]
    print(f"uncurated new English pages: {len(unc)}" + (": " + ", ".join(map(str, unc[:8])) if unc else ""))

    # incoming work: open PRs touching site/
    r = sh(["gh", "pr", "list", "-R", "ZecHub/zechub", "--state", "open", "-L", "80",
            "--json", "number,title,author,files"], check=False, timeout=120)
    if r.returncode != 0:
        print("open PRs: gh failed (" + r.stderr.strip()[-120:] + ")")
        return
    curated = set((STATUS_WT / "translation" / "curated-pages.txt").read_text().split())
    prs = []
    for pr in json.loads(r.stdout):
        files = [f["path"] for f in (pr.get("files") or [])]
        site = [f for f in files if f.startswith("site/") and f.endswith(".md")]
        if not site:
            continue
        rel = [f[len("site/"):] for f in site]
        edits = [x for x in rel if x in curated]
        new = [x for x in rel if x not in curated]
        prs.append((pr["number"], pr["author"]["login"], pr["title"][:60], len(edits), len(new)))
    print(f"open PRs touching English pages: {len(prs)}")
    for n, a, title, e, nw in prs[:12]:
        print(f"  #{n} {a}: {title} (curated {e}, not curated {nw})")


# ------------------------------------------------------- glossaries and menus
def flat(o, p=""):
    for k, v in o.items():
        if isinstance(v, dict):
            yield from flat(v, p + k + ".")
        else:
            yield p + k, v


def latest_notes():
    """Last ASSIGNMENTS.md bullet that starts with each locale code."""
    notes = {}
    if REVIEW.exists():
        for line in REVIEW.read_text().splitlines():
            m = re.match(r"-\s+([a-z]{2}(?:-[A-Z]{2})?)\b[ :]", line)
            if m:
                notes[m.group(1).split("-")[0]] = line[2:].strip()
    return notes


def report_glossary():
    head = refresh_content()
    gdir = STATUS_WT / "translation" / "glossary"
    print(f"== GLOSSARIES (content upstream/main {head}) ==")
    gl = {}
    for f in sorted(gdir.glob("*.json")):
        if f.name in ("schema.json", "terms.en.json", "review-instructions.json"):
            continue
        g = json.load(open(f))
        c, ui = 0, 0
        for sec in ("terms", "phrases"):
            for v in (g.get(sec) or {}).values():
                if v.get("status") == "approved":
                    c += 1
                if v.get("applies_to") in ("ui", "both"):
                    ui += 1
        meta = g.get("meta") or {}
        gl[g["locale"]] = (g.get("version"), c, ui, meta.get("last_review"),
                           ",".join(meta.get("language_lead") or []), meta.get("engine"))

    # website dictionaries (menus): upstream/main of zechub-wiki
    sh(["git", "fetch", "-q", "upstream", "main"], cwd=WIKI)
    wiki_head = sh(["git", "log", "-1", "--format=%h %cd", "--date=short", "upstream/main"], cwd=WIKI).stdout.strip()
    ls = sh(["git", "ls-tree", "--name-only", "upstream/main", "dictionaries/"], cwd=WIKI).stdout.split()
    en = dict(flat(json.loads(sh(["git", "show", "upstream/main:dictionaries/en.json"], cwd=WIKI).stdout)))
    dicts = {}
    for p in ls:
        loc = Path(p).stem
        if loc == "en":
            continue
        d = dict(flat(json.loads(sh(["git", "show", f"upstream/main:{p}"], cwd=WIKI).stdout)))
        missing = [k for k in en if k not in d]
        menu_keys = [k for k in en if k.startswith(MENU_PREFIXES)]
        # menu strings identical to English: untranslated OR brand names kept in English on purpose
        menu_same = [k for k in menu_keys if k in d and d[k] == en[k] and re.search(r"[A-Za-z]{3,}", str(en[k]))]
        dicts[loc] = (len(missing), set(menu_same), len(menu_keys))
    # a label kept in English by most native-reviewed locales is a brand/name, not a gap
    reviewed = [l for l in ("it", "id", "pt", "el", "sw") if l in dicts]
    brand = {k for k in en if sum(k in dicts[l][1] for l in reviewed) >= max(1, len(reviewed) - 1)}
    for loc, (mi, same, mt) in list(dicts.items()):
        dicts[loc] = (mi, len(same - brand), mt)

    notes = latest_notes()
    locs = sorted(set(gl) | set(dicts))
    print(f"website dictionaries: upstream/main {wiki_head}, {len(en)} English keys")
    print(f"website menus: 'EN' = menu labels still in English, excluding {len(brand)} names that the reviewed "
          f"locales ({','.join(reviewed)}) also keep in English")
    print(f"{'loc':4} {'glossary (pages+menus terms)':38} {'website menus':22} latest note (ASSIGNMENTS.md)")
    for loc in locs:
        if loc in gl:
            v, c, ui, last, lead, _eng = gl[loc]
            gs = (f"REVIEWED v{v}, {c} terms, {last or '?'}" if c > 20 else f"not reviewed (starter v{v})")
            if lead:
                gs += f", {lead}"
        else:
            gs = "no glossary yet"
        if loc in dicts:
            mi, ms, mt = dicts[loc]
            ds = f"EN {ms}" + (f", missing {mi}" if mi else "")
        else:
            ds = "no website locale"
        note = re.sub(r"^" + loc + r"\b[ :]*", "", notes.get(loc, ""))
        print(f"{loc:4} {gs[:38]:38} {ds:22} {note[:80]}")

    # dictionary keys whose English changed after translation (sync only fills missing keys)
    script = SKILL_SCRIPTS / "stale-dict-keys.py"
    if script.exists():
        with tempfile.TemporaryDirectory() as td:
            r = sh([sys.executable, str(script), str(WIKI), "upstream/main", *sorted(dicts)], cwd=td,
                   check=False, timeout=600)
            sk = Path(td) / "stale_keys.json"
            if r.returncode == 0 and sk.exists():
                s = json.load(open(sk))
                tot = sum(len(v) for v in s.values())
                common = collections.Counter(k for v in s.values() for k in v).most_common(5)
                print(f"dictionary keys with changed English (all locales): {tot}"
                      + (" | most common: " + ", ".join(f"{k} x{n}" for k, n in common) if common else ""))
            else:
                print("stale dictionary keys: check failed (" + (r.stderr.strip()[-120:] or "no output") + ")")

    # review kits waiting as PRs
    r = sh(["gh", "pr", "list", "-R", "ZecHub/zechub", "--state", "open", "-L", "80",
            "--json", "number,title,author,files"], check=False, timeout=120)
    if r.returncode == 0:
        kits = []
        for pr in json.loads(r.stdout):
            fs = [f["path"] for f in (pr.get("files") or [])]
            hit = [f for f in fs if f.startswith("translation/glossary/")]
            if hit:
                kits.append(f"#{pr['number']} {pr['author']['login']}: {pr['title'][:55]}")
        print(f"open PRs touching glossaries/review kits: {len(kits)}")
        for k in kits[:12]:
            print("  " + k)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what not in ("stale", "glossary", "all"):
        sys.exit(__doc__)
    if what in ("stale", "all"):
        report_stale()
    if what == "all":
        print()
    if what in ("glossary", "all"):
        report_glossary()
