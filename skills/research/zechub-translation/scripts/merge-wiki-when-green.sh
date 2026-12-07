#!/usr/bin/env bash
# Merge a ZecHub/zechub-wiki PR once EVERY check on its current head is done and green.
# Usage: merge-wiki-when-green.sh <pr-number>   (background, notify; run the local
# production build first: yarn install --frozen-lockfile && npx next build).
# The fork-PR "Vercel" status stays FAILURE (empty description, vercel.com/git/authorize
# URL) until a team member authorizes the preview, so it is ignored BY NAME.
# BEHIND -> update-branch; any other red check -> stop (exit 2).
N=$1; R=ZecHub/zechub-wiki
IGNORE='authorization required|^Vercel\b'
for i in $(seq 1 60); do
  st=$(gh pr view "$N" -R $R --json state,mergeStateStatus --jq '"\(.state) \(.mergeStateStatus)"')
  echo "$(date +%H:%M) $st"
  case "$st" in MERGED*) echo DONE-ALREADY; exit 0;; CLOSED*) echo CLOSED; exit 1;; esac
  [ "${st#* }" = BEHIND ] && { gh api -X PUT "repos/$R/pulls/$N/update-branch" >/dev/null; echo updated-branch; sleep 120; continue; }
  rows=$(gh pr view "$N" -R $R --json statusCheckRollup --jq '.statusCheckRollup[]? | [((.name // .context) // ""), (.status//""), (.conclusion//""), (.state//""), (.description//"")] | @tsv')
  bad=$(printf '%s\n' "$rows" | awk -F'\t' '$3=="FAILURE"||$4=="FAILURE"||$4=="ERROR"' | grep -v -i -E "$IGNORE" || true)
  [ -n "$bad" ] && { echo "RED:"; echo "$bad"; exit 2; }
  pending=$(printf '%s\n' "$rows" | awk -F'\t' 'NF && !($3=="SUCCESS"||$3=="SKIPPED"||$3=="NEUTRAL"||$4=="SUCCESS")' | grep -v -i -E "$IGNORE" || true)
  # UNSTABLE is accepted: the only non-green status left is the ignored Vercel one.
  if [ -z "$pending" ] && [ -n "$rows" ] && { [ "${st#* }" = CLEAN ] || [ "${st#* }" = UNSTABLE ]; }; then
    gh pr merge "$N" -R $R --merge && gh pr view "$N" -R $R --json mergeCommit --jq '"MERGED \(.mergeCommit.oid[:9])"'; exit 0
  fi
  sleep 60
done
echo TIMEOUT; exit 3
