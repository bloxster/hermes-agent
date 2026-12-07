# Post-window brand & protected-term gates (mandatory)

Run these IMMEDIATELY after each window/batch completes, before reporting success — not only before opening the PR. Deferring them let 9 head-initial brand violations («Zcash Обновления сети») ship two batches deep in a locale regeneration.

Note on invocation: `check-protected-terms.mjs` accepts a trailing locale argument AFTER `--base upstream/main` in suite runs, but the SAFEST contract to remember: gate suites run `node scripts/check-protected-terms.mjs ru --base upstream/main`; bare runs (no `--base`) fail the whole tree. `check-brand-drift.mjs` and `check-brand-spelling.mjs` accept a locale argument too.

Also keep the strategy-repo mirror (`zechub/hermes-skill/` in `~/zcashinside-strategy`) in sync after every skill edit: a `Skill sync <date>` commit mirroring the skill directory, pushed to origin. A stale mirror makes GitHub-hosted guidance lag the local fixes.

## The three checks

From the PR-branch worktree root, right after the sync commit:

```bash
node scripts/check-brand-drift.mjs                                  # whole corpus
node scripts/check-protected-terms.mjs <loc>                        # per locale
node scripts/check-brand-spelling.mjs <loc> --base upstream/main    # casing
```

- `check-brand-drift` is evidence-based (brand-shaped token present in English, absent from the translation); CI does NOT run it on translation-only PRs, so the local run is the only one that sees drift before merge.
- `check-protected-terms` exits nonzero over the WHOLE tree when run bare. ALWAYS run it with `--base upstream/main` in gate suites: bare runs fail on hundreds of pre-existing misses in untouched locales and hide the signal. Under `--base` it passes when no NEW misses are introduced by the change, listing pre-existing ones as a non-fatal notice (and separately flags misses on pages the change edits as "cheap to fix while you are in there"). Compare its findings against the batch's page list: findings on regenerated pages are ours and must be triaged; findings on untouched pages are pre-existing noise (raise upstream, don't block). Watch parsing when scripting around it: the "introduced by this change" count comes from the `--base` diff, and the cheap-fix list names pages the change edits — fix those (transliteration → Latin form is the universal cheap fix) before trusting the pass.
- Over-broad entries in `preserveVerbatim` poison OTHER locales' gates: a generic label or a page title added as a "brand" makes every locale's phrase entry for it fail glossary rule 6 ("a name is protected, not glossed") and manufactures protected-term misses corpus-wide. Before adding a candidate, check it is a real brand (vendor-verified spelling), not a descriptor like a forum name or a linked page title.

## Triage rule (ru example)

Legitimate Russian practice, NOT damage:
- Person/scholar-name transliteration: Педерсен, Шамир, Миллер, Тарун, Сноуден. Legitimate as PRE-EXISTING practice, but scope decides: on a page the current batch regenerated, the same rendering counts as "introduced by this change" and fails the gate. For scholarly names on regenerated pages, switch to the Latin form («хешей Pedersen», «коммитмент Pedersen» — correct technical Russian, matches IT-locale practice) instead of hand-arguing the triage. To clear a gate cleanly, prefer switching regenerated pages to the Latin form («хеш-функция Pedersen», «коммитмент Pedersen» — correct technical Russian) over hand-arguing the triage; matches IT-locale practice.
- Standard Russian crypto terms: дерево Меркла (Merkle tree).
- Place names containing the token: Сан-Антонио-де-лос-Альтос.
- Generic descriptor translated with brand+URL intact: «Форум сообщества Zcash» (forum.zcashcommunity.com link preserved), «Spotify для подкастера», «Документация DNS link» (dnslink.io link preserved). Verify the URL survived before accepting.

Real damage:
- Head-initial «Brand Noun» patterns: «Zcash Обновления сети» → must be «Обновления сети Zcash» (matches reviewed menu-titles).
- Brand translated away entirely (the drift detector's whole purpose — how LetsExchange, Maya Protocol, Near Intents, Trezor were lost in other locales).
- Brand casing changed vs `preserveVerbatim` (detector matches case-insensitively; the canonical spelling in the list wins).

Fix damage in the page files AND the matching `translation/menu-titles/<loc>.json` key when one exists, then re-run all three gates until clean.

## After the gates: manifest provenance for hand fixes

Hand fixes made OUTSIDE the sync runner (sed passes, brand-pattern repairs) leave the manifest stale in two ways that `check-invariants.mjs --base upstream/main` catches:

- `translation changed but manifest provenance did not` — append the pass tag to that entry's `tool` field in `translation/sync-state.json` (e.g. `+brandfix`), never flip `edited:true`.
- `translated file has no manifest entry` — when a regeneration emptied a locale's sync-state block but the runner only recreated entries for pages it actually retranslated, pages left with their old translation lose their records. Restore them from the pre-regeneration commit (`git show <pre-regen-sha>:translation/sync-state.json`) rather than inventing entries.

Then commit and re-run invariants until green.

## Full-suite order
Run the complete gate suite with `bash <skill>/scripts/window-checks.sh` from the worktree root (one line `<exit> <check>` per check). Known suite quirks: the `terms-file` check needs `node scripts/check-terms-file.mjs --fix` (run it without `--fix` afterwards to confirm); `image alt-text` warnings on pages with intentionally empty alt text are advisory.
