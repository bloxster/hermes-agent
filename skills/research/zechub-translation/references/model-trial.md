# Comparing translation models / providers

Use when Gianni asks whether another engine (an API provider, a cheaper model, a
self-hosted MT server) could replace codex, or wants the cost of a switch.

## Answering "could X replace codex?"

- Start from the existing trial before proposing a new one: `~/zechub-translations/model-trial/README.md` (arms, scripts, status, Gianni's Italian blind-read impressions) and the judge outputs in `judge/out-*.txt` + `judge/mapping.json`. Aggregate them (mean `overall` per arm per judge, best/worst counts) and quote the ranking; the current engine is not necessarily the best-scoring arm (terra scored mid-table, below gpt-6-sol at the same input price). Keep new arms on the same base commit and test set so old and new scores stay comparable, and keep the reference arm's existing results instead of spending codex quota on it.
- When Gianni wants a broad comparison run in another session, write the brief as a file in the trial dir (`PROMPT-<topic>.md`): goal, what exists (paths, prior scores, his blind-read notes), provider key/base/catalogue URL, the arm list rule (every chat model, plus a low-reasoning variant of each reasoning model), constraints (don't touch `_sync` or running window drivers, no codex quota: run the GPT judge through the API), a budget ceiling with an ask, and the report shape. Give him a one-line paste to start it.
- Classify the engine first. Classic NMT (LibreTranslate/Argos, NLLB, GT) is
  sentence-level: no glossary or register rules, weak Markdown, and it misreads
  domain terms (stake, finalizer). Check its language list against our 19
  locales (`curl <server>/languages`); LibreTranslate lacks ak/ee/ig/yo. Only an
  LLM keeps the glossary prompt, so only LLMs are switch candidates.
- Gianni's priorities for a switch: quality first, then cheapest; fully
  independent of his hardware and of ZecHub servers (API key + GitHub-hosted
  runners); adversarial code reviews stay local on codex.
- Gianni (2026-11-13): frontier models (Fable, Opus 5, Sonnet 5, Astra class)
  are overkill for translation, so leave them out of trials. Keep any frontier
  results already in the trial as free reference points.

## Cost estimate

1. Measure the last 30 days from `~/.codex/sessions/**/*.jsonl` (`token_count`
   events, last `total_token_usage` per session; classify by the first user
   message that is not `# AGENTS.md`). Split translations from review briefs.
2. Price per model: uncached input × input price + cached input × cache-read
   price + output × output price. Present a table per model, translations only
   when reviews stay on codex, and say the plan subscription is still paid.
3. Caveats to state: codex agent overhead inflates input; a backlog month
   inflates volume; "thinking" models bill reasoning as output (one ja page drew
   14.5k completion tokens on GLM 5.3 Flash), so measure `completion_tokens` in
   the trial and test lower reasoning settings before ranking on price.
4. Provider catalogues change: read the live model list (`GET /models` with the
   key, or the provider's models page) before promising a model. Aggregators
   such as Venice carry open models only; closed models (GPT, Claude, Gemini)
   need a provider that resells them (e.g. NEAR AI Cloud).
5. Where to reach each family for a trial BEFORE the production key exists
   (quality is the same model, only the bill differs):
   - OpenAI models: the real codex CLI with `-m <id>` (`gpt-6-sol`,
     `gpt-5.6-luna`, `gpt-5.6-sol` resolve on his ChatGPT plan); smoke-test each
     id with a one-line `codex exec` first. Count those arms against the codex
     quota (~15 units per arm on the standard test set).
   - Claude models: `hermes -z "<prompt>" -m claude-<x> --provider anthropic`
     (the shim routes any `claude*` model id there). `ANTHROPIC_API_KEY` in
     `~/.hermes/.env` may be empty while Hermes still authenticates, so don't
     call the Anthropic REST API directly.
   - Open models: Venice (`VENICE_API_KEY`, `VENICE_BASE_URL` already in the
     shell env) through the shim.
   - A model no route offers (Gemini): use the nearest open sibling on Venice
     (Gemma) and label it a stand-in; a local LM Studio run needs Gianni's OK
     first (shared GPU).

## Running the trial through the REAL pipeline

Don't write a separate translator: route `translate_page.sh` itself to the API,
so masking, mask repair, sections and every gate are identical to production.

1. Shim: copy `scripts/codex-api-shim.py` to `<trial>/shim/codex` (chmod +x)
   and put that dir first on `PATH`. It implements `codex exec -m <model> ...
   -o <file> -` against `MT_BASE_URL` with `MT_API_KEY`, logs usage (prompt/cached/completion/reasoning tokens, finish reason, secs) to
   `MT_USAGE_LOG`, and is what both `translate_page.sh` and `mask_repair.py`
   call. Extra env: `MT_REASONING` (reasoning_effort, or Anthropic effort controls for `anthropic/` ids), `MT_MAX_TOKENS` (per-model output cap — mandatory on NEAR's Claude route), `MT_STOP_FILE` (402/budget stop). Smoke-test each model with a one-line prompt first, then one REAL page per arm before committing to the full run.
2. One detached worktree per arm (`git -C ~/zechub-content-fork worktree add
   --detach <trial>/wt-<arm> upstream/main`; the sparse checkout applies), so
   arms run in parallel. The reference arm uses the real codex (`gpt-5.6-terra`).
3. Driver per arm (`CODEX_MODEL=<model-id>`): for each page × locale run
   `translate_page.sh <loc> <wt> <page>`, record rc/time/last `ok|fail` line,
   copy passing outputs to `results/<arm>/`. Run all arms as one background job
   with `persist_on_release`.
4. Test set: 3 pages of different shape (technical with many protected names,
   tables/code, prose/lists) × ja de ar id it. A GT locale needs a glossary file
   first (render-prompt errors without `<loc>.json`).
5. Score per arm: commit the worktree with hooks off, then
   - `boundaryDelta` (sync/lib/sentence-boundary.mjs) and `passthroughDelta`
     (sync/lib/passthrough.mjs) against main's translation, exactly as sync does;
   - protected names lost (word-bounded counts vs English);
   - `scripts/check-numbers.mjs --base upstream/main` and
     `~/zechub-id-samples/tools/audit_window.py upstream/main <out.json>`;
   - pass rate of `translate_page.sh` itself (what production would accept);
   - tokens, seconds and cost per page from the usage log;
   - then a blind judge pass on anonymised outputs per (page, locale), and the
     Italian outputs of the top 3 for Gianni's own blind read.
6. Report one table: model × (pass rate, gate failures, names lost, number
   errors, judge score, cost/page, projected cost/month) and recommend the
   cheapest model within reach of the reference. Nothing from a trial is
   pushed; remove the trial worktrees afterwards.

## Reusing the API adapter for an approved regeneration

The existing `scripts/codex-api-shim.py` also lets the real sync runner call NEAR without invoking a full Hermes agent per page. Put a private executable copy named `codex` first on the run's PATH, set `MT_BASE_URL=https://cloud-api.near.ai/v1`, `MT_API_KEY` from the saved key (never print it), `MT_REASONING=low`, `MT_USAGE_LOG`, `MT_STOP_FILE` and `MT_MAX_TOKENS`. Invoke sync with `--llm-engine codex --model openai/gpt-6-luna`; this selects the compatible transport, NOT a ChatGPT account. The runner otherwise labels the producer `codex/openai/gpt-6-luna`, so correct accepted entries to `nearai/openai/gpt-6-luna+glossary-vN` before reporting provenance. Smoke-test both the endpoint and an actual page, verify new glossary targets in the result, and preserve other locales' manifest entries from the pinned base. Small committed batches retain progress. On resumption, verify live processes and worktree state rather than trusting a previous launch claim. A temporary full-regeneration deletion commit must never be pushed; restore failed pairs from the pinned base and rebuild a clean publication branch first.

- Restore each rejected pair's original target before retrying after a deletion-based regeneration; otherwise delta gates compare against an artificial empty baseline and reject inherited formatting. Keep its regeneration manifest entry absent until acceptance; restoring a target is not a successful regeneration.
- Rebuild publication state from current main, replacing only the scoped locale. Rewrite temporary `src_commit` values to the real source base only when the English is identical; hold aside pages whose English changed since generation and refresh those separately. Assert other-locale provenance equality and zero unintended deletions.
- Consolidate multiple unpublished glossary drafts into one release bump against main (`base.version + 1`), with a changelog naming every `changedApproved()` term and phrase. Preserve both reviewers' distinct credits, assert terms/phrases/style are unchanged, and align producer glossary-version tags with the final release. Carrying local draft v3 onto main v1 fails the real version gate.

## Budget and incomplete arms

- Before launching, check the provider key can pay for the whole trial (Venice:
  `GET $VENICE_BASE_URL/api_keys/rate_limits` → `balances`, `accessPermitted`)
  and estimate the cost from a first page per arm: thinking models bill 10-30k
  completion tokens per page, and a Kimi K3-class model costs ~$0.50/page.
- An HTTP 402 (`spend limit exceeded`) is not retryable and fails every
  remaining call of that provider at once. Stop those arms, report them as
  INCOMPLETE (n/15), and never rank a pass rate that includes credit failures;
  ask Gianni to raise the limit or drop the arms.
- When the full arm list costs more than the ceiling, don't wait idle: propose
  tiers (e.g. every arm at or below the reference arm's price first), run the
  cheapest complete tier, and keep every skipped arm's one-page probe. Probes
  plus the resumable driver mean a top-up later continues the strong arms from
  where they stopped instead of re-buying pages.

## Quality judging (mechanical gates don't separate strong models)

On the standard set every strong model passes nearly all gates; the
differences are in fluency and terminology, so the judge pass decides.

1. One judge file per (page, locale): the locale's prompt head
   (`prompt_head.py <loc> <page> <wt>`, i.e. glossary + style rules), the English,
   then each arm's output under a letter shuffled with a fixed seed; save the
   letter→arm mapping separately.
2. Two judges from different families, run in parallel (`xargs -P 5`):
   `hermes -z "<brief>" -m claude-fable-5 --provider anthropic` and
   `codex exec -m gpt-6-sol -s read-only -C <judge-dir> -o <out>`. The brief tells
   the judge to READ the file itself: a judge file is ~100 KB and a single argv
   argument is capped at 128 KB. Score accuracy, fluency, terminology, format and
   overall 1-10, list the worst concrete errors, end with one JSON line
   (`{"scores": {...}, "best": "X", "worst": "Y"}`).
3. Aggregate per arm: mean overall per judge and combined, per locale, and
   best/worst pick counts. Report whether the two judges agree on the ranking
   (rules out self-preference) and where the cheap models lose (usually fluency,
   not accuracy).
4. Gianni's blind read decides. Give him the Italian outputs of the top models
   plus the current reference, letters reshuffled per page and the mapping kept
   private until he has scored: one `.docx` with all versions and a yellow score
   table (page, letter, score 1-10, note), AND one PDF per letter with the same
   pages in the same order, each page starting on a new sheet, so he can open
   them side by side full screen. Render Markdown tables as real Word tables,
   bold/italic as formatting, links as their text; check the render (soffice →
   pdftoppm → vision) before sending. Accept scores in chat as
   "<page> <letter>: <score>, <note>".

## Provider quirks: NEAR AI Cloud

- Key `NEARAI_API_KEY` is in the shell env; base `https://cloud-api.near.ai/v1` (OpenAI-compatible chat/completions + responses). Public price list: `GET /v1/model/list?limit=200` (prices are per-token decimals; ×1e6 for $/1M). The trial dir keeps a saved copy (`model-trial/near/catalogue-*.json`) — re-fetch before quoting prices; models and prices change weekly.
- The API key CANNOT read the credit balance: every `/v1/organizations/*`/usage endpoint returns "Invalid or expired access token" (they want a dashboard session token). Only `POST /v1/check_api_key` works with the key (validity + sufficient credits). To watch spend during a run, sum the shim usage logs at catalogue prices and stop arms at a cap (budget-guard pattern); ask Gianni for the dashboard figure once to calibrate.
- Anthropic models via NEAR: the default `max_tokens` is 4096 and the response is EMPTY content when the cap is hit — always send `max_tokens` per model (catalogue `metadata.maxOutputLength`; cap ~64k, the trial caps at 65536). `reasoning_effort` is rejected (400 "Extra inputs are not permitted"); use Anthropic's own controls, which NEAR passes through: `"thinking": {"type": "disabled"}` plus `"output_config": {"effort": "low"}`. The newer Claude generations think adaptively by default and bill 13–33k output tokens per page WITHOUT reporting them as reasoning tokens — always run an effort=low arm for them, or their cost column is meaningless.
- Never compare prompt-token counts across providers: tokenizers differ (Claude reports ~1.5× OpenAI's for the same prompt). Compare $, not tokens.
- Some models reject `temperature` (400 naming the field) — retry the call without sampling params; smoke-test plain / temp / low / minimal / none per model and keep only the accepted variants.
- Reasoning runaway: several models spend their ENTIRE output allowance on reasoning and return no final message (seen on Qwen 3.6, GLM 5.3 and gpt-5-nano at default effort; Kimi K2.6 hits its hard 8192 output cap). Classify "no final message" as a MODEL failure that counts against the pass rate, not an infra failure — only shim/HTTP errors (`codex exited 1: shim error ...`) are retryable infra. HTTP 500/502 "model currently unavailable" is transient: retry the arm later, report UNAVAILABLE if it persists.
- A translation call killed at production's 900 s limit counts against the model's pass rate (production would reject it too); slow reasoning models (30k+ reasoning tokens/page) time out reliably — their low-effort arm is the real candidate.
- `openai/gpt-5.6-terra` (our codex model) is NOT offered ("model not found"). OpenAI models on NEAR are "Incognito" tier (TEE router hides the account; inference runs at OpenAI), fine for public wiki text.
- `translate_page.sh` runs codex with `--ephemeral`, so `~/.codex/sessions` holds no token usage for translations: measure tokens through the shim's `MT_USAGE_LOG` in a trial instead.
- Balance: `GET /v1/organizations/{id}/usage/balance` needs a dashboard session, not the API key; ask Gianni for the number (dashboard "Credits remaining") and run `near/budget_guard.py <cap>` beside every NEAR job.

## NEAR trial results (2026-11-13) and pitfalls

Result: gpt-6-sol 8.85 ($0.040/page) is the quality pick; nothing cheaper is within 0.3. gpt-5.6-luna 8.06 ($0.005) and gpt-6-luna-low 7.66 ($0.002) match or beat terra (7.68) → candidates for diff updates; nano models 3.7-5.5 (no); gemini-3.1-flash-lite 7.22 (clean gates, weak fluency). Two judges agreed (Spearman 0.96). Details and table: trial `README.md`, `near/report-table.md`.

- Gianni: frontier models (Fable, Opus, Sonnet 5.x, astra) are overkill for translation; don't run them unless he asks.
- Probe first: one page per arm (`run_near_arm.sh <arm> <model> <effort> it:Zcash_Tech/Viewing_Keys.md`), extrapolate ×10.8 for the 15-item set, ask before the full run; the probe page counts toward the arm.
- Always send `max_tokens` (model's catalogue maxOutputLength, cap 65,536): NEAR's Claude route defaults to 4,096 and returns EMPTY content at the cap.
- NEAR Claude rejects `reasoning_effort`; use `thinking: {type: disabled}` + `output_config: {effort: low}`. Claude 5.x bills 13-33k hidden thinking tokens per page by default.
- Many OpenAI/GPT-5+ models reject `temperature`: the shim drops it on that 400.
- A small output cap + reasoning = no text: qwen3.6-35b (8,192), kimi-k2.6 (8,192), gpt-5-nano default (16,384), glm-5.3 default (ran to 65k). Run their low/none effort instead.
- Pin the content base (51828f205 = the Oct arms' real base) AND the tooling (`tooling-1018/` snapshot) so new arms compare with old ones; score with `score_v2.sh`, which passes the pinned base to score.mjs/check-numbers/audit (upstream/main has moved).
- Too many arms for one judge file: groups of ≤10 + anchors (terra, gpt6sol) in every group, anchor-offset adjustment (`build_judge_v2.py`, `aggregate.py`). gpt-6-sol judge via NEAR costs ~$0.08 per 120 KB file.
- Killing hermes-route arms: never `pkill -f "hermes -z ..."` from the shell (it matched and killed the calling shell); kill the arm process tree by PID. The cost-estimate step 1 above therefore only measures review/agent sessions; for translations, use the trial's usage logs.
- Find catalogue prices for a model NEAR lacks (e.g. terra at OpenAI) from a pricing aggregator page, and state the date checked: GPT tier prices changed several times in 2026.

## Trial mechanics (comparability and automation)

- Pin the base commit and the tooling snapshot. `upstream/main` drifts, so scoring "vs upstream/main" weeks later invents gate failures the arm never caused: make `score.mjs` read `SCORE_BASE`/`SCORE_SYNC` from env and score every arm (old and new) against the same base commit the old arms ran on. If the tooling itself gained gates since, run the new gates as an EXTRA column on the old outputs instead of re-translating.
- The 2026-10-18 arms actually sit on 51828f205 (the README says 08461e85e; the test pages are identical in both). Pin new arms and scoring to 51828f205, with tooling snapshot `tooling-1018` = zcashinside-strategy 579a01b.
- To stop running arms, kill by PID from `ps` and include the children (the driver loop starts the next page when only the child dies). Never `pkill -f` a pattern that also appears in your own command line: it kills the tool's own shell.
- Worktrees are resumable: skip (page, locale) pairs whose log row is rc 0 or 1; mark shim/HTTP failures rc 3 so a rerun retries them, but genuine gate rejections (rc 1) stay. `git worktree add` is not safe in parallel — create all worktrees serially, then run the arms in parallel.
- Set a budget guard for any unattended multi-arm run: a loop that re-prices the shim usage logs every minute and writes a STOP file per arm at the cap; the shim checks the STOP file and refuses further calls, and an HTTP 402 writes the same STOP file itself.
- With many arms (more than ~8), one judge file per (page, locale) is too big: split the candidates into balanced groups of ~6 and put two fixed ANCHOR arms (the current engine and a known-strong arm) in every group. The anchors let aggregation subtract each group's leniency, so group scores are comparable. Shuffle letters with a fixed seed and keep the mapping private.
- The GPT-family judge can run through the provider API with the judge file inlined in the message (no file tools on an API call); the Claude judge reads the file itself via hermes. If the judge model is also a trial arm, note the self-preference risk and weight the other judge's ranking higher.
- Claude-model arms via `hermes -z --provider anthropic` burn the Anthropic plan's credit window; probe it with a one-line call first, and if the window empties mid-run, stop the arms (their partial log rows must not count as gate failures) and schedule a resume after the reset — the resumable driver above picks up where they stopped.
