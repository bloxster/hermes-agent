# Engine migration (GT -> Codex) and second reviewers

## Moving a locale off Google Translate (decision 30/10, Gianni)
Goal: every locale on codex (GT ignores the glossary). Per locale:
1. Import the reviewed glossary + menus (review-kit.mjs import ... --write; steward edits in a re-runnable script; mark every non-reviewer word "Steward" in notes; one version bump per PR). Codex + Fable until MERGE, then PR.
2. Trial: a fresh detached worktree of upstream/main, copy the 10 GT pages aside, then `ENGINE=codex bash ~/zcashinside-strategy/zechub/tooling/translate_page.sh <loc> <worktree> <relpath>` per page (sync.mjs only touches stale pages, so it can't force a trial). Run the scripts/check-*.mjs gates with --base upstream/main.
3. Blind A/B for the reviewer: pairs in random order under translation/glossary/test-fixtures/<loc>-quality-check/ (README form + NN-Page-A/B.md), key in review-kits-private/<loc>-ab-key.json, opened as a DRAFT PR; message the reviewer with the PR link and the form blob link. Add the glossary words reviewers (Codex/Fable) doubted as Part 2 questions.
4. After the reviewer's verdict + Gianni's OK: switch ENGINE_BY_LOCALE in sync.mjs, regenerate all pages.

Pitfalls: `git mv -k` on untracked files silently does nothing (use mv); a `git switch -c` early in a failed && chain may already have created the branch; `git checkout -- translations/<loc>` wipes trial output, so copy it out first. Brog skips the test-fixtures pages as generated text, so its pass does not cover their content.
sw trial 30/10: codex 178 vs GT 111 glossary hits; GT lost links on 3/10 pages and left 47-72 English words on long pages.

## Second reviewers
Rule: ambassadors/referenced reviewers get no second native check (test rows only); others do (e.g. zh zwang1111 = Zheng = forum answer77777zh).
zh candidates found 30/10: lrqstudy (李荣强, forum since 2021, translated the Halo/Halo 2 articles, active) = best; hycorange claims native zh AND ja (doubtful, skip); vampirot (forum, non-technical). Find candidates through the forum Discourse API (search.json, /c/international/ch/29.json, /u/<name>.json) and `gh search prs`.

### Volunteer second reviewer after the bounty is done
When a volunteer offers to review a locale whose bounty is already delivered and imported:
1. Link the review kits on `main` (`translation/glossary/test-fixtures/{glossary,menus}-review-<loc>.md`, blob URLs): they hold the first reviewer's FINAL answers in the ✅ column, so the volunteer reviews the current choices, not the raw proposals. Check this first (`git log` + a few rows of the kit on upstream/main); if the kits on main are the unfilled export, link `<loc>.json` instead.
2. Verify every claim in Gianni's draft before he sends it (e.g. "all pages re-translated": count `sync-state.json` entries by engine/tool and find the regeneration commit).
3. Wording fixes to offer: "bounty" not "grant" (ZCG grants are a different thing and some reviewers hold one); drop internal tool names (Codex); say how to deliver: a forum reply, one line per change, "row number: word + reason", no GitHub needed. Unpaid, credited in the PR. Gianni may add that a ZecHub retroactive grant can be applied for; leave it to him so it doesn't read as a promise.
4. On delivery, apply per `glossary-import.md` (Merging multiple reviewers: the second reviewer's change with a reason wins), `Co-authored-by` the volunteer, then fix only the affected lines on existing pages (line pass), not a full regeneration.
