# Arabic content adoption repair — COMPLETED

Arabic marked completed; bounty PAID, explicitly confirmed by Gianni. Payment is user-reported, not independently checked on the bounty platform. Website follow-ups #1232/#1233 are also merged. No remaining Arabic review/import/adoption-bounty action.

## Procedure lessons
- Commit adjudicated occurrence-level repairs before diff-aware sync. Preserve source hashes until actual English sync completes; give Arabic handfixes distinct provenance and keep `edited:false`.
- Recheck every original confirmed occurrence after a full-page fallback. For small English deltas, retain repaired unchanged blocks and transplant only real model-produced changed-block text. Inspect new additions separately: a normal runner pass can still translate crypto `notes` as ordinary written notes.
- Check the actual old translated file before inserting source-added paragraphs: it may already contain newer placeholder links despite a stale recorded hash. Replace placeholders, not duplicate links/list/table rows; reconcile moved numbers with English.
- Add an approved exact product name to canonically sorted `preserveVerbatim`, verify actual English source usage, canonical glossary validation and real protected-term gates, then retry without broad brand-hold bypass. An overlapping existing shorter name does not necessarily protect the full product phrase.
- `check-passthrough.mjs` requires `--files` despite its usage header showing it optional. Build it from changed translation paths.
- Passing branch-scoped numbers does not imply whole-corpus cleanliness. Compare normalized base/final findings and report inherited debt separately.
- The normal sync runner switches to a generated sync branch when committing. Move the intended publication branch forward explicitly before pushing; verify remote head and exact PR file/body scope.

## Verified publication
- Content PR: https://github.com/ZecHub/zechub/pull/2803 — merged.
- Merge SHA: `2b823cd58fad80de63e283648c786afdea0fcadc`; tested/pushed head `99ba23ae23373918f912d3867c5eafa354b2110a`; base `3847aaba2a79818c84b70d21982961e6930cd964`.
- User explicitly authorized exact ZecBlock Private protection, publish/merge when green and Fable waiver. Normal push used; Brog Claude auth expired, Codex fallback passed. No upstream executable code change.
- Worktree `/home/bloxster/zechub-ar-repair`, branch `i18n/ar-adoption-repair-final-20261119`, clean and fast-forwarded to verified merge commit. Do not reset or touch original `~/zechub-wiki-ar/next.config.mjs`.
- Durable evidence/report: `~/zechub-translations/review-kits/ar-repair-20261119/REPORT.md`; exact PR readbacks, `scope-merged.json`, `final-verification.json`, `structure-publish.json`, `numbers-publish-comparison.json`, `gates-publish/`, `extra-publish/`, final PIR runner/output/retention scripts.
- All 76 confirmed findings / 34 pages addressed; 197 repaired occurrences verified after sync, zero old confirmed erroneous lines remain, eight first-use gloss occurrences retained. Final 39 Arabic pages / 42 files; other locales' manifest values and nested ordering unchanged.
- All eight pending sync pairs completed using approved `gpt-6-luna` low; final exact auth smoke OK. Exact product name protected; no brand bypass. PIR full fallback retained reviewed unchanged prose plus real generated additions, with approved English notes in new crypto prose.
- Merged-main normalized inventory 242/242 present, zero missing, zero stale. Seven GitHub checks all green. 17 local content command groups pass; tests 317/123/69, terms-file 41. Structure 39 pages zero flags, passthrough 37 existing pages no regressions, brand/image-alt advisory pass.
- Whole-corpus number sweep inherits debt: 1944→1913 findings, zero additions, Arabic 61→30. Changed-page number gate passes with two inherited mining notices. Actual protected-term gate passes with 389 inherited corpus violations, zero new. Not full native semantic review.
- Website dictionary/sidebar work belongs to a separate agent; do not rewrite its reference. No comment on closed reviewer PR2664, no bounty-payment claim.
