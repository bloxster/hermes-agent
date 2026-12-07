# Condensed EN-override pages (pageOverrides)

Wiki EN pages whose served text is a full-doc editorial rewrite (zechub-wiki `src/lib/pageOverrides/`, gated `locale === routing.defaultLocale` in `src/app/[locale]/[...slug]/page.tsx`). Locale alignment = regenerate the translation from the SERVED text, not the raw EN source.

## Build the page registry and served-EN corpus (do this first)

1. Extract slug→rewrite-fn pairs from page.tsx: regex `slug\.join\("/"\) === "([^"]+)" && locale === routing\.defaultLocale[^{]*\{\s*processedMarkdown = (\w+)\(`.
2. Classify files: a file containing `.replace(` is a PARTIAL edit — regenerate the translation from its served EN too (see Partial-edit overrides below); only the CORPUS build differs (second registry + harness run).
3. Generate SERVED EN by running the real TS rewrites, not by regex-extracting templates: `node_modules/.bin/tsx gen.mts` that dynamically imports every `pageOverrides/*.ts`, feeds the raw EN markdown from the content repo, and writes `/tmp/served/<slug-slashes-as-__>.md`. This handles delegated templates for free (e.g. an upgrade page's fn delegates to a shared `rewriteUpgradePage` with per-page args — template extraction alone misses those).
4. Resolve slug→site file path by capitalization guesses + a manual fix table; drop pages where the rewrite returns the input unchanged (its guard no longer matches — rewrite is not live upstream, nothing to align).

## Per-page translation (bulk driver)

Masking rules, in order — order matters:
- FENCED code blocks (```…```) BEFORE inline code. The inline regex `` `[^`]+` `` alone matches across fence pairs and shreds the document; the model then sees a truncated-looking fragment and silently leaves the tail untranslated while heading parity can still pass. Verify fence-first masking on any page containing code fences.
- JSX component tags (`</?[A-Z]\w*[^>]*>`) tag-only, so inner prose still translates (PointList/PointItem, Gallery).
- Whole markdown links `[text](target)` atomically — masking term and URL separately corrupts `[Term FAQ](url)` patterns.
- HTML blocks (`<div…</div>`, iframe, `<a …</a>`).
- Protected terms from `translation/protected-terms.json`.

Chunking: split masked body at H2 boundaries (~6000 chars) — NEAR-hosted luna truncates long single-call outputs mid-document. Validate heading/table parity per chunk-joined output.

Always translate via NEAR: model id `openai/gpt-6-luna` @ `cloud-api.near.ai/v1` with `NEARAI_API_KEY`. OpenAI direct caps gpt-6-luna at 50 req/day/org; gpt-5.6-luna may have zero credits. Exponential 429 backoff.

Driver pattern (resumable): per slug×locale, keep `done.txt`; copy gated output into `translations/<loc>/site/<path>`; fail log separate. Smoke-test ONE page end-to-end and read its output tail before launching the bulk — the truncation and fence-shredding bugs were both invisible in exit codes.

- Verify placeholder WARNs against the SERVED EN before treating them as damage: grep each flagged token as a bare number in the served page (absent = model-invented, benign if it lives inside a masked span it can't corrupt) and grep the translation for the token and for leftover mask markers. The real failure mode is a dropped MASK SPAN (private-use marker lost in one chunk): the parity gates (headings/tables) still pass, so spot-check the flagged pages' content, not just counts.

Post-translation sweep, before committing:
- Diff every link label vs served EN: luna translates repo-name/code-ish labels ('crosslink_monolith' → pseudo-words). Skip labels containing placeholders or non-prose.
- Check leftover mask markers, URL-set identity, table row counts, image counts.
- Tiny JSX-component pages (Gallery) translate directly without masking.
- Grep regenerated locale pages for leftover English prose (ASCII-word-run lines): luna leaves short bold/lead lines untranslated even when the rest of the page is done — heading parity still passes, so only this sweep catches it.

## Repo bookkeeping for the PR

- `translation/override-pages.txt`: add EVERY covered page path (no `site/` prefix) — INCLUDING the partial-edit batch pages, or their number-parity findings come back as blockers at CI scale (the override downgrade is path-based, so an unlisted batch page blocks). Downgrade rule: for listed pages ALL number/version findings become warnings — served EN differs from raw EN in BOTH directions (content condensed AND new figures added), so number parity vs raw EN is meaningless; garbling protection comes from structure gates. In check-protected-terms, introduced→stale-source remap must strip the `translations/<loc>/site/` prefix (a `[a-z]{2}`-only regex misses nothing there but must include `/site/`).
- Checkers report per-locale totals too big to eyeball: group blocker/error lines by locale and diff against `git status --porcelain` — pre-existing findings live ONLY on untouched files (machine locales, old baseline); anything overlapping the batch's dirty files is a regression to fix. Verified triage shortcut: check-invariants PASS + model-replies PASS + zero blockers on the batch's dirty files = gates green for the PR.
- sync-state: recompute src hash with `translation/lib/normalize-hash.mjs` `hashPage(text)` — it takes TEXT, not a path (passing a path silently hashes the wrong string). Set mode=full, tool=near/gpt-6-luna.
- Regenerate menu titles when H1 changes; keep the locale's curated H1 word order for the H1 itself.
- Protected terms the rewrite dropped still fail CI as introduced — either rephrase a sentence to include them factually, or rely on the override downgrade once listed.
- Run gates locally with `--base origin/main` before pushing: invariants, check-numbers, check-protected-terms, check-page-hygiene, check-brand-drift, check-model-replies, gen-menu-titles diff.

Known traps: 'Crosslink 2*'-style asterisks can be genuine EN-source notation — verify against source before 'fixing'. Numbers the rewrite dropped must NOT be re-added into translations.

Partial-edit overrides (files with chained `.replace()`): regenerate the WHOLE translation from served EN with the same bulk driver — do not line-patch. Verified: translated files diverge from raw EN far too much for verbatim anchoring (~15% of edit anchors match), and headings restructure heavily in served EN (upgrade templates insert 'At a glance'/'What came after'; some pages halve their heading count). Whole-page regen through the proven pipeline with all gates is cheaper and safer than block-splicing.

Partial-edit corpus build: reuse the tsx harness against a second registry (slug→partial files). EN-only pages (no translation file in any locale) drop out of the queue — check all 3 locale files exist BEFORE translating.

## check-model-replies on override pages

Its structural test aligns translation blocks against RAW EN at `src_commit` — exactly the raw-vs-served mismatch that breaks check-numbers. Fix in the checker: load `override-pages.txt` and skip only `findReplacedAnchors` for those pages; keep the reply-opening pattern test everywhere. Gotchas: the checker's `source()` helper returns paths WITH the `site/` prefix while override-pages.txt entries have none — strip before set lookup; and `findAll(tr, en, enBase, tr)` takes the translation path as its 4th arg — a call site that omits it crashes inside the override test.

A 'model reply' hit on an override page can be REAL untranslated EN prose: the rewrite's condensed card text can itself start with a reply-like phrase (e.g. '**I am ready to use Zcash**' matches the `ready` opening pattern). Before treating such a finding as a false positive, check the served EN — if the line is genuine content, translate it in all locales instead of exempting the page. Extend the post-translation sweep: grep regenerated locale pages for leftover English prose lines (ASCII-word-run lines) and translate them.

When a parity gate fails at CI scale (hundreds of findings across many pages), check whether the failure is the raw-vs-served mismatch before touching translations: the fix is extending the override-pages.txt downgrade to that gate (as done for check-numbers — ALL findings become warnings — and check-model-replies — skip `findReplacedAnchors` only), never padding translations with content the rewrite deliberately dropped.

When persistent-memory writes hit the char limit, the failure is all-or-nothing per batch: remove/shorten stale entries IN THE SAME batch as the add; if consolidation keeps failing, drop the most dated long entry first rather than retrying the same shape.

## CI on bulk override PRs

The composite `protected-terms` CI job runs MORE steps than the local `--base` gates: it also audits stored model replies for changed translations (`check-model-replies` step — earlier bulk PR hit a failure only there, invisible locally). Before pushing a bulk PR, run or inspect that step too; when a step fails, read the exact failing step via `gh api repos/<repo>/actions/runs/<run>/jobs` (`steps[].conclusion`), since `gh run view --log-failed` can come back empty and generic FAIL banners from unit-test fixtures (`nosuchref`) are red herrings.

## Full-corpus run order (validated at scale)

One pass covers both override classes: (1) build the slug→fn registry from page.tsx; (2) generate served EN for FULL pages and PARTIAL pages separately (partials via the same tsx harness into a second dir); (3) classify: drop EN-only pages (no translation file in any locale), drop pages whose rewrite returns input unchanged (guard bailed — served == raw, normal staleness machinery watches them); (4) run the bulk driver per dir; (5) sync-state update + override-pages.txt append + gates + menu titles, all with `--base origin/main`.

Do not slice partial edits: verbatim anchor matching against translations runs ~15% (headings restructure heavily; upgrade templates insert/remove sections). Whole-page regen through the proven driver wins at any scale — cost is the same order as the block-splicing engineering.

Override-page slate at full coverage: full rewrites + partial edits − EN-only page (wallets) − 3 no-op guards (is-zcash-post-quantum, network-upgrades, zcash-governance) − penumbra/overwinter; verify the count against the registry before opening the PR.

## Extracting the slug→fn registry (composition trap)

- Extract EVERY `processedMarkdown = <fn>(` assignment per slug, in source order — some slugs COMPOSE two rewrites (e.g. a guide-stage fn then a node-release-notes fn, both applied). A regex that keeps only the last (or first) match per slug silently snapshots the wrong pipeline stage. The manifest entry is therefore slug → ORDERED LIST of `[file, fnName]`, not a single fn, and the harness applies them in sequence.
- Resolve each fn to its defining file by scanning the actual exports of `src/lib/pageOverrides/*.ts` (dict fn→file), not by guessing from names; report unresolved fns loudly.
- Pull entries from BOTH guard shapes: `slug.join("/").toLowerCase() === "a/b/c"` and the same without `.toLowerCase()`; normalize slug case yourself. Expect ~117 slugs; reconcile the count against page.tsx before trusting the registry.

## Served-EN snapshot for staleness (zechub-wiki repo)

The blind spot (detector hashes RAW EN; override edits live in the frontend repo) is fixed by a tracked snapshot there: `scripts/gen-served-en-snapshot.mjs` + `served-en-manifest.json` + CI check — details in `references/page-overrides.md` (Served-EN snapshot). Generator lessons:
- Resolve slug→file casing via ONE git-trees API call (per-directory `contents` calls blow the 60/hr anonymous limit; never raw-fetch the lowercase slug directly — GitHub raw is case-sensitive); match paths by normalized full path (strip all non-alphanumerics INCLUDING slashes).
- Fail loudly instead of silently shrinking the corpus: a missing EN source for a manifest slug must abort the run (in `--check` it exits non-zero), not SKIP — a silent drop deletes that page's drift detection downstream.
- Fetch everything at ONE pinned commit SHA (resolve via `repos/<o>/<r>/commits/<branch>` once; raw URLs accept a SHA): a branch-tip trees listing plus later raw fetches can straddle an upstream push and mix revisions.
- Honor 403/429 `Retry-After` headers; treat a truncated trees response as fatal; throw on normalized-path collisions (two distinct pages collapsing to one key must not resolve last-write-wins).
- Pin the tsx version in CI (`npm i --no-save tsx@<ver>`), set `timeout-minutes`, trigger on page.tsx + the generator + manifest + snapshot dir, and add a weekly cron: upstream-only EN edits change served text with NO commit in the frontend repo, so push/PR triggers alone leave the snapshot silently stale.
- Commit `.gitattributes` with `served-en-snapshot/*.md text eol=lf` for byte-stable hashing across platforms.

Artifact boundary (document it in the generator header): the snapshot is the TRANSLATION SOURCE — raw EN plus the semantic rewrite fns, BEFORE presentation-only transforms (image stripping, edit-badge removal). If page.tsx grows a semantic copy edit outside pageOverrides, move it into a rewrite fn so it snapshots.

Run an adversarial reviewer round (codex+fable, brief with generator + manifest + sample snapshots inline) on this generator before merge — one round found composed rewrites missed, 3 slugs unsnapshotted (guard regex too narrow), an unpinned fetch revision, and silent SKIPs. Fix real findings, rerun to full coverage, confirm CI green.

