# Cross-locale menu additions

Use this when the English website menu grows after several locales have already had native reviews.

## Workflow
1. Define the locale set from `ASSIGNMENTS.md` and the delivered review records. Separate completed/accepted reviews from partial or open deliveries; a merged import does not establish payout, and an existing dictionary does not establish reviewer approval.
2. Pin the English menu source and locale dictionaries to live upstream SHAs (fetch or query the branch head; do not assume a local tracking ref is current). Read dictionaries with `git show origin/main:dictionaries/<loc>.json` into a temp dir — never from a checkout's working tree: the shared fork checkout may sit on an unrelated feature branch, which mimics gaps (whole locale files absent, old English key set, fake missing keys). Export stable IDs from that source and compare them with both each locale's earlier review kit and the exact delivered PR-head fixture. Report current IDs missing from the delivery, stale IDs, and changed English labels; a fully answered old kit is not a complete current-menu review. When deciding whether a kit went stale, separate real label-source changes (`dictionaries/en.json` label VALUES, `scripts/lib/menu-source.mjs` IDs) from mechanical propagate-to-all-locales commits (a new key copied into every dictionary): only the former stale a kit.
3. Resolve each stable ID according to its dictionary namespace, including nested `navigation`/`sideMenu` paths and flat label maps. Verify the current locale value exists, but classify it only as a baseline until its approval source is known.
4. Classify evidence per `(locale, stable ID)`:
   - **Exact same-locale reuse:** find the same English label in an earlier reviewed menu row and compare its localized value with the current occurrence. Reuse only when the wording agrees and context fits; identical English labels can take different localized forms.
   - **Glossary-supported draft:** match English terms to reviewed glossary IDs and verify the target exists in that locale. Use it to draft the full label; a glossary component does not prove the compound, inflection, or word order.
   - **No direct signal:** keep the current dictionary value as a provisional candidate or create a clearly marked phrase-level suggestion for native review.
5. Count exact-value reuse, glossary-supported candidates, their overlap, and rows without a direct signal. Deduplicate counts by `(locale, stable ID)`. Never count a website value as reviewer-confirmed without a review record; preserve protected names and menu-brand rules.
6. Send each prior reviewer a focused delta kit with the English label, current locale value, confirmation cell, and concise context. Avoid resending the entire old menu unless its IDs or English source changed materially. Keep generated wording visibly provisional, obtain native confirmation before importing, and then run the normal glossary/menu consistency and importer checks.

## Menu completeness audit ("does locale X cover the current site menus?")

Flatten both dictionaries to dot-path keys and diff key sets against the same pinned English source:
- Keys in EN absent from the locale = gaps. Split by namespace: gaps in `menuLabels`/`navigation`/`sideMenu`/`exploreMenu` mean the menus/nav are incomplete; `pages.*`-only gaps are page-card text, not menu.
- Keys in the locale absent from EN = dead keys the English dropped; cleanup material, not gaps (most locales carry the same dead set after upstream propagations).
- Count labels whose value is byte-identical to the English = untranslated share. Subtract names the corpus legitimately keeps English (brands, organizations, section titles held English) before calling the rest a gap; a mechanical propagate-commit makes a new key PRESENT but English in every locale at once.
- Key-complete (0 missing menu/nav keys) is NOT reviewed-complete: unreviewed locales get keys auto-propagated, so completeness only proves the site's current labels exist in SOME wording. Pair the audit with the review record before reporting "menus done".

## Interpretation
Report direct reuse separately from glossary-component matches and unanchored rows. Combined coverage is a candidate-seeding estimate, not a percentage approved or safe to publish. Keep bounty/payment status separate from translation-review status.