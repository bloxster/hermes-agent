# Moving a GT locale to the LLM engine

## Completed migrations
- sw (Swahili): 2026-10-31 (Codex regen, native A/B LLM 9/10)
- ee (Ewe): 2026-11-07 (Codex regen, 232 pages, fast-path — metrics decisive)
- es (Spanish): 2026-11-09 (Codex regen, 232 pages; was already LLM but regenerated with glossary)
- zh (Chinese): 2026-11-09 (Codex regen, 232 pages; was already LLM but regenerated with glossary)
- ig (Igbo): 2026-11-09 (Codex regen, 232 pages; GT→LLM engine switch + glossary PR #2641)

## Remaining GT locales
- yo (Yoruba): MIGRATION COMPLETE. Glossary + menus imported and merged (yo.json 62 terms + 164 phrases, reviewer @Hardaeborla); `ENGINE_BY_LOCALE` yo → "llm" done; driver exclusions (scan filter + fold skip-list) opened for yo; LLM retranslation window launched. Note: Gianni explicitly ordered the engine switch together with the regeneration, skipping the 10-page trial and blind A/B of the standard Order below — a merged, natively reviewed glossary plus his direct go counts, for him, as the trial substitute on locales he has already seen quality samples of.
- ak (Akan): no reviewer assigned, review kits exist; NOTE render-prompt.test.mjs now uses ak as the "locale without a glossary" fixture — swapping it breaks if ak's glossary imports first.

## Potential new locale
- ha (Hausa): review kits created (glossary-review-ha.md, menus-review-ha.md in PR #2648), reviewer candidate Mahmud (@mamudiins, Katsina Nigeria, active Zcash/Nym contributor), bounty to be posted on bounties.zechub.wiki. Issue #2624 commented directing him to apply.

## Order
1. Reviewed glossary imported (review-kit.mjs import). 2. 10-page Codex vs GT trial, then a blind A/B for the native reviewer (draft PR in test-fixtures, private key in review-kits-private). 3. Optional internal blind benchmark: 5 other pages, Codex + Fable as judges (X/Y random, decode with a key) plus automatic metrics (glossary hits, links, code blocks, leftover English). 4. Gianni's OK. 5. ENGINE_BY_LOCALE in zcashinside-strategy `zechub/tooling/sync/sync.mjs` -> "llm"; also fix locale counts in run-sync-ci.sh, sync/README.md, engines/llm-diff.mjs line 1 (Codex review flags them). 6. Full regeneration.

## Engine-switch launch checklist (what the Order doesn't spell out)
Editing ENGINE_BY_LOCALE alone is not enough — a locale switched to llm still plans ZERO work until every exclusion layer is opened, and each one fails silently:
1. **Driver exclusion lists**: auto-clean-v2.sh mentions excluded locales in THREE places — the header comment, the fold_shard `case` skip-list, and the scan-filter JS (`if (f.locale==="ak"||f.locale==="yo") continue;`). Patch all of them, then `bash -n` the driver before launching.
2. **Scoped dry-run probe before any detached launch**: `node sync.mjs --worktree <wt> --engines llm --locales <loc> --pages <one-page> --dry-run`. The `--engines` filter runs AFTER ENGINE_BY_LOCALE resolution, so a locale still on `gt` is silently dropped from the plan and `--pages` then aborts the whole run (exit 2, "no pending work"); the dry run surfaces this in seconds instead of burning a window.
3. **systemd unit reuse**: `systemd-run` refuses a unit name still loaded from a previous run ("already loaded or has a fragment file") even after a clean exit — `systemctl --user stop <unit>; systemctl --user reset-failed <unit>` immediately before EVERY relaunch.
4. **Uncommitted runner change**: the ENGINE_BY_LOCALE edit lives in the private runner repo; it takes effect on local runs immediately, but Codex+Fable review and push to the runner repo's main are still owed, or CI and local routing diverge.
5. **Patch runner maps beyond sync.mjs per locale-batch-rollout.md**: gapfill_lms.py, dict_translate.py and the translate_page.sh script check also carry per-locale engine maps.

## Full regeneration of one locale
- Worktree from upstream/main; commit glossary/style changes first; then a TMP commit deleting `translations/<loc>/site/<curated pages>` and their sync-state entries (keep JSON format: indent 2 + trailing newline).
- `node sync.mjs --worktree <wt> --engines llm --locales <loc> --include-missing --no-brand-hold --model gpt-5.6-terra --report-json ...` (background via `systemd-run --user --unit=<name>`). Without --no-brand-hold ~half the pages are held.
- Pace: high-resource ~60s/page, low-resource (ig, ee) ~75-80s/page.
- Failed pages are not written; rerun them with `--pages` after the run.
- **sync-state isolation:** sync.mjs scans ALL locales when computing the plan, writing stale counts for every locale into sync-state.json even when `--locales <loc>` limits which pages it translates. When building a PR for a single-locale regen, start from upstream/main's sync-state.json and replace ONLY the target locale's section: `up_state['<loc>'] = cur_state['<loc>']`. Otherwise the PR carries hundreds of unrelated diff lines for other locales.
- **hashPage needs nvm node (v22):** the ESM import `import {hashPage} from './translation/lib/normalize-hash.mjs'` fails silently with system node (v18). Always use `/home/bloxster/.nvm/versions/node/v22.19.0/bin/node` when computing hashes in Python subprocess calls.
- **verified-noops.txt cross-contamination:** when checking out sync-state.json from a work HEAD that ran across multiple locales, verified-noops.txt may carry entries from other locales' work. Always start from upstream/main's verified-noops.txt and only remove entries for the target locale.

## Style-rule pitfalls (writing_rules in <loc>.json)
- "Translate link text" + "English in brackets at first use" => `[x [en]](` malformed links (7 of 9 sw failures). Rule must say: never put the English bracket inside link text.
- English-kept term starting a sentence in lowercase ("Hapana. commitment") trips the full-stop gate.
- Occasional `label-leading-space` slip in bold link labels; usually passes on rerun.
- Editing <loc>.json in the worktree mid-run is picked up by later pages (prompt rendered per page).

## Results to cite
sw: native A/B LLM 9/10; internal benchmark LLM 94-98 vs GT 45 (of 100); glossary terms 89% vs 62%.

After the regeneration Gianni wants the zcashinside-strategy zechub/ docs updated (mt-engine-benchmark, google-cloud-translation, locale-work-status, how-the-translation-robot-works, weekly-sync-runbook); notes in $TMPDIR/sw/strategy-update-todo.md.
