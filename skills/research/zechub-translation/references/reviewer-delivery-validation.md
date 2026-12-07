# Validating a native reviewer's delivery (before import and bounty)

## Before anything: identify the reviewer
When a reviewer contacts Gianni by name, pseudonym, or platform nick, **always check `~/zechub-translations/review-kits/ASSIGNMENTS.md` and `AMBASSADORS.md` first** to match the name to a GitHub handle, locale, and PR number. These files track every pseudonym, real name, Discord/forum/platform nick, and GitHub login. Do not ask Gianni who someone is if the answer is in ASSIGNMENTS.md — he expects you to know. When you cannot find a match, search the files for partial matches (e.g. "Labore" → "Laboré" → starlabman) before asking.

## Steps
1. Verify delivery scope before reading the PR body or title: inspect each PR's changed-file list and fetch the exact glossary/menu fixture blobs from pinned head SHAs. Do not infer that linked PRs contain one kit each; a PR may touch only the glossary. If sibling/replacement PRs exist, compare their exact fixture contents and identify duplicates before scoring; preserve the thread with reviewer discussion/answers and ask Gianni before closing another open PR. Run `check_review.py` with an empty file for any missing kit so missing coverage is explicit.
   Before scoring, validate each Markdown table with an escape-aware parser against its header: check both row width and semantic column alignment, and treat `\|` as cell content inside Notes. A raw `split('|')` corrupts cell indices when Notes contains a pipe. A row can have the expected cell count yet put a rendering in “Seen today” and `OK` in Proposed, so a filled-row count alone does not prove the answer is importable.
2. Score: `python3 ~/zechub-translations/review-kits-private/check_review.py <lang> <glossary.md> <menus.md>` (test rows accepted/rejected, shape, similarity to the AI baseline).
3. Read the confirmed terms yourself for general-meaning words that miss the Zcash sense (e.g. government for governance, receipt for proof, trade for transaction, "the public" for transparent), typos, terms that disagree between glossary and menus, blank proposals for rejected rows, and style answers that do not match the language (native digits where the language uses 0-9, "Yes" to a which-quotes question).
3b. BEFORE drafting any comment, dry-run the importer in a throwaway worktree at a pinned current `upstream/main` SHA, using the exact PR-head files. If a kit is absent, use the base fixture only to confirm it is wholly unanswered; report it as missing, not delivered. For an existing locale, run both imports without `--write`. For a brand-new locale, first create a temporary schema-valid glossary skeleton, run the glossary import with `--write` only in that worktree, then run the menu import without `--write`; the menu rule-3 check depends on the imported glossary. Read the `Needs maintainer` section and validation errors before drafting; `Errors (0)` does not mean the import is ready while `Needs maintainer` still contains unresolved rows. This catches "rows disagree" (the same label confirmed two ways) and rule-3 splits (a glossary term rendered differently inside a menu label). Put all reviewer questions into ONE comment; group duplicate menu choices by pattern (plural, noun/verb, native word/transliteration), not one row at a time. Keep clear importer cleanup for the steward rather than asking the reviewer to reformat an answer whose intent is explicit.
   Brand-new locale (no `<loc>.json` yet): build a temporary skeleton from the current schema or a neighboring locale: `locale`, `version: 1`, `meta.language_name`, `native_name`, `engine`, ISO 15924 `script` (e.g. `Latn`), and `dir`; non-empty `style.variety` and `style.loanwords_text`; `terms: {}` and `changelog: []`. Do not use `meta.name` or `script: Latin`; the schema rejects them. Run the glossary import with `--write` first, then menus without `--write`: menu rule-3 checks compare against the imported glossary. Remove the worktree afterwards (`git worktree remove --force`); never commit the skeleton.
   Brand-only rule-3 hits (a product name kept English in one label and translated in another, e.g. "Akash Network") are maintainer fixes (a `context`), not reviewer questions.
   For a non-Latin locale, check whether `keep English` in the glossary (Latin letters) clashes with transliterations in the menus (wallet vs वॉलेट्स): ask "English letters or native letters for kept terms, same for menus and pages?" as the first question; it settles most duplicates.
   Free-text style answers (register, numerals, decimal separator) land in Needs maintainer too: encode clear ones yourself; ask only when the answer doesn't name a choice ("yes" to which-quotes / which-abbreviations).
   A missed menu test row that also shows up as "rows disagree" can be asked as that plain consistency question ("top menu has X, sidebar has Y; OK to use X for both?"), which never hints it was a test.
4. Check for an AI agent doing the review: test rows prove nothing here, because a good model catches general-sense traps too. Look for:
   - two deliveries of the same kit (gist vs PR, chat vs PR) that disagree on rows, especially opposite choices with notes that argue each way, or notes in English in one and in the native language in the other;
   - the reviewer's own public repos or issues holding "staging"/run logs ("this turn", "parent/browser", PAT errors);
   - identical "gentle nudge" comments to several grant programs within the same minute (`gh api users/<u>/events/public`).
   Then hold the ACK, the import and the bounty: ask publicly which version is final and require the second native check first. Raising it with another grant body (ZCG) is Gianni's call.
5. Reviewers often ask for the ACK somewhere other than the PR (a ZCG grant issue, the bounty chat); find it with `gh api users/<u>/events/public` and answer there.
6. Report to Gianni: test rows caught/accepted (private), doubtful rows with meaning, gaps, good points, proposal.

## Bounty rule
Stage 1 is paid only after validation: `check_review.py` scoring + steward check, plus a second native spot-check ONLY for reviewers who are not ambassadors or vouched (check `AMBASSADORS.md` first; Gianni can override per case, e.g. a referral, or when the only candidates found are years inactive: he then accepts the steward-checked review as is). Once he waives it, stop proposing second-check files or Discord calls; log the waiver in ASSIGNMENTS.md and move to import. For an ambassador, once the last open row is fixed, tell Gianni he can approve. If key terms are still wrong, the bounty stays open; do not import a glossary that would spread wrong terms into every generated page.

A test row still accepted at the end: ask about it as an ordinary "one last row to double-check" question, giving the Zcash meaning and a proposed fix (Gianni approved this), never naming it a test. Combine it with the thank-you that closes the review. If the reply changes number or case (singular for a plural label, a lowercase protected name), keep her wording and fix only the protected-name casing at import; tell Gianni.

## Gianni's order when a delivery needs work
1. Friendly PR comment (show the draft first): thanks; numbered doubtful rows, each with the Zcash meaning and a question; missing proposals; unclear style answers; "no need to edit the files, reply here row by row". List ONLY non-test rows: never name or hint at test rows publicly.
   If the reviewer has a sibling PR (menus vs glossary) whose labels depend on those open questions, post a short pointer there too: thanks, what is noted, which labels wait on the other PR, "reply there", nothing else to do here. Don't ask about test rows in either.
2. Re-check every revised answer against the Meaning column before accepting it: a reviewer fixing a flagged wrong sense often swaps it for a nearby wrong sense (note: footnote → "tip/remark" fa نکته), and an everyday word is worse still because it collides with its ordinary uses on every page. Also, in a non-Latin locale "keep English" is ambiguous: confirm Latin letters vs the native-script loanword (grant vs گرنت) when the menus already use one of them. Put the still-open rows in ONE short follow-up (thanks, numbered rows with the reason, "no need to change the files; we'll apply all your answers at import"); let debatable-but-native choices (a calque the reviewer defends as the common usage) go to the second checker instead of pushing.
   Then update the second-check file with the new answers; Gianni sends it to the second reviewer. Apply each answer to the Proposed cell (a "keep English" answer becomes `keep English: <term>`, and the matching menu row too, e.g. Transactions), keep rows the reviewer skipped (missing words) open, and turn the style table into Question | Proposed | Your answer so the second checker confirms the first reviewer's choices rather than answering blind; flag unusual ones as a question (English in brackets on every use vs first use only). Check the column count of every table row after editing (`awk -F'|' '/^\|/{print NF}' | sort | uniq -c`), then regenerate the docx from the .md. The first reviewer often answers in a comment without updating her files: check the PR's last commit date before saying the files changed.
3. Import (traps cleared or corrected first). When the reviewer is slow on the last one or two rows, Gianni prefers importing now with the choice that matches what the reviewer already confirmed elsewhere (his OK'd menu labels), or keep English for a still-wrong-sense term, rather than waiting; name the steward decisions in the commit and PR body.
4. Bounty decision (full if the second check mostly agrees, else partial). Gianni holds it until the glossary is COMPLETE (no blank rows) and the second check is back; when he asks "assign the grant?" earlier, report the open rows first.

## Blank rows with no proposal (native-created glossaries)
African and brand-new locales often come back with many rows blank and nothing to confirm. Gianni prefers giving the reviewer AI suggestions over an empty ask:
1. Parse the PR-head kit, list the rows with an empty ✅ plus rows marked "No" without a replacement, with each term's Zcash meaning.
2. Send ONE brief to codex terra and to fable separately (Standard <language>, correct diacritics, don't invent words, recommend keep English where speakers use the English word, never a word whose everyday sense differs; output English | proposal | short native explanation for brackets | back-translation | confidence).
3. Merge: agreement = one suggestion; one says keep English = "keep English, or <word>"; two native words = "A / B".
4. PR comment (draft shown first): thanks, the merged table labelled AI suggestions to correct, "write OK / keep English / your own word per row", plus a line asking to copy answers she gave in comments into the file. Rejected test rows may get honest suggestions in the table; never say they were test rows.
5. A reviewer who accepts every AI suggestion unchanged is a signal for the second check.

## Providing context for Zcash-specific terms
Reviewers often leave terms blank and ask for context or a URI (note, commitment, bond are the most common). Respond with:
- **note:** shielded unit of value, like a private coin. URI: `zips.z.cash/protocol/protocol.pdf#notes`
- **commitment:** cryptographic hash binding hidden data. URI: `zips.z.cash/protocol/protocol.pdf#notecommitscheme`
- **bond:** PoS staking bond, locked ZEC delegated to a finalizer. URI: `zips.z.cash/zip-0233`
- **turnstile:** pool-balance verification mechanism. URI: the Zcash protocol spec or `zcash.readthedocs.io`

Include these in follow-up messages — do not leave the reviewer to find context themselves.

## Deliveries via forum DM or file-sharing links (not GitHub PR)
Reviewers unfamiliar with GitHub (e.g. Dwarf for fr) deliver via forum DM with file-sharing links (drop.infini.fr, wormhole). Workflow:
1. Download the files to `~/Desktop/zechub/` or `~/Desktop/zechub/zechub-review-kits/`.
2. Diff against the originals sent (in `~/zechub-translations/review-kits/`).
3. Validate the same way as a PR delivery (coverage, meaning check, test rows).
4. The reviewer has no PR to merge — the steward creates the import PR with `Co-authored-by`.
5. Reply in the same channel (forum DM) with follow-up questions, not on GitHub.

## Delivered-back review sheets (ODT/docx of a sheet WE sent)
When a reviewer returns the steward-generated .odt/.docx sheet (rather than editing the PR fixture):
- Parse the ODT directly (`zipfile` + `content.xml`, namespace `urn:oasis:names:tc:opendocument:xmlns:table:1.0`, `itertext()` per cell) instead of `pdftotext -layout`: layout extraction glues and splits words at cell boundaries (e.g. `ÀwọnÀjọ`), and glued-word alarms must be confirmed against a rendered page image (soffice → pdftoppm → vision) before being reported as reviewer typos.
- Assert: data-row count equals the blank-row count of the sent sheet, ID sets match exactly (no extras, no missing), and answer/notes cells are populated where required. Any trailing bullet list outside the table is still authoritative reviewer content (often term preferences) — read it, don't discard it.
- Watch for answers that contradict the pinned glossary fixture (menu picks a loanword where the glossary confirmed keep-English or vice versa): list these as conflicts to resolve in ONE follow-up, together with the still-open Needs-maintainer rows, before import.

## Wrong-column answers
Reviewers sometimes put translations in the Notes column instead of ✅ Confirmed, put them in Proposed when it was originally empty, or put corrections in Notes while leaving the old answer in ✅. Do not reject the delivery — the answer may simply be misplaced. Importers can treat free-form confirmation text (e.g. “Wrong translation” or “keep English word”) as a literal target, and `OK` confirms Proposed verbatim even when Proposed is an instruction or placeholder. When Notes or a reviewer comment clearly states the final choice, normalize ✅ to the explicit rendering or canonical `keep English` yourself, then rerun the importer; do not ask the reviewer to fix importer syntax. Keep genuinely ambiguous choices open.

**Fix it yourself** — do not ask the reviewer to move answers between columns. Push a commit to their PR branch that moves Notes content to ✅ Confirmed for rows where ✅ is empty and Notes contains a native-language translation (not "OK", not meta-commentary). For corrections in Notes (reviewer says "the right answer is X" in Notes but ✅ still has the old value), update ✅ to match. Parse rows with an escape-aware Markdown table helper (`\|` is cell content); raw `split('|')` can shift columns when Notes contains a pipe. When appending steward text to Notes, join it with punctuation inside the existing cell or escape a literal pipe as `\|`; never use an unescaped pipe as a visual separator inside the cell. Check `cells[7]` empty + `cells[8]` has native text → swap, write back. Before committing or pushing, rerun the header-aware structure check and `check_review.py` against the exact fixture paths in the target worktree, then inspect `git diff --check` and the changed-row diff. A pass on a source draft does not validate its copied target; any width or ID mismatch blocks the commit until fixed. Commit message: "glossary(<loc>): move renderings from Notes to ✅ Confirmed column". This avoids an extra round-trip with the reviewer and lets import proceed immediately.

When the reviewer pushed fixes to the wrong branch (e.g. corrections on `patch-1` but the PR points to `main`): close the old PR, download the corrected files from the right branch (`gh api repos/<owner>/zechub/contents/<path>?ref=<branch>`), apply the column fixes, create a new PR from your own branch with `Co-authored-by`. Do not ask the reviewer to sort out Git branches.

## Word kit delivered back (.docx)
1. Dump every table row as a Markdown row `| a | b | … |` (python-docx in `~/rag/.venv`; replace `|` and newlines inside cells): term + style tables into a glossary file, menu tables into a menus file. Column positions then match `check_review.py` (glossary Proposed/✅/Notes = 6/7/8, menus label/✅/Notes = 3/4/5). Do the same for the copy you sent.
2. Diff the two INCLUDING the Proposed column. Reviewers often type their answer into Proposed, or several options in one cell ("X or keep English", "A/B"), and leave ✅ empty, so check_review reports those rows as blank: read them as answers and ask for one choice per row in ✅. First count how many Proposed cells were EMPTY in the copy you sent: for a near-empty glossary the reviewer is creating words, Proposed is the natural place for them, so thank her for filling it rather than calling it a format error; only the one-choice-per-row ask stays. Strip stray characters typed into the # column (`_3`, `}6`) when you reuse her file.
3. Report coverage per table first (glossary rows, style questions, menus): a file named Rev.01 is often a first instalment. Untouched test rows say nothing yet.
4. Before calling a cell a meaning error, check whether it slid from the neighbouring row (a commitment word under zero-knowledge) and ask about it as a likely slip.
5. Gianni sends the follow-up himself by DM: draft it short (thanks citing two of her notes, format fix, numbered doubtful rows, what is still to do, no rush), never mentioning test rows. Write it in the language Gianni asks for (he writes some reviewers in Italian).
6. When the reviewer answers follow-up questions via chat (bounty chat, forum DM) instead of updating the file, those answers are authoritative. Build a filler script that populates the ✅ cells from a dict of final answers (all sources: docx + chat + comments), so the import is re-runnable. Write both `glossary-review-<loc>.md` and `menus-review-<loc>.md`, push as a single PR with `Co-authored-by`, and merge. The reviewer does not need to touch GitHub.
6. A partial delivery on a mostly-blank glossary: offer a Rev.N+1 docx with AI suggestions so she only checks instead of inventing (Gianni's preference). Recipe:
   - rows to suggest = rows after her last answered row whose Proposed is empty; EXCLUDE test rows (`traps.json`) and rows that already carried a proposal, so the trial and her earlier choices stay intact;
   - one brief to codex terra and fable separately: neutral standard language, one singular rendering, keep English where speakers use it, never a different everyday sense, consistency with HER answers so far (list them), plus the style questions; output JSON; merge as in "Blank rows" above (enforce singular, e.g. herramienta);
   - edit HER file with python-docx (`~/rag/.venv`), adding runs, never replacing her cells: suggestion in the empty Proposed cell as grey italic `sugerencia: X` (native word for "suggestion"), style suggestions in the empty Current cell, follow-up questions as a new red bold paragraph in Notes of her rows, and a bilingual (English + her language) yellow-highlighted note under the title saying what Rev.N+1 adds and to answer in ✅, one choice per row; menus untouched when they already had labels;
   - render with soffice → pdftoppm and check the note page and a suggestion page with vision; save next to her file and in `~/zechub-translations/review-kits/`, add a line to `ASSIGNMENTS.md` that the second native check is mandatory (wholesale acceptance of suggestions is the risk).

## Word kit for an email
When Gianni wants a .docx to email a reviewer, reuse `~/zechub-translations/review-kits/ZecHub_review_kit_<loc>.docx` (bilingual instructions, glossary + style + menus, test rows in) if its glossary/menu row counts and blank-Proposed count match the committed kit on `upstream/main`; regenerate only when the committed kit changed after the docx. Render page 1 via soffice + vision before handing it over, and remind Gianni the reviewer must also apply on the bounty with GitHub.

## Second-check file
`~/zechub-translations/review-kits/ZecHub_<lang>_second_check.{md,docx}`; docx via `~/rag/.venv/bin/python` + python-docx (landscape, Table Grid, bold headers). Sections:
1. Zcash terms: English | Meaning | Example (from `terms.en.json`) | Proposed | Your answer | Notes — doubtful, test and clearly-fine rows shuffled together, with the reviewer's later answers applied.
2. Terms with no word yet: proposal column.
3. Website menus: English | Proposed | Your answer | Notes.
4. Terms proposed to stay English, as one line.
5. 3–4 plain style questions.
No reviewer name, no mention of doubts or tests.

Updating it after the first reviewer's new answers (often a PDF/table attached to a PR comment: `curl -sL` the user-attachments URL, `pdftotext -layout`; also read her latest kit commit with `gh api repos/<o>/<r>/commits/<sha> -q '.files[0].patch'`):
- copy the old .md/.docx to scratch first; newly translated terms join section 1 (Meaning from `terms.en.json`), spread among the existing rows and renumbered; terms she now keeps English leave section 1/2 and join the section-4 line (no term in both); drop section 2 when it empties and renumber the headings; update the matching menu rows;
- keep standard orthography in Proposed when her latest commit only drops diacritics (Ọchịchị → Ọchichi), and tell Gianni so the second checker confirms;
- test rows stay in, unchanged, with no hint.
- docx column widths: LibreOffice ignores per-cell widths; set `w:tblLayout type=fixed` on `tblPr` and each `tblGrid/gridCol w:w` (twips, `Cm(x).twips`), else the # column renders as wide as Meaning. Shade the answer columns (Your answer, Notes, Your proposal) light yellow. Render with soffice → pdftoppm and check two pages with vision, then copy to `~/Desktop/bounties/` and add an ASSIGNMENTS line.

## Importing a reviewer's comment answers (fa, #2710)
- Script: `~/zechub-translations/fa-kits/{apply_answers_2663.py,fa_steward.mjs,import_2663.sh}`. It writes the answers into the ✅ cells, then imports.
- Write the explicit rendering, never `OK`, on a row whose Proposed cell is wrong: `OK` on a test row confirms the wrong label.
- Rejections match substrings, and ZWNJ is not a letter. A rejected «بلاک» fires inside بلاک‌چین, and a rejected plural fires on the right plural. Check the `rejected` list after the import.
- Build the branch on the reviewer's unchanged commit and MERGE main into it; never rebase. A rebase changes the SHA, so their PR is not marked merged (merge commits only).
- Re-runs restore the kits from the reviewer's commit, not HEAD, or the Notes tags pile up.

## Merging reviewer kit PRs
ZecHub/zechub has 6 required status checks (curation-check, protected-terms, hash-lib-tests, menu-titles-fresh, manifest-invariants, frontmatter-parity) via GitHub rulesets. `gh pr merge --admin` does NOT bypass rulesets.

Test-fixture-only PRs (reviewer kit `.md` files) may trigger only `curation-check` — the other 5 workflows are path-filtered and do not run on `test-fixtures/` markdown. When this happens, the PR is blocked because 5 of 6 required checks never report. Workarounds:
- If the PR also touches other files (`.gitignore`, glossary JSON), all 6 may trigger — rebase onto latest main and wait.
- If only curation-check runs after rebase: Gianni merges from the **GitHub web UI** using the admin "Merge without waiting" button.
- Do NOT loop rebasing — if the second rebase still shows 1/6 checks, escalate to Gianni for web-UI merge.

## Quality red flags in glossary reviews
When validating a delivery, check for these patterns that indicate low effort or AI generation:
- **Zero notes on every row** combined with all 62 terms filled: a real native speaker has opinions and explains at least the non-obvious choices. No notes at all is a red flag.
- **All style questions empty:** reviewers who filled 62 terms but skipped all 8 style questions likely automated the glossary and didn't read the style section.
- **Inconsistency with the trial:** if the reviewer's trial used the correct Zcash-sense word (e.g. 証明 for proof) but the full submission uses the general-sense word (証拠), flag it — the trial may have been careful while the full kit was bulk-generated.
- **Wrong-sense terms that contradict the Meaning column:** check proof (≠ evidence/receipt), commitment (≠ promise/pledge), developer (≠ development), transparent (≠ see-through), governance (≠ government), note (≠ written note/remark), finalizer (≠ finalist/sports). The Meaning column explicitly warns against these; a reviewer who picks the warned-against sense either didn't read it or used a dictionary/AI. `commitment` is the most common miss — seen wrong in FR (engagement), JA (約束), ES (compromiso) across separate reviewers. When flagging it, provide the protocol-spec URI (zips.z.cash/protocol/protocol.pdf#notecommitscheme).
- **Dictionary-sense renderings** (a human non-specialist pattern, not AI): note → footnote (fa پاورقی), bond → debt security (fa اوراق قرضه), on-chain → "online" (fa برخط), trusted setup → "settings" (fa تنظیمات), viewing key with the words in the wrong order (fa مشاهده کلید for کلید مشاهده). Also check that two terms don't collapse into one word (grant and donation both کمک مالی), because the model then can't tell them apart.
- **Boilerplate notes:** a handful of generic English notes copied across most changed rows ("These are correct translations…") is thin, not disqualifying on its own; it raises the weight of the second native check.
- **Orthography fixed at import, not asked:** for Persian, add the missing zero-width non-joiner (نیم‌فاصله) in the reviewer's own entries (کیف‌های, ‑کننده, سخت‌افزاری) yourself and tell the reviewer in one line, "unless you object".
- **Glossary-menu contradiction:** a term translated one way in the glossary (e.g. faucet = フォーセット) but the opposite in menus (Faucets = 蛇口) means the reviewer didn't cross-check.
- **Singular forms given as plural** ("contrats intelligents" instead of "contrat intelligent"): the glossary needs the lemma; a plural signals copy-paste rather than considered entry.

## Resolving open items via chat
When a reviewer answers follow-up questions via bounty chat, forum DM, or messaging (not by updating files), treat those answers as final. Build a filler script with a Python dict mapping each term ID to `(answer, notes)` for both glossary and menus (menus keyed by the English label so every row with that label changes together); append a source tag to Notes (`[answer on PR follow-up]`, `[steward]`) idempotently so the script is re-runnable. Write the explicit rendering in ✅, never `OK`, whenever the answer is not exactly the Proposed/current cell: `OK` confirms that column, which on a missed test row is the wrong value. Then check every row still has the same column count.

## Import PR (after the answers are in)
- Shape: branch from upstream main, cherry-pick the reviewer's kit commit unchanged (keeps his authorship), add one import commit (answers into the kits + `<loc>.json` + locale registration) with `Co-authored-by: <login> <id+login@users.noreply.github.com>`. ZecHub/zechub allows merge commits only, so merging the import PR also marks the reviewer's PR merged.
- Keep the whole import in a re-runnable script under `~/zechub-translations/<loc>-kits/` (answers → skeleton → glossary import → pre-menus steward step → menus import → final steward step → `validate.mjs`); steps for a brand-new locale are in `glossary-review.md` ("Importing a brand-new locale").
- `--write` silently OMITS every Needs-maintainer row in BOTH imports, not only menus: rule-3 splits drop glossary terms (chain / on-chain / cross-chain) and both sides of a brand split (Akash Network / Akash Network Zebra). After each import compare counts (terms vs kit rows; distinct menu labels vs phrases + "Skipped: names kept in English") and re-add the missing entries with a `context` in the steward step.
- Review every `rejected` entry after the import: rejections match as plain substrings, so a rejected word inside another approved rendering (fa بلاک inside بلاک‌چین, even across a ZWNJ) or the plural of the target (ابزارها for ابزار) would fail correct pages in the gates. Drop those rejections, move the guidance into `context`, add plural/ezafe forms. Read `render-prompt.mjs <loc> <page under site/>` for odd "Never X" lines and duplicated style rules.
- Brand-new locale: `<loc>.json` gets ONE changelog entry at version 2, and `seed-sync-state.mjs` gets the ENGINE/SEED_TOOL lines. Before pushing run `validate.mjs --base <base>`, `node --test translation/glossary/lib/` and `translation/lib/`, `check-invariants`, `check-protected-terms`, `check-terms-file`, `gen-menu-titles --check`. Open the PR without merging; ask Gianni, and update the branch first if it is BEHIND. Apply to the `.md` kits on disk, verify coverage (`total/filled/empty` counts), create a PR with `Co-authored-by`, and merge. The reviewer does not need to touch GitHub.

For reviewers who answer in a language other than English (e.g. Mayra answering in Italian about Spanish translations): parse the answers carefully, map each to the correct term, and note the reviewer's reasoning. When a term has context-dependent forms (e.g. Spanish `blindado/blindada` depending on noun gender, or `transparente/transparenta`), pick the most common form and add a note explaining the variation.

## Handling gender-dependent adjective terms
Several terms are adjectives that change form by grammatical gender in Romance languages (transparent/transparente, decentralized/décentralisé, shielded/blindado). When the reviewer explains the variation, pick the form matching the most common noun context (usually feminine for address/transaction/pool) and add a note in the glossary entry. The model will adapt based on surrounding context.


- When Gianni says **"draft a response/message"**: show the full text in chat as markdown. He sends it himself.
- When Gianni says **"post a comment"**, **"thank him"**, or gives an explicit instruction to act: post the comment directly on the PR via `gh pr comment`, then show what was posted.
- When Gianni says **"write me the message"** or **"write me a short message"**: show the full text in chat. He may then say to post it, or send it himself via a different channel (forum DM, email).
- **Language of the message:** write it in whatever language Gianni asks for. "in italiano" = draft in Italian. He writes some reviewers in Italian, some in English, some in the reviewer's language. Default to English unless told otherwise.
- Default for bounty-approved messages: post directly ("submit your advancement on the bounty platform").

## Update ASSIGNMENTS.md after every session
After any reviewer interaction (delivery received, comment posted, bounty approved, PR merged, questions sent), append a dated entry to `~/zechub-translations/review-kits/ASSIGNMENTS.md` with the locale, action taken, and current state. This is Gianni's operational log and the identity lookup for future sessions.

## Batch multi-locale review
When Gianni asks to check several locales at once, fetch all glossary + menu files in parallel (one terminal call per locale), then run the analysis in one script. Report format: one section per locale with coverage table, quality flags, and recommendation (approve / needs work / ignore). Flag the actionable items clearly so Gianni can decide per locale without re-reading the details.

## Watching translator activity
Cron job (no_agent, every 30m) runs `~/.hermes/scripts/zechub-translation-watch.py`: new comments/reviews/PRs/issues in ZecHub/zechub and zechub-wiki by known translator handles (edit the TRANSLATORS set when someone is assigned), or translation-related by title/labels/changed paths; silent when nothing new; state in `~/.hermes/state/zechub-translation-watch.json`. Match new PRs on title and files only (body keywords give false positives).
