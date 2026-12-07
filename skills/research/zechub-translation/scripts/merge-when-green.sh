#!/usr/bin/env bash
# Merge a ZecHub/zechub PR once every REQUIRED check passed on its current head.
# Usage: merge-when-green.sh <pr-number>   (run in the background with notify)
# BEHIND -> update-branch and wait; any required check red -> stop (exit 2).
N=$1; R=ZecHub/zechub
REQ="protected-terms hash-lib-tests menu-titles-fresh manifest-invariants frontmatter-parity curation-check"
for i in $(seq 1 60); do
  st=$(gh pr view "$N" -R $R --json state,mergeStateStatus --jq '"\(.state) \(.mergeStateStatus)"')
  echo "$(date +%H:%M) $st"
  case "$st" in MERGED*) echo DONE-ALREADY; exit 0;; CLOSED*) echo CLOSED; exit 1;; esac
  if [ "${st#* }" = BEHIND ]; then gh api -X PUT "repos/$R/pulls/$N/update-branch" >/dev/null && echo updated-branch; sleep 120; continue; fi
  rows=$(gh pr view "$N" -R $R --json statusCheckRollup --jq '.statusCheckRollup[]? | [((.name // .context) // ""), (.status//""), (.conclusion//""), (.state//"")] | @tsv')
  ok=1
  for c in $REQ; do
    line=$(printf '%s\n' "$rows" | awk -F'\t' -v c="$c" '$1==c' | tail -1)
    concl=$(printf '%s' "$line" | cut -f3); state=$(printf '%s' "$line" | cut -f4)
    if [ "$concl" = FAILURE ] || [ "$state" = FAILURE ]; then echo "RED: $c"; exit 2; fi
    [ "$concl" = SUCCESS ] || [ "$state" = SUCCESS ] || ok=0
  done
  if [ $ok = 1 ] && [ "${st#* }" = CLEAN ]; then
    gh pr merge "$N" -R $R --merge && gh pr view "$N" -R $R --json mergeCommit --jq '"MERGED \(.mergeCommit.oid[:9])"'; exit 0
  fi
  sleep 60
done
echo TIMEOUT; exit 3
