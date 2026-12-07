#!/bin/bash
# Mask-loss diagnostic: translate one page with the same prompt as
# translate_page.sh (codex path), KEEP the raw output, and show where each
# lost / duplicated / invented placeholder was in the source and the output.
# Usage: bash maskdiag.sh <loc> <rel-page>   (e.g. ko Zcash_Tech/Foo.md)
# Costs one codex call; run as a background process (long pages > 420 s).
set -u
LOC=$1; REL=$2
WT=${WT:-$HOME/zechub-translations/_sync}
TOOL=${TOOL:-$HOME/zcashinside-strategy/zechub/tooling}
OUTD=$HOME/.hermes/cache/scratch/maskdiag/$LOC-$(basename "$REL" .md); mkdir -p "$OUTD"
python3 - "$WT" "$REL" "$OUTD" "$TOOL" <<'EOF'
import sys, json
wt, rel, out, tool = sys.argv[1:5]
sys.path.insert(0, tool)
import mask_spans
terms = json.load(open(f"{wt}/translation/protected-terms.json"))["preserveVerbatim"]
m, mp = mask_spans.mask(open(f"{wt}/site/{rel}", encoding="utf-8").read(), terms)
open(f"{out}/masked.md", "w", encoding="utf-8").write(m)
json.dump(mp, open(f"{out}/map.json", "w"), ensure_ascii=False)
print("placeholders:", len(mp), "words:", len(m.split()))
EOF
HEAD_TEXT="$(python3 "$TOOL/prompt_head.py" "$LOC" "$REL" "$WT")" || { echo "prompt head failed"; exit 2; }
TERMLIST=$(python3 -c "import json;print(', '.join(json.load(open('$WT/translation/protected-terms.json'))['preserveVerbatim']))")
PROMPT="${HEAD_TEXT}

Keep these Zcash ecosystem terms EXACTLY as written, in Latin script (never transliterate or translate them): ${TERMLIST}.

The document contains placeholders of the form ⟦Q0⟧, ⟦Q1⟧, … Each stands for a
span that must survive untouched: a URL, an image, inline code, or a protected
name. Reproduce every placeholder exactly once, exactly as written, in the
position the translated sentence needs it. Never translate, renumber, merge,
drop or invent one.

Translate the Markdown document below. Output only the translation, beginning
directly with the document's own first line. Do not repeat the delimiter line.

[BEGIN DOCUMENT]
$(cat "$OUTD/masked.md")"
# Keep this prompt in step with translate_page.sh; a diagnostic on a different
# prompt proves nothing about the pipeline.
D=$(mktemp -d); printf '%s' "$PROMPT" > "$D/prompt.txt"
timeout -k 60 900 codex exec -m "${CODEX_MODEL:-gpt-5.6-terra}" -s read-only --ephemeral --skip-git-repo-check \
  --color never -C "$D" -o "$OUTD/out.md" - <"$D/prompt.txt" >/dev/null 2>"$OUTD/err.log"
echo "codex rc=$?"; rm -rf "$D"
python3 - "$OUTD" <<'EOF'
import sys, json, re, collections
o = sys.argv[1]
mp = {int(k): v for k, v in json.load(open(f"{o}/map.json")).items()}
src = open(f"{o}/masked.md", encoding="utf-8").read()
out = open(f"{o}/out.md", encoding="utf-8").read()
found = collections.Counter(int(x) for x in re.findall(r"⟦Q(\d+)⟧", out))
lost = [i for i in mp if found[i] == 0]
dup = [i for i, c in found.items() if c > 1]
inv = [i for i in found if i not in mp]
print("lost", [(i, mp[i]) for i in lost], "dup", [(i, mp.get(i), found[i]) for i in dup], "invented", inv)
for i in lost + dup:
    j = src.find(f"⟦Q{i}⟧")
    print(f"-- Q{i} in SOURCE:", src[max(0, j - 120):j + 80].replace("\n", " / "))
    pat = re.escape(mp[i]) if i in lost else f"⟦Q{i}⟧"
    hits = list(re.finditer(pat, out))
    if i in lost and not hits:
        print("   literal text absent from output too: the model DROPPED it")
    for m in hits:
        print("   in OUTPUT:", out[max(0, m.start() - 100):m.end() + 60].replace("\n", " / "))
print("raw output kept in", o)
EOF
