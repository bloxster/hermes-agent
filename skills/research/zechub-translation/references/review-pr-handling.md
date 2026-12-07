## Handling reviewer PRs (glossary/menus kits) and merge policy

For a locale's own reviewer/steward submitting a full menu+glossary+pages review as PRs (not a filled kit), see "Reviewing an outside locale-review PR" below.

## Merge policy (Gianni, 2026-10-24)
- Site PRs (ZecHub/zechub-wiki, e.g. #1117): do NOT merge ourselves. Gianni prefers the maintainers (request review from dismad + zksquirrel) to merge. When he says "merge" on a site PR, confirm first; he reversed "merge 1 and 2" mid-run.
- Tooling-only PRs on ZecHub/zechub (review-kit code, fixtures) were merged by us (#2500) before he said stop; ask before merging further ones. Kit-fill PRs (only `test-fixtures/` kit files) are additive: merge on green CI after a MERGE review.
- Third-party PRs (another contributor's content or website PR) are the maintainers' to merge unless Gianni explicitly asks. When he does: fact-check the change against the primary source first (ZIP facts: `gh api repos/zcash/zips/contents/zips/zip-<nnnn>.md -q .content | base64 -d`, grep `Status:` and the activation heights; `gh api 'repos/zcash/zips/commits?path=zips/zip-<nnnn>.md'` shows when the status moved), then `gh pr update-branch` (they are usually BEHIND, and the ruleset blocks merging until up to date), wait for green, merge, then do the follow-up he named (screenshot of the live page after deploy, re-sync of the changed English pages in every locale as our own PR with his OK before merge).

- Before merging a third-party PR, check four blockers in one go: `gh pr view N --json isDraft,mergeStateStatus` plus the head SHA's workflow runs (`gh api "repos/ZecHub/zechub/actions/runs?head_sha=<sha>"`). A run at `action_required` (first-time fork contributor) is approved with `gh api -X POST repos/ZecHub/zechub/actions/runs/<id>/approve`; BEHIND needs update-branch; squash is refused, use `--merge`. A **draft** PR can't be merged at all: ask Gianni before marking someone else's draft ready (it overrides the author's "not finished" signal), and don't start a merge-when-green loop on a draft, it ends with "still a draft".
- Quick review of a third-party checker/tooling PR: merge it locally onto upstream/main without committing (`git merge --no-commit`), run the test suite and the tool on the full site, compare findings with/without it, `git merge --abort`. Report what it changes in one plain sentence.
- Duplicates of something we already merged: close with a one-line thank-you naming the merged PR (Gianni allows closing these ourselves). Check overlap per file and per behaviour first; a PR touching the same file but fixing a different bug is not a duplicate.
- A parked third-party translation PR that we promised to align after the glossary (e.g. a native proofread waiting for that language's reviewer) stays open even if conflicting; don't close it, note when to revisit.

## Sending kits to contacts outside GitHub
- Forum contacts (Zcash community forum): Gianni sends ONLY links to the kit files on GitHub `main`: no attachments, no tables pasted into the post. So a kit fix must be merged before he posts; give him the reply text with the two `blob/main/.../test-fixtures/{glossary,menus}-review-<loc>.md` links after the merge. A reviewer who prefers not to use GitHub may get the kits as .docx on request (sent privately, never attached to the forum post); offer that in the message.
- The bounty's Apply button appears only on that bounty's own page after GitHub sign-in; a contact who "can't find Apply" was on the front page.

## Unsolicited kit-fill PR from a new account
When someone with no bounty assignment opens a PR filling a review kit (check `author_association: FIRST_TIMER` and `gh api users/<login>` for account age/repos; a days-old empty account needs the identity scrutiny reviewer-agent-signals.md describes):
1. Score the PR head blob, not the local kit copy — draft kits get refreshed on main between sends, so the contributor's base may differ from `review-kits/glossary-review-<loc>.md`: fetch the raw head file (`gh pr diff N`, or `gh api repos/ZecHub/zechub/contents/<path>?ref=<head_sha>`) and run `check_review.py` on that.
2. One kit file delivered (glossary only, menus missing) is incomplete delivery, not a pass: run the scorer with an empty menus file and count glossary traps only (N/6 shown as 3/6). Ask for the menus kit before any import or bounty talk.
3. Catching all glossary traps with own-words notes is strong trial evidence for an unvetted applicant, but it does not prove nativeness or identity — confirm who referred them (e.g. an existing reviewer's recruit) and apply the normal unvetted path (second-native spot-check) before crediting or assigning.
4. Do not merge the kit PR even if it scores well: fold approved term choices into `<loc>.json` with credit at import, per the unsolicited-contributor rule in SKILL.md.

## Checking a reviewer's kit PR
1. Fetch the filled file from the reviewer's fork: `gh api repos/<user>/zechub/contents/<path>?ref=<branch> -q .content | base64 -d`.
2. Run `python3 ~/zechub-translations/review-kits-private/check_review.py <loc> <glossary.md> <menus.md>` (pass an empty file for the missing one). Never mention trap rows publicly; missed traps are fixed at import.
3. Typical problems seen (sw #2494/#2503, ig #2501): only one of the two files delivered; corrections written in Notes instead of ✅ (we move them at import, don't bother reviewer); many blank rows; style questions blank; inconsistent pairs across rows; broken table rows after edit; glossary vs menu contradictions (e.g. shielded, developer).
4. Draft one friendly comment (show Gianni first): ask for the missing file, list blank rows needing an answer, pairs to choose, typos/plurals, doubtful meanings. Plain English opening (Gianni removed the local-language greeting for ig). Asking about a contradiction between a trap row and the reviewer's own menu is OK (Gianni approved).
5. Log outcome in `review-kits/AMBASSADORS.md`.

## Reviewing an outside locale-review PR (author is the locale's own reviewer/steward, menu+glossary+pages shape)
Typical shape: content-repo PR (glossary `<loc>.json` drafts + regenerated menu titles + N repaired pages) plus a companion zechub-wiki PR (dictionary labels, maybe frontend code), often with an external evidence report. Review both diffs plus the report before drafting comments:
1. Verify scope claims against the diff, not the body: count changed page files, check every modified manifest entry carries the provenance suffix in `tool` with `src`/`src_commit`/`edited` untouched, and confirm glossary entries are `status: draft` (drafts must not affect prompts).
2. Spot-check claimed meaning fixes against the ENGLISH source (`gh api repos/ZecHub/zechub/contents/site/<path> --jq .content | tr -d '\n' | base64 -d`), not against the old translation — compare English, old Russian, proposed Russian. Expect most fixes to be real (finance-noun calques for staking terms, untranslated English words left inside prose, inconsistent term pairs like two words for shielded); hunt for the rare case where the "fix" itself drifts from the English wording — raise those as PR comments, not blockers.
3. For a wiki companion PR, check for behavior changes beyond wording. Two recurring classes: (a) a new dictionary namespace with English identity entries in `en.json` mechanically propagates English-valued keys to EVERY locale — expected, but say so in the review; (b) refactors of shared label logic (e.g. a sidebar label length preference) change every locale's sidebar, not just this locale. Localized aria-labels with English fallback are good accessibility fixes.
4. Check CI on both PRs: a fork PR on zechub-wiki may show only the unauthorized-Vercel status — confirm the required checks actually ran on the head SHA (or ask for update-branch) before supporting merge.
5. Comment only, never approve or merge (third-party rule above); credit the concrete real fixes found by name.

## Exceptions
- ig (dedegendiva, referred by Sarah): gets a second check from Gianni's Nigeria ambassador friend despite the referral no-spot-check rule.

## Facts
- Zcash Ukraine Telegram channel: https://t.me/Zcash_ua (52 subs; weekly Ukrainian "Zcash Ecosystem Digest", last post 2026-05-04).
- Stage-2 el message went on the bounty platform; Panos may not read it, so reminders also go on GitHub (#2427).
