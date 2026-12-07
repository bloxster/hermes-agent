# Quick status checks (before the full routine check)

## Parallel shard windows (auto-clean loop, N≈4)

Split stale pages round-robin into N git worktrees (`git worktree add --detach _sync-shard<i> <base>`), run one sync.mjs per shard concurrently, fold into the main worktree, then ONE gate + ONE PR per cycle (parallel sync.mjs runs on one branch collide on the branch name).

- Fold by COMMITTED diff (`git diff --name-only <shard-base> HEAD`), never `git status --porcelain`: sync.mjs COMMITS its work inside the shard worktree, so a status-based fold sees clean trees and silently copies nothing — the gate then fails on missing files. Exclude hold-out locales (`translations/ak|yo`) and held pages in the fold copy loop too, not only in the page scan.
- Merge shard manifests by accepting only entries that DIFFER from upstream/main's entry for the same key. Never filter by `src_commit == run base`: sync.mjs stamps `src_commit` with the commit where the ENGLISH page last changed (varies per page), so a base-equality filter drops valid stamps. And never union-merge the whole shard file: each shard inherits the FULL corpus manifest at worktree creation, so an unfiltered union overwrites fresh upstream stamps with inherited stale ones.
- Never hand-write manifest stamps: the staleness detector compares a NORMALIZED page hash (`hashPage()` from `normalize-hash.mjs`), and a raw `sha256sum` of the file never matches it, so hand-restamped entries stay "stale" forever. Only sync.mjs (or a script calling its hash function) may write entries.
- Never `checkout -B translation/sync-run upstream/main` at the top of each loop cycle: it wipes the previous cycle's commit and the loop then burns no-op cycles. If `translation/sync-run` diverged from upstream, checkout it and rebase onto upstream instead.
- Wrapper model precedence: sync.mjs passes `-m <default>` to codex itself, so a wrapper that puts its own `-m <model>` BEFORE `"$@"` loses (the later flag wins) and one that appends it AFTER the args breaks codex arg parsing (flags after the positional). The wrapper must STRIP any incoming `-m <value>` pair from `"$@"`, then append its own `-m`/`-c` flags. Verify by reading the `"model":"…"` field of the newest session file, not by exit code alone.
- A failing engine can still WRITE pages: gt without credentials logs failures per segment yet exits 0 and writes English fallback text over existing translations ("wrote 3/3 pages"). Enforce hold-out locales at the ENGINE level (`--locales`; valid engines: llm, nllb, gt — `codex` is not an engine name) AND in the fold, then restore any leaked files AND their manifest entries from upstream/main before committing.
- Keep one open PR at a time: stop the loop while a fold-recovery PR is unmerged (branch-name races), and merge-when-green with an explicit head-SHA check so a watcher never merges a branch re-pushed under it.
- Persist deliberate holds (gate-failed units, number-gate pairs) in a hold-list file the driver applies each cycle: sync.mjs re-translates held pairs every run otherwise (gt/locale gates re-trip identically on retry), and re-holding by hand each cycle leaks them into a PR if forgotten.

## Start here: `scripts/zechub_status.py` (no runner; the fetches can take a few minutes)
Run this first, in a fresh session, in the foreground with a timeout of about 580 s. A timeout above the 600 s cap pushes it to the background and you then have to wait for the notification. Paste its output as the answer; open repos or files only for what it flags.
- `python3 ~/.hermes/skills/research/zechub-translation/scripts/zechub_status.py stale` covers "any stale page?":
  - stale/missing pairs per locale (GT locales tagged) and the affected pages, `!` = high severity;
  - the GT-only backlog, uncurated new English pages, and open PRs touching English pages (curated vs not curated).
- `... zechub_status.py glossary` covers "how far are glossaries and menus?":
  - per locale: glossary REVIEWED (version, terms, date, lead), not reviewed (starter file), or no glossary yet;
  - website menu labels still in English, excluding names that the reviewed locales keep in English;
  - the latest `ASSIGNMENTS.md` note per locale, dictionary keys whose English changed (`stale-dict-keys.py`), and open review-kit PRs.
- `... zechub_status.py all` runs both.
- It only fetches and parks a dedicated detached worktree `~/zechub-translations/_status` on `upstream/main`, so it is safe while a window runs in `_sync`.
- Engine tags come from `GT_LOCALES` in the script, which goes stale when a locale switches engine. Before scoping any GT run or calling a locale "GT" in a report, read `ENGINE_BY_LOCALE` in `~/zcashinside-strategy/zechub/tooling/sync/sync.mjs` (the only source of truth) and fix `GT_LOCALES` if it disagrees; a stale list once put a codex locale into a GT window and its label into a report.

## "Any new/modified page to translate?"
1. In `~/zechub-translations/_sync`: `git fetch -q origin main && git checkout -q --detach FETCH_HEAD`, then `node translation/detect-staleness.mjs` (seconds, no runner): stale / missing / high-severity per locale over the curated pages.
2. Report per locale group: the codex/LLM locales usually show nothing after a window (say so in one line); list only locales that show up, with the reason (GT locales per `ENGINE_BY_LOCALE` held until their glossary is imported, a new locale with only its Start Here pages until stage 2 is done). Offer the decision only where one exists (e.g. refresh the high-severity GT pages now with GT, or wait for the glossary).
3. What is coming: `gh pr list -R ZecHub/zechub --state open -L 60 --json number,title,author,files` filtered to PRs touching `site/`; split new pages from edits to curated pages, and estimate the cost of a mass "standardisation" PR series (pages x LLM locales) so Gianni can weigh it with the maintainers.
4. Only when something is runnable, continue with the full dry run in SKILL.md (Routine check).

## "Any news on PRs/issues?"
- One pass per repo (ZecHub/zechub, ZecHub/zechub-wiki, ZcashCommunityGrants/zcashcommunitygrants): `gh api "repos/<r>/issues/comments?since=<last check, ISO UTC>&per_page=100"` and `pulls/comments?since=`, dropping bloxster and bots; plus `gh search issues --owner ZecHub --created '>=<date>' --include-prs` for new PRs (a reviewer's second kit often arrives as a NEW PR, not on the first one).
- For each translation item act on it in the same pass: score a trial gist against `traps.json`, run `check_review.py` on a delivered kit (PR head file via `gh api .../contents/<path>?ref=<sha>`), size a stage-2 comment by its headings.
- "Translation, menu and glossary" scope: combine `zechub_status.py all` (open review-kit PRs, dictionary keys) with the comment/new-item pass above. Items from `gh search` can be issues: `gh pr view` fails with "Could not resolve to a PullRequest", so use `gh issue view`.
- A review-kit PR from an account that is NOT the reviewer assigned in `ASSIGNMENTS.md` for that locale (new account, no bio): flag it in the report and vet it (`gh api users/<login>`, bounty-reviewer-checks) before giving it any weight.
- Before proposing "import" for a locale whose reviewer answered, read that locale's full `ASSIGNMENTS.md` history (not just the latest note `zechub_status.py` prints): a second native check is often pending (found by an ambassador or by Gianni), and the import waits for it. Report such a locale as "waiting on second reviewer", not as ready.
- "Bounty status / any new commit?": (1) public bounty list (`bounty-platform.md`, status audit) as one table by status; `IN_REVIEW` means the assignee submitted, so find the delivery PR (`gh search issues --owner ZecHub --created '>=<date>' --include-prs`) and score it with `check_review.py` in the same pass; (2) `git log <last merge>..FETCH_HEAD` on ZecHub/zechub main and `gh api 'repos/ZecHub/zechub-wiki/commits?since=<ISO>'`: dismad's `upload <name>.json` / `testnet data update` commits are dashboard data, report them as one line; (3) issue comments since the last check (reviewers ask about payment there; payouts go via squirrel's export, so the API's `isPaid` can't answer it: route to Gianni). Append a dated block to `ASSIGNMENTS.md`.
- Report: one numbered block per translation item (what arrived, verdict with numbers), one line "not ours" for the rest, then the next actions as a short list for Gianni to approve.
- **Verify "done" claims against merged PRs** — when Gianni says a locale's pages are retranslated, search `gh pr list --repo ZecHub/zechub --search "<loc> codex OR regenerat" --state merged` before confirming. The glossary import PR and the Codex regeneration PR are separate; a merged glossary does not mean pages were retranslated. Flag the gap ("glossary imported but no regeneration PR yet — pages still need retranslating").

## "Which reviewed locales still need a full retranslation?"
Three numbers per locale from `upstream/main`, no runner:
1. Glossary state: `version`, number of terms whose `reviewed_by` is not the legacy steward, `meta.last_review` (v1-2 with 1 term = starter file, not reviewed).
2. `tool` distribution in `sync-state.json[<loc>]` (base tool before the first `+`): old engines (`gpt-5.4`, `google/gemma-*`, `qwen*`, `gt-static`) left in a reviewed locale = never regenerated. Suffixes show targeted passes (`+ptbr`, `+itglossary`, `+itreview`) that are NOT a regeneration.
3. Pages whose last commit is after the glossary file's last commit (`git log -1 --format=%ct upstream/main -- <file>` per page): ~all = regenerated; a minority = only sync windows touched them.
Report three groups: reviewed + regenerated, reviewed + waiting (with why: thin glossary, pending native read), not reviewed. Flag locales where a full regen would overwrite native line-level fixes (a steward's own `+itreview` preview corrections): propose regenerating only the pages without those suffixes.

## "Has locale X registered progress?" (pages axis, no runner)
- Live dashboard first: the staleness dashboard is the BODY of issue #1889 (`gh api repos/ZecHub/zechub/issues/1889 --jq .body`) — totals row, per-locale stale/missing table, high-severity list, pinned upstream SHA. Comments are usually empty; judge freshness by the issue's `updated_at`. Read it before running a local detector when the ask is a cross-locale picture; run `detect-staleness.mjs` locally only for the exact per-pair detail.
- Activity signal per locale, against the fetched ZecHub/zechub main: `git log -1 --format=%ad --date=short <main> -- translations/<loc>/site` (last page change) plus `git ls-tree -r --name-only <main> translations/<loc>/site | wc -l` (pages on disk). A fully synced locale shows 0 stale + a recent date; a locale held out of windows stops moving and accumulates a stale row for every later English edit — distinguish "active, in sync" from "paused by policy" before reporting progress.
- Pair with the reviewer axis from `ASSIGNMENTS.md`: reviewer registered/assigned/waiting is independent of page sync state; a locale can be fully in sync with no reviewer (import pending or declined) and vice versa. Report the two axes separately.

