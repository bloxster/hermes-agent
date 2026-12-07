#!/usr/bin/env bash
# Parallel full regeneration of ONE locale through sync.mjs on an API engine.
# Prereqs (see references/engine-migration.md, Parallel workers):
#   - worktrees ~/zechub-<loc>-regen-w1..wN detached at the TMP commit
#     (curated pages of <loc> deleted, sync-state["<loc>"] = {});
#   - page lists $LISTDIR/<loc>-regen-w<N>.txt (word-balanced partition of the
#     dry run's missing pages).
# Usage: regen-parallel.sh <loc> <model> <workers> [HH:MM start] [smoke-page]
# Run as a background job with persist_on_release; keep the machine awake with
#   systemd-inhibit --what=idle:sleep bash -c 'while kill -0 <pid>; do sleep 60; done'
source ~/.nvm/nvm.sh >/dev/null; nvm use --lts >/dev/null 2>&1   # BEFORE set -u
set -u
LOC=$1 MODEL=$2 N=$3 START=${4:-} SMOKE=${5:-}
SYNC=~/zcashinside-strategy/zechub/tooling/sync/sync.mjs
LISTDIR=~/zechub-translations
LOG=$LISTDIR/logs/$LOC-regen-$(date +%Y%m%d); mkdir -p "$LOG"
CHUNK=6

run_sync() { # wt pages-csv logfile
  node "$SYNC" --worktree "$1" --engines llm --llm-engine hermes --model "$MODEL" \
    --locales "$LOC" --include-missing --no-brand-hold --pages "$2" \
    --report-json "$3.json" >> "$3" 2>&1
}
pending() { while read -r p; do [ -n "$p" ] && [ ! -f "$1/translations/$LOC/site/$p" ] && echo "$p"; done < "$2"; }

if [ -n "$START" ]; then
  now=$(date +%s); s=$(date -d "today $START" +%s)
  [ "$now" -lt "$s" ] && { echo "sleeping until $START"; sleep $((s - now)); }
fi
echo "start $(date)"

if [ -n "$SMOKE" ]; then
  k=$(grep -lx "$SMOKE" "$LISTDIR"/$LOC-regen-w*.txt | head -1 | sed 's/.*-w\([0-9]*\).txt/\1/')
  wt=~/zechub-$LOC-regen-w$k
  run_sync "$wt" "$SMOKE" "$LOG/smoke.log"; rc=$?
  if [ $rc -ne 0 ] || [ ! -f "$wt/translations/$LOC/site/$SMOKE" ]; then echo "SMOKE FAILED rc=$rc"; exit 1; fi
  echo "smoke ok $(date)"
fi

worker() {
  local n=$1 wt=~/zechub-$LOC-regen-w$1 list=$LISTDIR/$LOC-regen-w$1.txt tries=0 last=-1
  while :; do
    mapfile -t todo < <(pending "$wt" "$list")
    [ ${#todo[@]} -eq 0 ] && { echo "w$n done $(date)"; return 0; }
    if [ ${#todo[@]} -eq "$last" ]; then tries=$((tries+1)); else tries=0; fi
    last=${#todo[@]}
    [ $tries -ge 3 ] && { echo "w$n STUCK with ${#todo[@]} left $(date)"; printf '%s\n' "${todo[@]}" > "$LOG/w$n-left.txt"; return 2; }
    local off=$(( (tries * CHUNK) % ${#todo[@]} ))
    local chunk; chunk=$(printf '%s\n' "${todo[@]:$off:$CHUNK}" | paste -sd,)
    echo "w$n chunk (${#todo[@]} left): $chunk"
    run_sync "$wt" "$chunk" "$LOG/w$n.log"; rc=$?
    [ $rc -eq 3 ] && { echo "w$n engine-down $(date), sleeping 20 min"; tries=0; sleep 1200; }
  done
}

for n in $(seq 1 "$N"); do worker "$n" > "$LOG/worker$n.out" 2>&1 & sleep 20; done
wait
echo "all workers finished $(date)"
for n in $(seq 1 "$N"); do tail -1 "$LOG/worker$n.out"; done
