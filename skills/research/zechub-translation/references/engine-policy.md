# Engine rule: GT retired, locale → engine mapping

Standing rule (Gianni): Google Translate is RETIRED for all locales — bad quality and expensive. Never propose GT, never export Google credentials (`GOOGLE_APPLICATION_CREDENTIALS`).

## How locales route engines

`ENGINE_BY_LOCALE` at the top of `zechub/tooling/sync/sync.mjs` is the ONLY authoritative mapping. Every locale whose native glossary has landed routes `llm` (precedent conversions: ee, ig, sw, ha, yo). A locale with no glossary cannot take an LLM glossary pass and stays on the legacy engine, excluded from windows until its glossary lands (ak is the only one).

## The zero-work trap

sync silently PLANS ZERO work for a locale whose mapped engine is filtered out by `--engines llm` — the driver builds a page list from the detector, shards exit `synced=0` with `--pages: no pending work for: …`, and nothing errors loudly.

Before launching a window for a specific locale, verify routing with a scoped dry run:

```bash
node sync.mjs --worktree <wt> --include-missing --engines llm \
  --locales <loc> --pages <one-page> --dry-run
```

Confirm the plan table shows engine `llm` for the locale. If it maps to gt and its glossary has landed, edit ENGINE_BY_LOCALE first, then dry-run again.

## After converting a locale

1. Edit ENGINE_BY_LOCALE (delete the locale's legacy-engine narrative comment; one line on why it moved).
2. `node --check sync.mjs`.
3. Scoped dry-run (above) shows llm + expected mode.
4. Remove the locale from ALL driver exclusion layers: scan filter, fold_shard skip-list, held-units.txt (three hold layers must agree).
5. Update the driver's launch comment and this skill's state files.
