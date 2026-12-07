# LLM diff-sync consistency pass (added 2026-11-09)

## Context
13 diff-sync locales were never bulk-regenerated with reviewed glossaries:
it, fr, pt, de, ar, hi, ru, ja, ko, tr, uk, id, el

They were translated page-by-page as content was added. The weekly sync runner
keeps them fresh by diff-patching only changed English blocks, but older pages
may use inconsistent terminology (pre-glossary or v1 glossary with 1 term).

## What's needed
- Audit each locale for terminology consistency against its reviewed glossary + menus
- Selectively re-translate pages with inconsistent terms
- No full regen required — just targeted fixes
- Low priority; Gianni said "soon or later"

## Locales with reviewed glossaries (62 terms)
el, es, ig, it, pt, sw, zh, ee

## Locales with minimal glossary (1 term)
ar, de, fr, hi, ja, ko, ru, tr, uk, id

## Priority
Start with locales that have full glossaries (it, pt, el) since the reference
terminology already exists. For 1-term locales, need glossary review first.
