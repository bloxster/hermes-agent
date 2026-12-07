# Outside contributors' PRs: review, merge, thank

Covers a volunteer's native proofread or fix of existing translations (a review-kit delivery is `reviewer-delivery-validation.md` instead) and a contributor's NEW English page. Merge only after Gianni's explicit OK for that PR.

## Review
1. Fetch the head into a throwaway worktree: `git fetch -q upstream pull/<N>/head:pr-<N> -f`, then `git worktree add --detach ~/zechub-pr<N> pr-<N>` from `~/zechub-translations/_status`. Remove it after the merge.
2. Read the whole diff with `git diff upstream/main...HEAD --word-diff=plain -- translations/`. Check every change against `translation/glossary/<loc>.json`, both its terms (`target`/`forms`) and its `style.writing_rules` (gender/articles, sentence case, register). Confirm links, markup, numbers and protected names are unchanged.
3. A changed H1 changes the sidebar title in `translation/menu-titles/<loc>.json`. When several pages end up with the same title, compare their English H1s (`grep -m1 '^# ' site/<page>`) and other locales' menu-titles. The same English H1 means identical titles are correct.
4. Bookkeeping per the contributor workflow: `sync-state.json` gets `+proofread` appended to `tool`, `edited` stays false, `src`/`src_commit` unchanged (otherwise the pages go stale or stop syncing).
5. Run `bash ~/zechub-translations/window-checks.sh` in the worktree. A first-time fork's CI does not run until approved, so this is the only full signal. For any failing check, rerun it on a detached `upstream/main`: a failure that is also on main is pre-existing, so report it separately and do not block the PR on it.
6. Vet the author lightly (`gh api users/<login>`, `gh search prs --author <login>`). Check whether they overlap an open paid review for that locale (`ASSIGNMENTS.md`); if they do, the overlap rule in SKILL.md applies.

## New English page from a contributor (also after it has merged)
The expected file set is the page plus one line each in `translation/curated-pages.txt` and `translation/menu-titles/en.json`, and optionally in `protected-terms.json`. Anything else in the diff needs a reason.
1. **Fact-check against the primary source, not the page.** For an SDK/package, read the registry: `curl -s https://registry.npmjs.org/<scope>%2F<name>` and look at `dist-tags`, `time` (release dates), `versions[latest].engines` and `.repository`. Contributor guides are often LLM-written, so version numbers, dates and the publisher's name are exactly what can be invented.
2. **Curl every link** (`curl -s -o /dev/null -w '%{http_code}' -L <url>`).
3. **Count code fences:** `grep -c '^```' site/<page>` must be even. An odd count leaves the last block unclosed, so the wiki renders an empty code box (or swallows the rest of the page as code).
4. **Check the live render** in the browser: `zechub.wiki/<section>/<slug>` (lowercase, hyphens), then count `pre` elements and their text lengths; an empty `pre` is the unclosed fence.
5. Fix defects BEFORE the page's first sync window. Every locale copies the defect, and fixing it later makes 19 translations stale.

## Small follow-up fix PR (ours)
- From `~/zechub-content-fork`: `git worktree add --no-checkout -b <branch> <wt> upstream/main`, then in `<wt>` `git sparse-checkout set --no-cone '/<page path>' '/translation/' '/scripts/' '/.github/'` and `git checkout -q <branch>`. A full checkout breaks on long asset paths under eCryptfs.
- Edit with the patch tool, confirm `git diff --stat upstream/main HEAD` shows only the intended file, push to `fork` (the Brog pre-push runs on `site/` edits; push in the background), and open with `--body-file`.
- When Gianni says to merge when green, run `scripts/merge-when-green.sh <N>` in the background with notify, then report the merge SHA.
- Post the comment on the contributor's closed PR only AFTER the fix merges, since it says the fix landed. Thank them by handle, say what checked out (facts, links), name the defect, link the fix PR, and add a one-line tip that prevents a repeat (e.g. the even-fence check).
- zechub.wiki can still serve the old render right after the merge. Recheck the page later before telling Gianni the live page is fixed.
- Remove the worktree when done (`git worktree remove <wt>`).

## Merge mechanics (fork PR, strict required checks)
1. List the head's workflow runs: `gh api "repos/ZecHub/zechub/actions/runs?head_sha=<sha>"`. Approve each `action_required` run with `gh api -X POST repos/ZecHub/zechub/actions/runs/<id>/approve`.
2. `mergeStateStatus` BEHIND means the branch must be updated. This gh has no `pr update-branch`, so call the REST endpoint: `gh api -X PUT repos/ZecHub/zechub/pulls/<N>/update-branch -f expected_head_sha=<sha>`. The new head gets NEW workflow runs that again need approval: approve them and wait for `completed success`.
3. Merge only when the state is CLEAN, pinned to the head: `gh pr merge <N> --merge --match-head-commit <full sha>`.
4. A 502 or "Merge already in progress" on merge usually means GitHub is still processing it. Poll `gh pr view <N> --json state,mergeCommit` every ~40 s before retrying, and never retry with a different head.

## Thank-you comment
Post it after the merge: thanks by handle, then name the SPECIFIC real fix (the meaning error, quoted in the target language), then one line on what else was good (glossary rules followed, bookkeeping right). If they flagged problems in the English source, acknowledge them as source issues to fix there. Gianni approves the text unless he has already said to post a thank-you.
