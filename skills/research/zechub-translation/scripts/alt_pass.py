#!/usr/bin/env python3
"""Alt-text pass for a regenerated locale (engine-migration.md, post-regen alt pass).

Usage: alt_pass.py <worktree> <loc> collect|apply
  collect: write <loc>-alt/alt-todo.json {id: english_alt} for image alts with no
           target-script letter (skips file names, '... Logo', one-word labels, alts
           containing a nested [label](url) — the model drops the link) + the prompt file.
  apply:   read <loc>-alt/alt-out.txt {id: text} (model answer), validate (target script
           present, digits kept, no [ ] |), replace ![en] -> ![loc] exactly, write the
           touched page list to alt-touched.txt (tag the manifest +handfix separately).
"""
import json
import re
import sys
from pathlib import Path

WT, LOC, MODE = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
D = Path.home() / "zechub-translations" / f"{LOC}-alt"
D.mkdir(exist_ok=True)
SCRIPT = {"ar": r"[\u0600-\u06FF]", "fa": r"[\u0600-\u06FF]", "hi": r"[\u0900-\u097F]"}[LOC]
ROOT = WT / "translations" / LOC / "site"


def alts(text):
    """Yield (start, end, alt) for every ![alt] with balanced brackets."""
    i = 0
    while True:
        i = text.find("![", i)
        if i < 0:
            return
        depth, j = 0, i + 1
        while j < len(text):
            ch = text[j]
            if ch == "[":
                depth += 1
            elif ch == "]":
                depth -= 1
                if depth == 0:
                    break
            elif ch == "\n" and depth:
                break
            j += 1
        if j < len(text) and text[j] == "]" and depth == 0:
            yield i, j + 1, text[i + 2:j]
        i += 2


def wanted(a):
    a = a.strip()
    if not a or re.search(SCRIPT, a) or not re.search(r"[A-Za-z]", a):
        return False
    if "](" in a:  # alt with a nested link: the model drops the link; hand-fix instead
        return False
    if re.fullmatch(r"[\w\-. ]+\.(png|jpe?g|gif|webp|svg)", a, re.IGNORECASE):
        return False
    if re.search(r"\blogo\b", a, re.IGNORECASE) and len(a.split()) <= 4:
        return False
    if len(a.split()) < 2:
        return False
    return True


if MODE == "collect":
    uniq = {}
    for f in sorted(ROOT.rglob("*.md")):
        for _, _, a in alts(f.read_text(encoding="utf-8")):
            if wanted(a) and a not in uniq.values():
                uniq[f"A{len(uniq) + 1}"] = a
    (D / "alt-todo.json").write_text(json.dumps(uniq, ensure_ascii=False, indent=1), encoding="utf-8")
    g = json.loads((WT / "translation/glossary" / f"{LOC}.json").read_text(encoding="utf-8"))
    terms = "\n".join(f"- {k} -> {v['target']}" for k, v in g["terms"].items())
    prot = json.loads((WT / "translation/protected-terms.json").read_text(encoding="utf-8"))["preserveVerbatim"]
    prompt = (
        f"Translate these image alt texts from the ZecHub wiki (a Zcash education site) into {g['meta']['language_name']}.\n"
        "Rules: natural, concise alt text a native technical writer would write. Keep every brand, product, "
        "project and person name exactly as written in Latin script. Keep numbers and version strings exactly. "
        "Keep quoted on-screen button labels in English inside the locale's quotation marks. No square brackets, "
        "no line breaks, no '|' characters. Use these glossary renderings:\n" + terms +
        "\nProtected names (never translate): " + ", ".join(prot) +
        "\n\nReturn ONLY a JSON object {id: translated_text} covering every id, no code fences.\n\n" +
        json.dumps(uniq, ensure_ascii=False, indent=1)
    )
    (D / "alt-prompt.txt").write_text(prompt, encoding="utf-8")
    print(len(uniq), "alts ->", D / "alt-todo.json")

elif MODE == "apply":
    todo = json.loads((D / "alt-todo.json").read_text(encoding="utf-8"))
    raw = (D / "alt-out.txt").read_text(encoding="utf-8")
    raw = raw[raw.find("{"): raw.rfind("}") + 1]
    out = json.loads(raw)
    mp, rej = {}, []
    for k, en in todo.items():
        t = (out.get(k) or "").strip()
        dig_en = sorted(re.findall(r"\d+", en))
        ok = t and re.search(SCRIPT, t) and not re.search(r"[\[\]|\n]", t) and sorted(re.findall(r"\d+", t)) == dig_en
        if ok:
            mp[en] = t
        else:
            rej.append((k, en, t))
    touched = []
    for f in sorted(ROOT.rglob("*.md")):
        s = f.read_text(encoding="utf-8")
        parts, last, n = [], 0, 0
        for i, j, a in alts(s):
            if a in mp:
                parts += [s[last:i], "![" + mp[a] + "]"]
                last, n = j, n + 1
        if n:
            parts.append(s[last:])
            f.write_text("".join(parts), encoding="utf-8")
            touched.append(str(f.relative_to(ROOT)))
    (D / "alt-touched.txt").write_text("\n".join(touched) + "\n", encoding="utf-8")
    print(f"applied {len(mp)}/{len(todo)}; rejected {len(rej)}; pages {len(touched)}")
    for r in rej:
        print("  REJ", r)
else:
    sys.exit("mode must be collect or apply")
