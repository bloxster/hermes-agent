# Standing decisions from Gianni (language lead) and repo conventions

Read these before any brand, glossary or full-check work.

## Brands and protected names
- Translations keep every name in translation/protected-terms.json exactly as in English, in Latin script, including people's names in ru/uk (no Cyrillic transliteration). Gianni approved this.
- Canonical spellings come from each project's own site (e.g. DarkFi from dark.fi). Changing protected-terms.json needs Gianni's OK.
- site/zechubglobal/ is an unrouted 511-page archive. Leave it alone (no brand or hygiene fixes) unless Gianni asks.
- Curve/Base/Bootstrap findings from check-protected-terms are false positives where the English uses the common word.

## Italian "di Zcash" rule (glossary it v5)
- "di Zcash" after a noun (la rete di Zcash, i portafogli di Zcash, un indirizzo TEX di Zcash).
- "in Zcash" for payments and donations; "per Zcash" for support and software made for Zcash.
- Keep "X Zcash": indirizzo/i Zcash, pagamento Zcash, protocollo Zcash, "il progetto Zcash" meaning Zcash itself, product names (l'app Zcash on Ledger), proper names.
- Never stack "di Zcash di <Name>": write "il software Zcash di Ledger", "la tecnologia Orchard di Zcash".
- Gianni wants a full list of expressions with context (docx) to review before any bulk wording change.
- Other locales: Gianni asks the es/fr/pt reviewers himself. Do not post questions to bounties or issues.

## Full check (CI only checks pages a PR changes)
- After big passes, run every scripts/check-*.mjs without --base (brand --all, hygiene --all, numbers, protected-terms), translation/check-invariants.mjs, and a structure scan comparing line and heading counts with English.
- Locally, run check-invariants with --base FETCH_HEAD. Without it, "src changed but translation did not" is missed.
- Hash-only passes (the English changed only in spelling, the translation is already right) need lines in translation/verified-noops.txt. Copy the printed line and tell Gianni, since it is a human-attested file.
- When asking Codex to triage a long findings list, require one table row per input line. Otherwise it skips most lines.

## Merging
- Gianni lets me merge my own ZecHub PRs once the Codex+Fable review and CI are green. Pipeline retranslations and large wording passes still get his OK first, unless he says to merge when green.

## Precision-slot reviewer routing (Gianni's standard setup)
- First choice for precision review slots (code review, verdict rounds): Codex sub via Hermes — `hermes chat -q -m gpt-6.2-astra --provider openai-codex`. Calls are flat-fee (logged as codex sub) and do NOT eat the NEAR AI daily budget.
- Fallback ONLY on Codex auth failure or quota exhaustion: NEAR AI, same model — `-m openai/gpt-6.2-astra --provider custom:nearai`.
- If both fail: STOP and ask Gianni. Never silently swap a different model into the precision slot (also encoded in skill `reviewer-model-routing`).
- Second reviewer in adversarial rounds (Gianni, standing): Claude Opus 5.5 via NEAR AI — `-m anthropic/claude-opus-5-5 --provider custom:nearai` (this DOES spend the NEAR AI daily budget). Merge gate: MERGE verdict from BOTH reviewers; any blocker/major → fix + delta round.
- Run the routing from skill `reviewer-model-routing`; this section records Gianni's intent — update both places together if it changes.

- 2026-10-30 (Gianni): goal is to move EVERY language off Google Translate (gt: ak, ee, ig, sw, yo) onto codex, because GT ignores the glossary. Per language: import the reviewed glossary, a 10-page codex trial compared with the GT pages, Gianni's OK, then switch `ENGINE_BY_LOCALE` and regenerate all pages (~2 windows per language at the codex quota). Swahili is the first.

## Google Translate credit
- The free Google Translate credit ends on **2026-11-16**. After that date ask Gianni before launching any GT unit (it needs paid credit). The remaining GT locales (ak, yo) then wait for their glossaries and move to codex; Gianni chose not to retry held-back GT pages for that reason.
- A GT refresh of the GT locales is allowed despite the "hold until glossaries" rule when Gianni OKs it (he did so to use the credit before it ended). Run `scripts/gt-scan.py` and the hand-fix steps in `pipeline-gotchas.md` (After every Google Translate run) before the PR.
