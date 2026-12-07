# Local-model translation path (LM Studio)

## Brog reviewers via NEAR AI (2026-11-29)
- codex CLI is no longer installed. Brog reviews run through the NEAR AI OpenAI-compatible endpoint (`https://cloud-api.near.ai/v1`, key `NEARAI_API_KEY` in `~/.hermes/.env`).
- Configured in `~/.config/brog/config.toml`: `api-opus` = anthropic/claude-opus-5-5 (critical pieces; replaces Fable), `api-sol` = openai/gpt-5.6-sol (everyday). Chain: `backends = ["api-opus", "api-sol", "claude"]`.
- gpt-5.6 models reject non-default temperature: `[api_sol]` sets `temperature = false`; `backends.py` omits the field when None/false.
- Manual run: `source ~/.hermes/.env; export NEARAI_API_KEY PYTHONPATH=$HOME/brog; ~/brog/bin/brog review`. Nearai gpt-5.6 variants on the endpoint: luna and sol (no terra).

Used for big one-off jobs that should not spend codex quota (it did the initial 218-page Indonesian corpus); routine windows, Indonesian included, go through codex. Tooling: `gapfill_lms.py` (chunked, sentinel-masked via `mask_spans.py`), `engines/llm-diff.mjs`, `dict_translate.py`; sync flag `--llm-engine lmstudio --engines llm`.

## Choosing a model
- Research models that fit the hardware first, then test on 2 real pages through the real sync path (not a toy prompt), scoring with GT back-translation chrF++ against a GT forward baseline, plus all gates. Gemma 4 26B-A4B won for Indonesian (beat GT on both pages, ~10 GB VRAM with CPU offload); Gemma 4 12B is the 2x faster fallback; Qwen3-14B broke structure.
- Load with `lms load <model> --context-length 8192 --parallel 1 -y`; free memory afterwards with `lms unload --all`.

## GPU / LM Studio contention (12 GB card)
- Gianni's NanoRAG (`~/rag`) uses the same LM Studio (Gemma and qwen3.5-9b) plus ~1-3 GB VRAM of its own: its requests swap or reload models mid-run, and a CUDA out-of-memory mid-page crashes Gemma (the translator then logs `HTTP Error 400`). Before a Gemma run, check `nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv` and `lms ps`, and ask Gianni whether the card is free; Gemma 26B with `--parallel 1` needs ~9.5 GB and runs at full speed only when it fits whole on the card.
- When he says "free it": `systemctl --user stop rag-nut-api.service rag-nut-webui.service` (the RAG API and console), `kill -9` the Hermes `llama-server` holding VRAM (identify it with `ps -o pid,args`), and `lms load` in the same command so it cannot respawn first. The Hermes router `llama-server` with `--models-autoload` and no VRAM can stay. After the run: `lms unload --all`, then `systemctl --user start rag-nut-api.service rag-nut-webui.service`, and say both in the report.
- A partial `--gpu 0.4` load fits beside other GPU users but OOMs mid-run and is several times slower: use it only for a tiny job, else free the card.
- LM Studio's runtime must be the CUDA build (`lms runtime ls`, `lms runtime select llama.cpp-linux-x86_64-nvidia-cuda-avx2@<ver>`); the plain `avx2` runtime is CPU-only and makes a page take 30+ min with the GPU idle.
- After a crash LM Studio retries loading the model with default settings, which fail on a busy card: unload and reload explicitly with the known-good flags.
- Never kill processes by the name `llama-server`: LM Studio's own backend has that name too. The Hermes local-model `llama-server` (`~/.hermes/tools/llamacpp-*`) ignores SIGTERM and respawns: when Gianni OKs freeing the card, `kill -9 <pid>` after `ps -o args`, then `lms load` immediately, before it comes back. Never `pkill -f` a pattern that also appears in your own command line (it kills your shell).
- Before giving up on the GPU, offer Gianni the choices: stop the competing service, the smaller Gemma 12B, or codex for that page; he decides.

## Settings that matter
- Send `reasoning_effort: "none"` (env `LMS_REASONING_EFFORT`): thinking models otherwise spend hundreds of tokens per sentence, and `chat_template_kwargs.enable_thinking=false` returns EMPTY content, which can write empty pages.
- Raise temperature on each retry (`0.2 + 0.25*attempt`): same-temperature retries replay the same sentinel mistake.
- Let placeholders move to the target word order (prompt line), or the model forces English order.
- Skip fragments with no letters outside placeholders (image lines, bare links): sent a lone sentinel, the model answers "Please provide the Markdown fragment" and loses it on every retry.
- Restore a sentinel dropped from the very start or end of a fragment (e.g. the `[` of a line-wide link) at the same edge; anything missing mid-fragment or duplicated must still fail.
- Put each block's source leading/trailing whitespace back around the stripped model output: a lost newline before a fence glues ```` ``` ```` to the sentence and the code block vanishes (indented fences lose indentation the same way).
- Check each block's shape after unmask (`block_check.py`: structure lines = headings/list items/quotes/table rows in order, numbers with separators normalised, HTML tags, data URIs, new "full stop + lowercase" breaks) and retry only that block, then line mode, then sentence split as last resort. Page-level gates can only discard the whole page, and reruns reproduce the same defect. Allow plain paragraph lines to re-wrap; only structural lines must match.
- Accept a protected name the model wrote out literally instead of its sentinel (word-like spans only, never link parts like `](url)`): dense pages otherwise fail mask-lost on every retry.
- Mend only unambiguous placeholder slips before the intact check (`token_repair`): drop stray half-delimiters (`⟦Q2⟧word⟧`); map exactly one unknown index to exactly one lost index (renumbered `⟦Q13⟧`); turn bare `Q3]` / half-open `⟦Q3]` into the placeholder when that id is missing and drop it when the id is already present; when restoring a NAME glued to a letter, add a space (else `perintahZallet` fails the term check). Anything else → retry.
- Mask a protected name together with its number (`ZIP 316`, `NU 6.1`) as one span: alone, the number gets dropped.
- Put a one-line block's Markdown marker (`1. `, `- `, `### `, `> `) back by code and translate only the rest: in line mode the model drops lone markers on every retry.
- Never send blocks that are only HTML tags/attributes (base64 `<img>` logos): the model "fixes" the data. Strip tags before the has-letters check.
- On retry, append why the last answer was rejected (sentence break, lost marker, number, HTML, placeholder) to the system prompt: identical retries otherwise repeat the defect even with the temperature ramp. A fragment with no placeholders gets no placeholder instructions, or the model invents `⟦Q0⟧` for unmasked words.
- `block_check.py` must also treat thematic breaks (`----`) as structure lines and fail when a one-paragraph block comes back with a blank line inside: both passed every page gate and only the audit caught them.
- Sentence-boundary gate exemptions: the locale glossary's `style.abbreviations_with_full_stop` ("dll."), words the English itself starts a sentence with in lowercase (`zcashd`), `t-`/`z-`/`u-` prefixes, and mixed-case names starting lowercase (`gRPC`, `zkSNARK`). Replace inline code with a symbol, not nothing, before scanning (removed code fakes "tersendiri. dan"). A lowercase start the English never has ("kamu. keyring", "suplai. turnstile") is a real defect. `sentence_boundary.py` mirrors `sentence-boundary.mjs`; change both and run the conformance test.
- Test local-model changes without a GPU: monkeypatch `gapfill_lms.call` with a scripted fake model (`gapfill_structure_test.py`); an identity model must reproduce every English page byte for byte. Mutation-check each fix.
- Kept-English glossary terms written lowercase stay lowercase at sentence start and trip the sentence-boundary gate: add a prompt line requiring a capital at the start of every sentence.
- Prompt heads are generated per page from the worktree's glossary (cached per locale+page for the run), so a glossary edit in the worktree applies to pages not yet rendered in a running window. There is no file fallback: a missing glossary fails the unit.

## Running
- A full locale (218 pages) takes ~9-10 h on Gemma 26B; hard pages ~3 min each. Run as a background process with `persist_on_release`, never a foreground command with an inner `timeout` shorter than the job (terminal calls die at ~7 min).
- Rerun only specific pages with `--include-missing --pages <comma list>` on a fresh branch off upstream/main (so the worktree has `translation/glossary/`). Remaining-page list = English pages present in another full locale (`translations/it/site`) but absent from `translations/<loc>/site`.
- Expect ~20% gate failures on the first pass; do retry passes after fixing the cause, not blind reruns. Dry-run first to confirm the retry plans exactly the failed pages.
- Fix-and-rerun loop ("loop until all pages are translated"): run with `GAPFILL_DEBUG=<log>.jsonl` (dumps page, reason, source, masked text and the model's last answer per failed block) → classify the reasons → fix in a separate tooling worktree (`git worktree add ~/zis-loop -b <branch> origin/main`, run `sync.mjs` from there so the main checkout and a running window are untouched) → add a fake-model test per fix → rerun ONLY the failed pages. Each sync run commits its own branch stacked on the previous one; the last branch is the PR head.
- Before trusting a repair, replay the logged model answer through the current code (monkeypatched `call` returning it). A repair that passes your synthetic test can miss the real token shape (e.g. `⟦Q3]` vs `Q3]`); for the real raw answers, spy on `gapfill_lms.call` in a scratch copy of the page.
- Audit pages that PASSED too: gates miss lost dividers and split paragraphs. Retranslate an already-committed page by running `gapfill_lms.py <loc> <worktree> <page>` directly (sync sees it as up to date and plans nothing), then audit and commit.
- Fix single leftover model slips by hand (link text split from its link, `` `cmd`word `` glued), using the locale's `menu-titles/<loc>.json` for page-title link text; list the hand fixes in the PR body.
- An hourly watchdog cron (script-only, silent while healthy, one message on stall >30 min / stop / finish) keeps Gianni posted overnight; remove it when the run ends.

## UI dictionary (`dict_translate.py`)
- Clone `en.json` shape, keep lists as lists (a list written back as a string broke the website build once), send JSON-array batches, check `{placeholders}` and protected terms per value, retry singly, fall back to English and list fallbacks, assert identical shape at the end.
- Keep whole values that are `MENU_BRANDS` or protected terms in English without asking the model.
- Try a 2-section trial first; then review for glossary violations, untranslated kept terms and non-words before handing it to the reviewer.
