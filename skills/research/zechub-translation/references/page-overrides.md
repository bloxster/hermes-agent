# EN-only page overrides and translated condensed versions

The wiki serves DIFFERENT English content from what the translation pipeline
sees on ~118 routes. Diagnose any "locale page behaves differently from English"
report here before calling it a bug.

## Why the divergence exists (by design, not a regression)

- `zechub-wiki` `src/lib/pageOverrides/*.ts` holds hand-written editorial
  rewrites of individual pages. `page.tsx` (~:6460-6480) gates each on
  `locale === routing.defaultLocale`: English visitors get the rewrite, every
  other locale gets `translations/<loc>/site/<Page>.md` from the content repo —
  a translation of the RAW English source, which the rewrite never touched.
- Neither repo's doc mentioned the mechanism until it was documented: add any
  new override page to the docs effort, don't assume a contributor knows.
- Staleness CI stays green by construction (it hashes the raw EN source, which
  never changed), so nothing automated flags the divergence. Only an EN-vs-locale
  side-by-side reveals it.
- The override only fires when its guard regexes match the current raw English
  ("if the source no longer has this shape, it is returned untouched") — an EN
  source edit can silently DROP the override and revert EN to the long form.

## Served-EN snapshot (blind-spot fix, in zechub-wiki)

The structural fix for the staleness blind spot lives in the frontend repo:
`scripts/gen-served-en-snapshot.mjs` renders every override page (fetch raw EN
from `ZecHub/zechub@main` at ONE pinned commit SHA, run the real rewrite fns —
ORDERED LISTS, since some slugs compose two stages — listed in
`scripts/served-en-manifest.json`) into tracked `served-en-snapshot/*.md`, and
CI (`served-en-snapshot.yml`, pinned tsx + `--check`, weekly cron for
upstream-only EN edits) fails any PR that edits
`src/lib/pageOverrides/**` without regenerating it. A new override added to
page.tsx must ALSO be added to served-en-manifest.json in the same PR —
manifest completeness is manual (nothing cross-checks page.tsx). Generator
hardening rules (pin-the-revision, fail-on-missing-source, LF gitattributes,
collision throws): `references/condensed-overrides.md` (Served-EN snapshot
section). ## Content-repo side (detect override drift)

Once snapshots exist, wire the detector (content repo, `detect-staleness.mjs`):

- Compare override pages against `hashPage(snapshot)` NOT raw EN; key the
  slug↔path mapping through a checked-in `translation/override-slug-map.json`
  (path → slug, generated from slug-files.json; string-normalizing the path is
  NOT enough — casing/underscore slugs like `zk_SNARKS.md` don't round-trip).
  Mark identity rewrites `{identity: true}` in the map so a missing snapshot
  for them is not misread as a broken checkout.
- Drift = snapshot hash ≠ `entry.served_hash` recorded at sync time. NEVER
  compare translation text vs EN snapshot directly — translations differ from
  English by definition, that comparison flags every pair (verified: 2200
  false rows). Seed `served_hash` for freshly aligned pages; entries without a
  baseline get an informational status, not drift.
- Missing snapshot must surface as its own status (never silently fall back to
  raw EN); a missing frontend checkout entirely = degrade to raw comparison
  with a printed notice, not an error (local runs have no clone).
- Workflow: shallow-clone the frontend repo into a sibling `path:` and pass its
  dir via env; `working-directory` matters once checkout uses custom paths.
- Verify BOTH modes locally (with and without the checkout) plus a drift
  simulation (append one line to a copied snapshot → expect exactly the 3
  locale rows for that page) before pushing.

Keep the content-repo detector in sync: record any further wiring changes
here.

## Two override classes — different translation work

Classify before costing: a full-doc rewrite has `return \`<big template>\``;
a partial-edit override is a chain of `.replace()`/splice helpers returning the
modified original.

- **Full-doc rewrites (~49 files)**: the locale's translation file must be
  REGENERATED wholesale from the rewrite. This is a paid whole-page job.
- **Partial edits (~69 files)**: only a few lines change. Do a line-level patch
  against the existing translation (find the corresponding translated lines,
  apply the equivalent edit), not a retranslation. Check whether the edited
  lines even differ in a given locale before spending calls.

## Pipeline for a translated condensed version (validated on Crosslink)

1. **Extract** the rewrite's template literal from the TS file (regex the final
   `return \`...\``; unescape `\`` and `\$`). It keeps placeholders
   `${fm} ${edit} ${imgIntro} ...`.
2. **Resolve placeholders per locale** from that locale's CURRENT translation
   file (front matter, GitHub edit banner, `/content-images/` refs, video
   iframe) — not from the English file, so URLs/assets match what the locale
   already serves. A missing image placeholder in a locale = build the source
   without it and say so.
3. **Mask before the model**, in this order:
   - inline code,
   - ENTIRE markdown links/images `[text](target)` as ONE atomic span,
   - HTML blocks (`<div>…</div>`, `<iframe/>`, `<a>…</a>`),
   - protected terms from `translation/protected-terms.json`.
   PITFALL: masking a protected term inside link TEXT separately from the link
   target makes the model mangle the adjacency (`[Crosslink FAQ](url)` came out
   as `…faq/)](Crosslink)`). Atomic links fix it; translate pure-prose link
   labels in a second mini-pass after unmasking (skip labels holding
   placeholders or no letters).
4. **Translate with the engine**, then gate before writing:
   - placeholder parity (same token set sent and returned; a missing token that
     is a protected brand name the model wrote literally is FINE),
   - heading-count parity (hard fail),
   - URL-set parity: every `](target)` in the source must appear in the output,
     and investigate any target that is not a URL (`](Crosslink)`, `](...)`).
5. **Write into the content repo** at `translations/<loc>/site/<Page>.md` and
   stamp `sync-state.json`: `engine: "llm"`, `tool: "gpt-6-luna"` (real
   producer), `src` = hashPage of the RAW EN source (unchanged — the staleness
   key must keep pointing at the raw source or invariants and the weekly sync
   both break), `edited: false`, mode `full`.
6. `gen-menu-titles.mjs` if an H1 changed, then the usual `--base` checks.

The weekly diff-sync then leaves these alone while the raw EN is unchanged; if
the raw EN changes, staleness flags the pair — which is the wanted behavior
(decide then whether to re-condense).

## Engine reality for this job (OpenAI platform key)

- `gpt-6-luna` on the OpenAI API: 50 requests/DAY org cap (RPD), and it rejects
  `temperature` (only the default is supported — send no sampling params).
  Read `x-ratelimit-*` / `Retry-After` headers on a 429 before looping: an RPD
  wall is ~29 min, not seconds.
- Budget: 1 whole-page call + a handful of link-label mini-calls per
  (page, locale). At 50 RPD the whole 49-rewrite × multi-locale corpus needs
  many days or a limit increase — quote that before promising a date.
- `gpt-5.6-luna` was a separate bucket with ZERO credits — an adjacent model id
  is not a fallback; probe each id's own quota.

## Agreed rollout

Pilot first (Crosslink + one partial-edit page, it/pt/es so Gianni can read
them), then batches of ~20 pages per PR into the content repo, LLM locales
only (machine locales keep their existing translations). PR bodies follow the
`i18n translation sync` hygiene: pages × locales, no engine/model mention.
