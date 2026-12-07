# Full repo check (translations)

CI checks only the pages a PR changes, so old damage never surfaces. After big passes run everything WITHOUT --base:

- node scripts/check-brand-spelling.mjs --all
- node scripts/check-protected-terms.mjs
- node scripts/check-numbers.mjs
- node scripts/check-model-replies.mjs
- node scripts/check-page-hygiene.mjs --all
- node scripts/check-brand-drift.mjs ; node scripts/brand-candidates.mjs
- node scripts/check-frontmatter.mjs ; node scripts/check-image-alt-text.mjs
- node translation/check-invariants.mjs ; node translation/gen-menu-titles.mjs --check ; node translation/glossary/validate.mjs
- node --test translation/lib/*.test.mjs translation/glossary/lib/*.test.mjs (globs; passing directories fails)

Expected noise: African locales (paused), protected-term misses for Curve/Base/Bootstrap (English uses the common word), hygiene errors in site/zechubglobal (unrouted archive: Gianni says leave it alone).

Lessons:
- Also scan structure: translation line/heading counts vs English catch duplicated or truncated pages (ja Track_Early page was duplicated with katakana Zcash; open as of 26/10, needs full regen + brand-hold decision on CoinMetrics/CoinTelegraph/Monero/Reddit).
- Codex triage of number warnings skips most lines unless told to output one row per finding.
- Brand/hash-only passes: run check-invariants with --base locally; unchanged translations need verified-noops.txt lines (human-attested file, tell Gianni).
- Rephrase idioms that invent numbers (fr "filiale a 100 %", ru "na vse 100%"): blocking findings fail CI whenever the page is touched.
- German genitive brand forms (Krakens) fail protected-terms: rephrase with "von Kraken".
- Italian "di Zcash" rule (glossary it v5): never stack "di Zcash di <Name>"; keep product names (app Zcash).
