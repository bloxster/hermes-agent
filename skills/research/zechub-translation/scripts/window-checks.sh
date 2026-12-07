#!/usr/bin/env bash
# Content-repo checks for a window/translation branch. Run from the worktree root.
# Prints "<exit> <check> <last log line>"; full logs in $TMPDIR/chk-<check>.log.
export PATH=$HOME/.nvm/versions/node/v22.19.0/bin:$PATH
B=${1:-upstream/main}
run() { local n="$1"; shift; "$@" > "$TMPDIR/chk-$n.log" 2>&1; echo "$? $n $(tail -n1 "$TMPDIR/chk-$n.log" | cut -c1-110)"; }
echo "branch: $(git branch --show-current)"
run invariants node translation/check-invariants.mjs --base $B
run protected node scripts/check-protected-terms.mjs --base $B
run brand-drift node scripts/check-brand-drift.mjs
run brand-spelling node scripts/check-brand-spelling.mjs --base $B
run menu-titles node translation/gen-menu-titles.mjs --check
run verbatim node scripts/check-verbatim-columns.mjs
run hygiene node scripts/check-page-hygiene.mjs --base $B
run alt-text node scripts/check-image-alt-text.mjs
run numbers node scripts/check-numbers.mjs --base $B
run frontmatter node scripts/check-frontmatter.mjs --base $B
run glossary-tests bash -c "node --test translation/glossary/lib/*.test.mjs"
run glossary-validate node translation/glossary/validate.mjs --base $B
run terms-file node scripts/check-terms-file.mjs
# Model replies saved as translations (assistant prose instead of a translation).
# Uses the content repo's own gate when present (shared list translation/model-replies.json);
# the grep fallback covers checkouts older than that gate. Exit 1 = hits found.
if [ -f scripts/check-model-replies.mjs ]; then
  run model-replies node scripts/check-model-replies.mjs --base $B
else
  run model-replies bash -c "! git grep -n -i -E \"Please provide (the|a|your) (Markdown|text|fragment|content)|I cannot translate|I can'?t translate|I am ready to (begin|translate)|nothing to translate|localization process|As an AI\" -- 'translations/*' || exit 1; echo 'no model replies in translations'"
fi
