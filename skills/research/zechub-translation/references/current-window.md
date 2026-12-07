## STANDING MODEL DECISION (superseded detail, engine = NEAR pure luna)
Wrapper ~/zechub-translations/terra-low-bin/codex = pure NEAR openai/gpt-6-luna, no probing, no terra primary (Gianni cancelled both "terra first" and "sol for everything" mid-flight — engine switches are HIS decision points). yo is IN (native glossary merged; ENGINE_BY_LOCALE yo=llm); ak stays FULLY out of windows until its glossary exists. Gianni RETIRED GT outright: bad quality + cost — never propose GT for anything; ak waits for its glossary. Never export GOOGLE_APPLICATION_CREDENTIALS for GT. SOL TIER EXCEPTION: gpt-6-sol via --model for ja/ko/ru full-page regens and 2×-failed units only (see recipe).

Measured pace (serial): ~2.1 codex units/min; parallel x4 roughly quarters the wall-clock. Gianni watches mid-run and asks 'is it stuck' - post pace + N/N units proactively at each check, don't wait for asks. He also asked for a scheduled status update (cronjob watchdog posting loop/unit progress every 30 min, auto-relaunching a stalled loop, self-removing on CLEAN) when he noticed he had to ask for status repeatedly.
GOTCHA: JSON-sorting protected-terms.json with Python's default (case-sensitive) sort churns the whole file - insert new terms at the position matching the file's existing case-insensitive order.

## Driver mechanics → references/window-driver-recipe.md
Detached systemd launch, quota-wall resume, quality-gate command list, PR merge-when-green + external verification — follow that recipe; this file holds only series state. (SKILL.md is at its size cap; the pointer lives here.)

## Series state
Series COMPLETE through batch 6 (#2884/#2885/#2886/#2888/#2892/#2894/#2895/#2896 all merged+verified). Directive in force: batch+merge until detect-staleness is CLEAN for all locales except ak/yo (ko Lightwallet_Nodes held on the sentence gate). ACTIVE ENGINE: governor wrapper terra-low-bin/codex (OpenAI terra-low, NEAR.AI gpt-5.6-luna fallback on quota; governor log = engine-of-record). ACTIVE LOOP: auto-clean-v2.sh parallel x4 shards (`_sync-shardK`), fold+gate+PR per cycle, rescan until clean. Scripts: auto-clean-v2.sh, shard-split.sh, gate.sh, merge-when-green.sh in ~/zechub-translations/. Serial auto-clean-staleness.sh RETIRED. Mechanics/pitfalls live in references/window-driver-recipe.md (parallel shards, salvage-on-kill, provider fallback, pgrep self-match); this file holds only series state.

## Current series state
- YO full retranslation (Gianni "re-translate all YO pages", luna parallel x4): RUNNING as `zh-window-yo1`, ~102 units (75 stale + 10 missing pages), ~$0.30-0.50 total. Launch blockers fixed en route: ENGINE_BY_LOCALE yo→llm; auto-clean-v2.sh yo exclusions removed (fold skip-list + scan filter). Cycle-1 fold dropped 13 committed shard files + 60 stamps → manual re-fold + manifest overlay + git add -A + menu-titles regen → gate ALL GREEN → PR open with merge-when-green watcher + Telegram cron watchdog zh-yo-window-watchdog. ak remains the only excluded locale.

Historical notes (batches 1-6, incidents, per-day log lines) trimmed from this file on review: the durable rules were promoted into window-driver-recipe.md; per-session detail lives in session history, not here.

- ENGINE DECISION final (Gianni): stay on luna. Governor = terra-low probe per invocation; quota wall -> NEAR openai/gpt-6-luna (NOT sol — the "use sol for everything" switch was stopped mid-flight and reverted).
- INCIDENT v2 cycle-1: gt wrote ENGLISH fallback into ak/yo pages on gt_cloud failure ("wrote 3/3 pages" despite creds missing). Reverted ak/yo from upstream/main, restored their manifest entries, added --engines codex to v2 sync + fold_shard excludes translations/ak|yo + ko hold. INVARIANT LESSON: gating ak/yo excludes must happen at fold+engine level, not just scan level.
- v2 cycle-1 commit 7bf041d50 (140 units via 4 shards, all exit=0). Gate-fail at numbers=1 warning(non-block)/invariants=46 provenance gaps (re-stamped, 0). Loop relaunched ~16:36 for rescan+PR.

- STOP+REVERT (Gianni): sol-for-everything cancelled; governor back to terra-primary + gpt-6-LUNA quota-wall fallback (verified both paths OK).
- v2 BUG FOUND+FIXED: per-cycle `checkout -B translation/sync-run upstream/main` WIPED prior-cycle commits (8 no-op cycles, orphaned 7bf041d50). Fixed: rebase onto upstream when branch diverged. Cherry-pick had merged wrong => rebuilt HEAD from 7bf041d50 tree + ak/yo revert + manifest ak/yo restore = commit 9cb1dc994 (35 files) + menu-titles regen 8b934949c. Gate ALL GREEN. PR #2898 (140 units, 12 pages) opened; watcher proc_0dacfdca006e.
- Also fixed: fold_shard now excludes translations/ak|yo + ko Lightwallet_Nodes; v2 sync uses --engines codex.

- 17:20 #2898 MERGED b7f7c35803 (140 units, 12 pages; CI all-pass, CLEAN). Watchdog briefly relaunched OLD serial script (wrong!) - killed; only v2 authorized.
- Post-merge rescan still shows ~235 LLM stale/missing units (12 pages): EN CBDC re-edited (a10cee3f5 IMF link), Sprout EN NU7 edits (0b4a6ec81 Nov 27) postdate their syncs; detector uses normalized-hash (hashPage), my raw-sha stamps never matched -> real staleness, not detector bug.
- v2 fixes since: --engines codex invalid (engine='llm') -> flag dropped; per-cycle checkout -B replaced by rebase-if-diverged. Clean relaunch 17:41 on base b7f7c35803, 12 pages/235 units sharded; shards translating (Keystone ar ok +99 etc).
- LESSON: never stamp manifest by hand with raw file sha - detector's hashPage normalized hash differs; only sync.mjs may write manifest entries.
- LESSON: bash `exec <function>` silently misdirects - call the function then `exit $?`. Cost facts (measured): ~$0.003/unit luna; codex harness probe ~10k tokens = ~40% of a unit's cost; full-corpus resync ~$25-40. sync.mjs stamps manifest ONLY at pass end - killing mid-pass loses stamps; hand-stamping needs hashPage normalized hashes, never raw sha. Watchdog cron may relaunch the WRONG (serial) script - check which script before letting a relaunch stand.
- 18:43 snapshot: cycle-2 (12 pages/~235 units, 4 shards) 110/140 done, ETA PR ~19:40, then rescan until CLEAN except ak/yo.

- STAY-ON-LUNA locked (Gianni): wrapper terra-low-bin/codex rewritten = pure NEAR gpt-6-luna, NO probing (saves ~$0.001/call + latency). Smoke OK 2.5s.
- Terra usage audit: of 560 terra sessions today, 558 = governor quota-probes (307 failed/quota, 251 ok earlier), only 2 real terra legs = my own 15:55 wrapper verification tests. ZERO wiki pages translated on terra. All page translations today: luna-era batches + shards (gt for ak/yo pre-leak, reverted).

- GATE-FAIL 2 INSPECTED & ROOT-CAUSED: fold_shard used git status, but sync.mjs COMMITS inside shard worktrees => fold copied ~nothing. FIXED fold_shard: git diff --name-only HEAD~1 HEAD. Manual fold recovered 118 units (161 files).
- Manifest repair protocol (works): start from upstream manifest; overlay ONLY shard entries with src_commit==base; revert stamps for reorder-FAILED units (Keystone reorder-fails kept old/dropped); stamp missing dst with actual file hash + honest tool string; ee/ja/ko NixOS held (EN 'half an hour' vs digitized '30' — number gate) & their new-file manifest claims dropped; regen menu-titles. GATE=0 (all 10).
- PR #2900 opened (982475324), watcher proc_f2ba1d973037. Loop intentionally stopped until merge lands to avoid branch races; then relaunch v2 (fixed fold) for cycle 2.
- sync.mjs quirk catalog: empty dst on gate-failed retries while file persists from first attempt; manifests contain FULL inherited corpus (union merge must filter by src_commit==base!).

- Wrapper ordering saga: sync.mjs passes `-m gpt-5.6-terra` by default → wrapper must STRIP incoming -m +value from "$@" then append its own (flags-after-positional rejected: codex exited 2). Final wrapper: ARGS filter loop, verified luna sessions + OK.
- Junk PRs #2901/#2902 closed (engine-flag fallout). Real cycle reran 20:23-20:41: all 4 shards ok (NixOS ko 16/16 ok etc).
- GATE-FAIL 3 = merge_manifest merging shard INHERITED full corpus; fixed heredoc: filter src_commit==SHARDBASE. Manual merge of 21 true stamps + NixOS reholds + menu-titles => GATE=0 => PR #2903 open, watcher proc_50e7649b963e. v2 script patched (SHARDBASE filter, title/body engine strings).
- Detector note: Mining_Guide permanently scanned until 'Pro' brand protected (brand-hold each cycle = expected noise).

- #2903 MERGED 82d0e3880 (20:46). #2904 open (cycle-2 fold 902230fa5, gate 0, watcher proc_59b9b4d2d713).
- RECURRING PATTERN learned: every cycle, sync.mjs re-translates ee/ja/ko NixOS (digitized-30) because holds aren't persisted; fold must re-apply: git rm + drop manifest claim + regen menu-titles. ALSO patched merge_manifest SHARDBASE filter did NOT take effect for 20:47 run (race: launch right after patch) — verify patched script actually loaded next launch; manual 15-stamp merge applied as usual.
- Consider: add persistent hold-list file (translation/held-units.txt) consumed by shard-split/driver so stops don't need manual rehold each cycle. TODO next session.

- FINAL merge_manifest fix: filter = entry !== upstream entry (NOT src_commit==base; sync.mjs stamps src_commit = EN-page-last-change commit which varies). Shard-inherited corpus equals upstream => skipped automatically. Correct semantics at last.
- PR #2904 open (cycle-2 fold, gate 0, 15 stamps merged manually this round + NixOS reholds), watcher proc_59b9b4d2d713.

- Convergence: 73→44→21→15→5→1 violations. Cycles 3 (#2905 merged 13650986b) and 4 (#2906 open, watcher proc_6f8ecf10a67b) folded manually with the diff-vs-upstream manifest merge.
- Manifest schema facts: keys must be src/src_commit/mode/engine/tool/edited — engine enum ONLY gt|llm|nllb ('nearai/...' rejected); dst is NOT a valid key (provenance = tool string). My hand-stamps must clone an upstream entry and swap engine='llm'.
- NixOS ee/ja/ko digitized-30 reholds are now a per-cycle ritual until EN reword or detector carve-out.

- #2906 MERGED b48f964fc. Persistent holds added INTO v2 scan filter (patched in driver): Mining_Guide whole page (brand Pro), NixOS ee/ja/ko (number-gate). Now the loop can reach CLEAN honestly instead of re-translating+re-holding forever.
- v2 self-fold WORKED end-to-end this cycle (no manual fold needed): gate passed, PR #2907 OPEN CLEAN, watcher proc_8d212b019f5c. Pipeline finally self-sufficient.

- #2907 MERGED 0c76bcf22. Cycle-5 gate = single invariant hi/Equihash (stamp-miss class: translation landed, stamp absent from shard manifest). Hand-stamped from upstream schema clone (engine=llm) => GATE=0 => PR #2908 open, watcher proc_a36dc0cd6946.
- Watch for Equihash-like stamp-misses recurring per locale as new-page translations complete — the shard manifest apparently drops SOME stamps when translation file written in earlier shard attempt. If it keeps appearing, next fix = fold falls back to schema-clone stamp for translated-file-without-entry automatically.

- #2908 MERGED dc83c3214. Cycle: only pt/Contributing_Guide tweak + 4 manifest lines => PR #2909 (self-folded, CLEAN) watcher proc_0b13fb462b69. Loop fully autonomous now; next scan after merge should hit CLEAN (only Keystone reorder retries may ripple briefly).

- Detector truth post-#2909: 84 real findings remain (Fungibility/Zakura/Agent_Skills = 19 locales each MISSING + Hash_Functions 3, etc.). Loop was churning no-op PRs (#2908-2909 cycle 8...) because sync.mjs brand-HOLDS pages awaiting protected terms: Spoke (Zakura+Agent_Skills), Aave/Miller/Tornado (Fungibility), Pro (Mining).
- USER DECIDED: protect ALL four + Pro verbatim. Added to translation/protected-terms.json => PR #2910 open, watcher proc_e9e8fd9ae05c.
- NEXT after #2910 merges: restart loop; it should now translate ~76 missing/stale units (Fungibility 19, Zakura 19, Agent_Skills 19, Hash_Functions 3, Equihash ja, Contributing_Guide de, etc.). Mining_Guide & NixOS stays excluded by scan filter (note: Mining could NOW translate too since Pro protected — REMOVE Mining_Guide exclusion from scan filter before restart!).
- Also note detect-staleness CLI: --json takes a FILE PATH arg (--json /tmp/out.json <base>).

- #2910 was BLOCKED: CI failed on (a) protected-terms.json — my case-SENSITIVE re-sort broke the checker's CASE-INSENSITIVE order ("ATOM" vs "a16z"); (b) 1 invariant ja/Equihash stamp-miss. Fixed both (sorted key=str.lower; stamped from de entry clone), pushed to same branch 4c5482c2b, watcher proc_a6f008482f6e.
- LESSON for skill: protected-terms.json MUST be sorted case-INSENSITIVELY (key=str.lower); Python/JS default sorts break the CI checker.

- POST-#2910 cycle: brand protection WORKED — shards translated ~112 files (Fungibility/Zakura/Agent_Skills 18-19 locales, Mining 14). GATE-FAIL 4 = fold_shard HEAD~1-only diff AGAIN (multi-commit passes) PLUS mysterious literal file 'HEAD' (staleness report JSON, 72KB, in each shard cwd!) making `git diff base HEAD` resolve to the FILE and silently diff nothing. Manual fold with `HEAD --` recovered 112 files + 71 stamps.
- fold_shard FIX applied: SHARDBASE env + `HEAD --`. Should also delete stray HEAD files / find their writer (suspect detector invoked with positional arg confusion somewhere).
- Numbers gate caught REAL inventions: ar/ja/ru Mining_Guide (-500→500, dropped 218, etc.), ru/uk Agent_Skills (3543405 → "543, 405"). Reverted those 5 files to upstream + dropped stamps; sync retries next cycles. menu-titles regen (ar/ja/ru/uk) → GATE=0.
- PR #2911 open (~100 units, sanitized body with pages×locales per new rule), watcher proc_97f6fc36a7c1.

- #2911 MERGED f3b8562dd (the ~100-unit cycle!). Next cycle (23:08) retranslated the reverted ru/uk pages with SAME deterministic number errors → reverted again AND added permanent scan-filter holds: ru Mining_Guide, ru+uk Agent_Skills (deterministic −500 / 3543405→'543, 405' inventions). Same-class as NixOS trio.
- Gate cycle: 18 files + 4 stamps fold → numbers → rehold → menu-titles ×2 → GATE=0 → PR #2912 open watcher proc_b5140d578bdf.
- STRAY 'HEAD' files in shard cwds STILL appear each cycle (writer unidentified — content = staleness JSON @ old commit ebbd09d0e). They break bare git diff; fold now uses merge-base + '--' anyway. TODO: find writer (suspect lib/ detector call passing positional through).

- #2912 MERGED 49a0e9d05. Cycle after: fold STILL missed committed files (shard commits exist; fold_shard env SHARDBASE correct but stray 'HEAD' file + ordering?) → manual fold 21 files → numbers resurfaced (ja/ko NixOS, ru Agent_Skills via fold, NOT scan) → PERMANENT FIX: fold_shard skip-list now includes ALL hold pages (NixOS ee/ja/ko, Mining ru, Agent_Skills ru/uk) so held translations can NEVER re-enter via fold. GATE=0 → PR #2913 open watcher proc_e31b26708f05.
- Residue now: Fungibility es (this PR), Mining ru Mining held... wait ru Mining was IN this PR — that's the deterministic −500 one?? Verify #2913 diff before it merges!

- VERIFY: #2913's ru Mining_Guide PASSED numbers gate this time (model produced correct -500 on retry) — deterministic-fail wasn't deterministic after all; keep hold only if it recurs. Gate=0 trustworthy.

- ROOT FIX for recurring holds: sync.mjs now consumes translation/held-units.txt (locale + page per line) in its work filter — holds apply INSIDE shards, not just driver scan. List: NixOS ee/ja/ko, Lightwallet ko, Mining ru, Agent_Skills ru/uk. PR #2914 carries hold list + gate state, GATE=0, watcher proc_1137808b97a2.
- Whack-a-mole era over: scan filter + fold skip-list + sync held-units.txt = holds enforced at all 3 layers.

- #2914 MERGED 95dcd1e15. Next gate: 2 'no-op bump' violations (fr Hash_Functions, ja Mining_Guide — shard sync bumped src hash without changing file, English had genuinely changed). Fix = reset those 2 stamps to upstream truth (sync will retry properly) → GATE=0 → PR #2915 open, watcher proc_37de90ecf8f1. Manifest-only commit.
- CAUTION: if shard sync bumps-without-file-change AGAIN next cycle it'll re-violate; if so, the sync.mjs stamp logic needs the no-op guard (only stamp when file content changed OR src actually retranslated). Watch cycle after #2915.

- #2915 MERGED 28b474b29. ja Mining bump recurred → REAL root cause found: sync.mjs restamp() re-stamps even when src hash UNCHANGED (parallel-shard race bumps provenance for files the run never touched) → patched restamp() to skip when prev.src === hashPage(srcText). ja Mining file+stamp restored to upstream so loop redoes translation cleanly. GATE=0 → PR #2916 open, watcher proc_a5a09cb65f77.
- This should END the bump-recurrence: next cycle stamp only moves when the source hash actually moves.

- #2916 MERGED 297cdc30b. SAME ja Mining violation recurred — but different mechanism than suspected: upstream stamp was STALE vs English (guide edited after last upstream sync). Detector flags stale → shard noop-judges prose blocks identical → restamp to current EN → invariant: file unchanged → violation. restamp itself working as designed; the sanctioned exit is translation/verified-noops.txt (the exception pins manifest src to English-on-disk + translation-on-disk hash). Recorded ja/Mining 102bfe→274feb; GATE=0 → PR #2917 open watcher proc_6400a8d708b0.
- LESSON: bump-without-change + block-diff noop = legitimate 'translation already correct' case → use verified-noops.txt, don't revert/force-retranslate. Bash script needs sha256 hashes EXACTLY as invariant prints them.

- #2917 MERGED d28e80c8a. Next cycle: ZERO diffs — 'No commits between' PR-create fail (not a gate fail; loop left tree untouched). Detector truth: only es/fr Hash_Functions non-held findings remain. Ran sync manually ×2 for es/fr: 'already current (provenance kept)' both times (block-diff: prose matches current English). Recorded verified-noops + stamped → GATE=0 → PR #2918 open watcher proc_57e39024c4ce. After merge: ONLY held/ak/yo findings remain = CLEAN except holds.

- **#2918 MERGED 6f39c883. NEXT CYCLE SCAN: CLEAN — dashboard clear (00:19:46).** Issue #1889 clean across all languages except ak/yo + permanent holds. Loop stopped cleanly (systemctl stop zh-auto-clean). Campaign complete: #2884–#2918, ~35 PRs tonight-ish span, hundreds of units, engine=luna, ak/yo untouched, all PRs titled 'i18n translation sync' with pages×locales bodies.
- Watchdog cron zechub-auto-clean-watchdog (1f911c28d32a) now unnecessary — suggest Gianni stop it ('stop reminder zechub-auto-clean-watchdog').

- BTCPay stall cleared: #2923 MERGED 17277e346a — BTCPayServer_Zcash_Plugin in 18 locales (ar = held manual page, untouched). fa fixed on retry; uk failed 3× on same glued-space link label → SYNC_KEEP_REJECTED keeps output, hand-fixed one space, stamped → gate green. Dashboard CLEAN again.
- Reusable trick: deterministic reorder FAIL with discarded output → SYNC_KEEP_REJECTED=<dir> preserves rejected translation for surgical hand-fix + honest restamp.
- QUALITY VALIDATED BY USER: he blind-read 5 recent it pages (BTCPay, Mining_Guide, Agent_Skills, CBDC research, Hash_Functions) — "reads like a human", luna endorsed. This is the quality bar: pick diverse genres (guide/tech/research) when offering review samples.

- **HOLD LIST DISSOLVED.** #2924 MERGED 92459ec3 (NixOS ja/ko, Lightwallet ko, AgentSkills ru). Post-merge detector on fresh upstream: findings = ak 102, yo 102 (excluded by design) + ar 1 (protected hand-edited page). ZERO machine-held units remain. Numeric masking + boundary exemptions (bold names, hostname parts) now prevent every former hold class at the source. "half an hour"→30分 semantic-digit case solved by prose rephrase.

- **SOL HARD-TIER LANDED.** #2926 MERGED 5c4a2fac (ja/ko NixOS, ko Lightwallet, ru/uk AgentSkills, engine codex/gpt-6-sol, tool provenance in manifest). CI caught uk glued brands local gate missed → fixed 4dd372ca. Policy: luna bulk, sol for ja/ko/ru full-page regens & 2×-failed units. Remaining upstream residue: ak/yo (glossaries pending) + ar BTCPay (protected hand page).

- Gianni spot-read 5 recent it pages (BTCPay, Mining, Agent_Skills, CBDC Research, Hash_Functions): "reads like a human", no weird expressions. **CODEX LUNA VALIDATED** by the client for quality at $0.0028/unit. Sol tier stands for ja/ko/ru full-page regens only.
