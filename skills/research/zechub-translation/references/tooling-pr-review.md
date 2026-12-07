# Tooling PRs and outside contributions: bug reports, parser hardening, proofreads, verification

Adds to the codex+fable review loop in SKILL.md ("Adversarial review before asking to merge", "Tooling PR review loop").

## Outside native proofread of translated pages
A volunteer's PR that edits `translations/<loc>/...` (not a bounty kit):
1. Vet the account (`gh api users/<login>`, `gh search prs --author <login>`) and check that it is not the locale's assigned reviewer's bounty work (`ASSIGNMENTS.md`); note an AI-drafting disclosure.
2. Fetch `pull/<n>/head` into a temp worktree and read `git diff upstream/main...HEAD --word-diff=plain -- translations/` in full. Check the claimed meaning fix against the English, and the edits against the locale glossary's `style.writing_rules` and term forms.
3. Changed H1s regenerate `menu-titles/<loc>.json`. Identical sidebar titles for several pages are correct when the English H1s are identical; compare with other locales' menu-titles for the same pages.
4. Bookkeeping per `docs/translation-contributor-workflow.md`: `tool += +proofread`, `edited` false, `src`/`src_commit` unchanged (so nothing goes stale).
5. Run `window-checks.sh` in the worktree. Then report and ask Gianni; merge only on his explicit OK (fork CI approval and merge order: `traps.md`, Infra). After merging, thank the contributor naming the concrete fix, and mention English-source issues they spotted.

## Outside bug report on our tooling
These are often AI-assisted proposals that ask for bounty approval before opening a PR.
1. Reproduce on `upstream/main` with a tiny node script that imports the real lib module, not a copy.
2. Measure real-world reach. Write the old module to a temp file (`git show upstream/main:<file> > <dir>/_old.mjs`, delete it afterwards). Run old vs new over every committed fixture plus `~/zechub-translations/review-kits/*.md`. Say whether the bug is latent (no real input triggers it) or live.
3. Implement it ourselves on a fresh worktree: `git worktree add -b <branch> ~/zechub-<topic> upstream/main` from `~/zechub-translations/_status`. Never use `_sync`, a window may be running there.
4. Run the codex+fable loop until both say MERGE.
5. Show Gianni the PR text plus an issue comment that credits the reporter by handle ("Reported in #N by @x") and leaves bounty/payment questions to the ZecHub admins. Offer the choice between that and letting the reporter open their own PR. Push only after his OK.
6. Never write `Closes/Fixes/Resolves #N` in the PR body or commit message when the reporter asked for a reward: GitHub auto-closes the issue on merge, and Gianni wants it left open so the maintainers decide on the reward. Write "Fixes the bug reported in #N" instead, and amend a commit message that already carries the keyword before pushing. If it got closed anyway, reopen it: `gh api -X PATCH repos/ZecHub/zechub/issues/<N> -f state=open` (works when `gh issue reopen` hits a GraphQL error).

## Parser hardening that skips input
A fix that makes the parser skip lines (code fences, comments, sections) must also surface ambiguous skips. Example: an unclosed block becomes a report error, and the CLI refuses to write when there are errors. Otherwise the fix creates a new silent-data-loss mode, and that is the first thing reviewers find. Also handle CRLF in every splitter: JS `.` does not match `\r` and `$` without the `m` flag does not match before it. Make nested-container rules (quote depth, list markers) apply to closers as well as openers.

## Verification commands
- Under Node 24 the default spec reporter prints no `# pass/# fail` lines: add `--test-reporter=tap` before grepping.
- Mutation check per rule: copy the module to `$TMPDIR`, apply one string replacement (assert the old text is present), run the test file, grep `^# fail`, restore the copy. Every rule must turn the suite red. A test that stays green against the unfixed code is not discriminating: drop it, or drop the redundant code it covers.
- codex lives in one specific nvm node version's `bin` (`ls ~/.nvm/versions/node/*/bin/codex`), not necessarily the newest. Put that directory on PATH before launching reviews, or the review file contains only `command not found`.
- Wait for both reviewers in one call: loop until fable's tail and codex's text after `tokens used` contain a verdict, or codex hit its usage limit. Keep the loop under the tool timeout; if it times out, just read the files in the next call.
- Gate-exemption changes (sentence-boundary and its Python twin): prove the corpus effect with an old-vs-new HIT DIFF, not just counts: `git show origin/main:<module> > $TMPDIR/old.mjs`, import both, run `boundaries(md, [], english, {ordinals})` over every `translations/<loc>/site/**` page against its English in a detached `_status` worktree, and print each hit the new version drops; read every dropped hit in context and confirm it is a real name start, not a hidden break.
- Verify each reviewer finding against the code before acting: a reviewer reading an inlined diff can report pre-existing behaviour or a check the twin performs elsewhere as a new bug. Fix only what is real, and say in the report which findings were false and why.
- When `claude -p` cannot authenticate, run the fable review through `hermes -z "$(cat brief-inline.txt)" -m claude-fable-5 --provider anthropic` with the patch and the full changed files inlined in the brief (no file tools on that path); expect 20-30 min for a ~35 KB brief, launched detached (`setsid nohup`). The output file stays empty until the end, so poll for `VERDICT`, not file size.
- Never pipe a `git checkout -p` (or any interactive git command) in a scripted tool call: it waits on stdin and prints a prompt instead of restoring. For a mutation check restore with the inverse `sed` (or `cp` from a backup) and grep that the original line is back.
- When the translation window and the codex review share the codex quota, run fable first and defer codex until the window ends; never push a tooling change before both reviewed (or Gianni waives codex).
