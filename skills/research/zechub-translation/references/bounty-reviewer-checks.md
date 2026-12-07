# Sending the 10-row trial to a new applicant

Before assigning, record the vouch or trial result in AMBASSADORS.md. An assignee with no record (no trial, no ambassador vouch) gets the full trap-score and red-flag check at delivery.


When a reviewer applies on the bounty page and needs the trial:

1. **Source:** `translation/glossary/test-fixtures/glossary-review-<loc>.md` on `origin/main` of `zechub-content-fork`. Check it out with `git checkout origin/main -- translation/glossary/test-fixtures/glossary-review-<loc>.md`.
2. **Pick 10 rows** from the terms table — a deliberate mix:
   - 3–4 common terms (wallet, address, encryption) where the AI proposal is likely correct;
   - 3–4 Zcash-specific or tricky terms where the proposal may be wrong and a native speaker should notice (pool=استخر means "swimming pool", commitment=سرسپردگی means "devotion", etc.);
   - 2–3 rows with a `Suggestion: keep English` to see whether the reviewer agrees or translates.
3. **Include 2 style questions** (from the style table at the bottom of the kit). Pick ones the applicant's proposal already hinted at, to test whether they stand by their own choices.
4. **Post as a GitHub issue comment** on the language's issue, with the same ✅/Notes instructions from the kit header. End with "once this passes, you get the full N-row glossary + menus kit".
5. **Apologise for any delay** — applicants wait in silence and may think they were ignored.

The trial comment does NOT include trap rows (those go in the full kit later). The goal is to verify native fluency and judgment, not to catch AI use — that comes at the full-kit stage.

# Checking a reviewer's progress before delivery

1. **Bounty state + assignee:** public API `curl -s 'https://zechub.zone/api/bounties?page=1&limit=100&chain=MAIN'`, filter on the language name. Use `assignees[].user.nickname` (+ `assignedAt`); the top-level `assignee` field stays null. Delivery date = assignedAt + 10 days, capped by `timeToComplete`.
2. **Find their work on GitHub:** the GitHub login can differ from the X handle by a letter, so take it from the bounty nickname or the author of their issue. Forks are often renamed, so `repos/<login>/zechub` can 404. Run `gh api users/<login>/events/public` instead: ForkEvent/PushEvent show the real repo name. Then read `gh api repos/<fork>/commits/<sha> -q '.files[].patch'` to see which rows they filled.
3. **Before advising on how they used the columns, re-read the kit header** (`git show upstream/main:translation/glossary/test-fixtures/glossary-review-<loc>.md | head -15`). The answer goes in ✅ (`OK` / `keep English` / own word), *Proposed* stays untouched, and Notes is required for every changed or keep-English row. A common early mistake is writing into Proposed and leaving Notes empty.
4. **Mid-course nudge:** a short numbered tip list (columns, Notes in own words, month names/numbers/quantum for machine-translated locales, 3 evidence links, the menus file too, one PR with both files, delivery date). Post it on the reviewer's own language issue; a closed issue still notifies them. Show the draft to Gianni first.
5. Log it in `todo.md` (bounty id, assignee, fork, comment link, when to recheck).

# Checking a returned review and deciding the bounty

- **Score the trap rows on delivery** with `review-kits-private/check_review.py <loc> <glossary.md> <menus.md>` (it also prints shape and AI-similarity: notes similarity above ~0.6 is suspicious). Never reveal that a row was a trap.
  - To get a missed trap fixed, ask about it as a normal "one last row to double-check" question, with the reason the word reads wrong.
  - Fix any remaining missed trap at import.
- **A partial delivery may be a trial:** a reviewer may fill only the first rows on purpose, as a sample. Score those rows like a trial (traps caught, standard words, own-words notes). If it passes, tell them to finish the glossary, the style questions and the menus, and to open a PR from their fork.
- **Red flags of an outsourced review** (traps caught does not clear these):
  - notes like "updated with the interpreter's wording";
  - dozens of `keep English` rows sharing one boilerplate note;
  - notes asking US to "confirm" the word;
  - editor junk such as `.history/` files.
  Don't import it. Comment asking who the interpreter is, to re-check the keep-English rows (otherwise the menus stay half English), to decide the "confirm" rows and to delete the junk. Require a second native spot-check.
- **Second native check:** not for ambassadors or referenced reviewers; for them the trap score is the only gate. Check ASSIGNMENTS and the standing decisions before proposing a second reviewer. Otherwise prepare a blind second-check file (no names, no hints about which rows are doubted). Gianni may waive it when no active candidate exists; then import on the steward check alone (see `reviewer-delivery-validation.md`, Bounty rule).
- **Treat comparable reviewers alike** (same gate, same timing): they often know each other.
- **Bounty:** recommend Approve once the open rows are answered; never Decline. Gianni clicks Approve; payment is the maintainers' job.
- **Close the loop on the PR:** thank the reviewer, list what was taken, and say what happens next (import, then a trial).
- **Keep a waiting reviewer informed:** when a second check is being arranged, post a short note ("we treat PR X as your final answer, second check under way, keep the submission on hold") so they don't chase.

## Finding a second native reviewer
Search in this order, then present candidates with evidence to Gianni (he sends the DM himself):
1. **ZecHub PRs:** `gh search prs --repo ZecHub/zechub "<language> OR <loc>" --json number,author,title,createdAt`, then `gh api users/<login>` and `gh search prs --author <login>` for background.
2. **Zcash forum (Discourse JSON, no login needed):**
   - `curl -s -G https://forum.zcashcommunity.com/search.json --data-urlencode 'q=<language> community'` (also try the native-script name and "<language> translation");
   - `categories.json?include_subcategories=true` to find the language category, then `/c/<parent>/<slug>/<id>.json` for its recent posters;
   - `/u/<user>.json` for `last_seen_at`, and `/user_actions.json?username=<u>&filter=5` for what they wrote.
   - `/u/<user>.json` can come back sparse (hidden profile); `/u/<user>/summary.json` still gives days visited and topic titles. Category topics may have `last_posted_at: null`: guard for it in scripts.
   - Check each search hit for substring false positives before reading it as a lead ("farsi" matches farside.co.uk ETF links).
   - Best signal: someone who translated Zcash technical articles into the language and was seen recently.
3. **Wallet-app translators:** forum release threads of Zcash wallets (Ywallet/Zwallet, Zingo, Zashi) credit the people who translated the app's language file; search the thread for the language name, then the repo history of the l10n file for a GitHub handle.
- **No active candidate:** present the best stale leads ranked by evidence and last-seen date, with the channel that is still live (X handle when the forum account is dormant), plus a fallback (ask in the ZecHub / wallet Discords). Don't present a dormant forum account as reachable through the forum.
- **Rule out:** the same person under another handle (compare names in forum self-introductions with the GitHub reviewer), and accounts claiming "native" reviews in two unrelated languages.
- **DM draft:** English, short, cite why they were picked, ask for about 30 rows / 30 minutes, offer to send the list on a yes. Do not promise a tip: payment is the maintainers' call. The spot-check list later = the rows the first reviewer changed plus ~9 OK'd ones, no trap rows, no names.

An outside bug report that asks for a reward: see `tooling-pr-review.md` (keep the issue open, no closing keywords).
