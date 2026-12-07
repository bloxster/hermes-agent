# Component-only English pages (no translatable text)

When an English page is reduced to a bare component (e.g. `<Gallery set="infographics" />`), the LLM sync returns output identical to the source and the gate rejects it, so that page fails in every locale.

**Rule:** copy the English page verbatim into each locale on the sync PR branch, set `src`/`src_commit` in `translation/sync-state.json` like a synced locale, and record `tool: "verbatim (no translatable text)"`. Re-run check-invariants / protected-terms / hygiene / numbers and detect-staleness before pushing. Why: retrying the LLM can never pass the identical-output gate.

**Dry run first:** run `translation-sync.yml` with `dry_run=true` to list the units; it can reveal stale pages beyond the one you expected (Infographics after #2563 alongside Gallery after #2564).

# GT -> Codex migration evidence (per language)

Before switching a GT locale to Codex, back it with: (1) a blind native A/B (kit in `test-fixtures/<lang>-quality-check/`, private key in `review-kits-private/<lang>-ab-key.json`, draft PR, closed after the answers), and (2) an internal benchmark on 5 *other* pages: automatic metrics (glossary hits/misses, rejected forms, links, code blocks, headings, leftover English) plus two blind LLM judges (Codex + Fable, X/Y randomised). sw results: native preferred Codex 9/10; glossary hits Codex 89% vs GT 62%, GT leaves more English. Scorer pitfalls: substring matches of rejected words inside URLs/paths (e.g. `pool`) and English "note that" / "non-custodial" give false misses; check them by hand.
