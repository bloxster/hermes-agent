# ZecHub status snapshot (as of 2026-10-07 EOD, imported 2026-10-08; yo update 2026-12-06)

VOLATILE. Re-check `project_zechub_resume_20261002.md` in nanoclaw memory and live GitHub before acting.

**2026-12-06:** yo native review complete — #2968 MERGED (yo.json 62 terms + 164 phrases, @Hardaeborla), wiki dictionary PR zechub-wiki#1357 open/green, kit PRs #2769/#2820/#2835 closed as superseded. yo page regen to LLM engine is the next step (locale-engine-switch.md).

- Stale = 61 page/locale pairs, plus 1 missing (hi `Research/FROST_and_Viewing_Keys_Zcash_Dash_Interop.md`, skipped by the failure ledger; it needs `--retry-failed` or a hand translation).
- Merged recently: #2333, #2337 (window PRs). zcashinside-strategy PR #13 (sentence-boundary gate `lib/sentence-boundary.mjs`).
- Open, ours: **#2339** (yo Zakura fix, CI green, unmerged; decide merge). **#2305** (i18n decision record; self-merge mark 10-15 or 10-11, Discord comment first, only on Gianni's request). **#2236** (wallets audit; maintainers merge, bounty; don't nag) + wiki **#895**.
- Blockers: **#2291** (skazistp-cpu, 362 files, image self-host; blocks NU5+NU6_2 x18 and DEX x17; depends on zechub-wiki#955, still OPEN). **#2292** (Contributing_Guide newsletter links; blocks Contributing_Guide x18). No comments yet; the next step is to offer first-note drafts (rebase + confirm translation edits are link-only).
- Issue #2309 (Gianni's proposal): reply posted 10-05. benjoshyo-create may take the terms-file check (point 3); CONTRIBUTING (point 6) waits. Work is voluntary under grant A-00173, no bounty. Tell Gianni if they proceed.
- TODO list from 10-07:
  1. offer #2291/#2292 note drafts
  2. decide on #2339
  3. ask whether the ak/ee hold still applies
  4. #2305 merge check around 10-15
  5. unfixed: ig Turkey row "toro toro", `'s` leftovers in sw/yo/ig, ak/ee " ." heading glitch; 13 locales never meaning-reviewed
- Sentence-boundary gate does NOT catch: ee stray words, ak link-label "na…" tails, meaning drift.
- Unreviewed translation-relevant PRs: #2298/#2299/#2301, #2327/#2328 (skazistp-cpu), #2329 (regenerates TRANSLATION_STATUS.md).
