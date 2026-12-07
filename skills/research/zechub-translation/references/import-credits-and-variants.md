# Reviewer credit and approved variants

Use this when importing a glossary/menu review with a second native check.

## Procedure

1. Pin the primary fixture commit and parse every term, style and menu row by ID.
2. Record the second reviewer’s exact approval and provenance. If the approval was relayed outside GitHub, name the relaying steward and do not invent a review URL.
3. Treat explicit second-native approval as authoritative for legitimate regional, grammatical and register variants. Do not collapse duplicate English labels into one translation merely to satisfy a consistency heuristic.
4. Represent deliberate same-English variants with `forms` and a `context` mapping the approved values to their review-kit IDs. Apply website values by ID, not by English label alone.
5. Credit both reviewers in imported entries, changelog/review record, commit trailers and both PR bodies.
6. Verify mechanically before pushing: every row is represented; no literal `OK` or `keep English` is a target; approved entries have reviewer attribution; dictionary values equal the reviewed ID values; glossary tests and website menu/dictionary-key gates pass.
7. Keep content and website changes in separate PRs. The website PR should normally touch only `dictionaries/<loc>.json`; hardcoded/source-only labels are a separately reported limitation unless source localization was explicitly requested.
8. Read back both PRs and any thank-you comment after posting. Report pending checks and deployment-auth failures as pending/failures, never as green.

## Scope boundary

A glossary/menu import does not regenerate translated pages. Run locale-specific adoption and page diagnostics separately; whole-corpus failures dominated by other locales are inherited baseline evidence, not proof that the import is defective.
