# Automatic staleness maintenance

## Standing scope

Maintain ZecHub/zechub at zero **stale and missing** pairs for all curated languages except `ak` (Akan — no glossary yet, and GT is retired so it waits). Include `ar` and Arabic BTCPay: the user explicitly superseded the historical Arabic page hold by requiring zero across all other locales. Preserve applicable reviewed terminology while updating genuinely changed English instructions; do not protect an obsolete page from necessary updates forever.

Use NEAR `openai/gpt-6-luna` by default; Gianni may order burning the OpenAI codex credit instead (do it by stripping the wrapper's NEAR overrides to a plain `exec codex` — keep the NEAR-restore recipe in the wrapper header for the exhaustion flip-back). An agent may diagnose/repair quality failures but may not switch providers/models without approval. Never fake stamps, attest unverified noops, remove content, weaken gates or expand exclusions to manufacture zero. Fresh upstream detector JSON is authoritative; issue-board prose may lag merges.

## Local routine and scheduling

Runner under `/home/bloxster/zechub-translations/maintenance/maintain.py`; read its README before invocation. It must isolate run worktrees, lock against overlap, preserve failed artifacts and pending PR state, include missing pages and generated menu titles, run local checks plus all fixed-name CI checks, verify remote heads before merging, read back merge state and rescan actual upstream afterwards. Keep paths/config separate so the same entrypoint can later move into GitHub CI; do not install GitHub scheduled workflows without being asked.

Use the existing Hermes job named `zechub-staleness-maintenance`, scheduled every 12h with `catch_up=true`. List actual jobs before changing/claiming status. The gateway and PC must be running; catch-up is not a wake-from-off feature. Existing unrelated jobs remain untouched. No model pin was requested for the scheduling agent; translation provider/model is explicit in runner.

Silence no-change/clean runs (`[SILENT]`), report merged PRs or actionable failures. Do not send recurring reminder/status noise. A zero exit from sync is not proof all pairs succeeded: inspect its totals and rescan. Maximum two translation attempts per source pair per run, then inspect/repair or report blocked pairs with precise causes rather than blindly loop.

## Execution and recovery procedure

1. Read the runner README, acquire its persistent lock and inspect pending state before paid work. Fetch upstream and scan a fresh isolated worktree using `--scan-only` for an unpaid audit. Never reset an unrelated worktree or discard rejected outputs.
2. Invoke sync with the verified NEAR wrapper first on PATH and explicit `--include-missing --engines llm --llm-engine codex --model openai/gpt-6-luna --retry-failed`. Set per-locale `--engine-map <locale>=llm` where canonical routing otherwise omits selected locales. Generate menu titles after translated headings exist.
3. Inspect per-pair reports even when sync exits zero. After two failed attempts, diagnose retained outputs instead of a third blind retry. A passthrough increase may involve untranslated labels or identical vocabulary: identify the actual matched lines before diagnosing it as a false positive. Do not weaken gates without evidence.
4. Audit paths and manifests against the immutable base. Run the current CI-equivalent local checks from `.github/workflows/translation-validation.yml`; do not guess a workflow filename. Preserve failed gate/CI branches for repair and use actual `gh run view --log-failed` output for diagnosis.
5. Require all six fixed checks: `curation-check`, `protected-terms`, `hash-lib-tests`, `menu-titles-fresh`, `manifest-invariants`, `frontmatter-parity`. Treat missing names as pending. Save publication intent, verify exact fork/PR head, merge with `--match-head-commit`, then read back merged state and commit.
6. Fetch and rescan upstream after merging; programmatically count/deduplicate remaining pairs. This runner's exit code 2 means a verified partial merge with remaining findings, not a crash or completed convergence. Continue reasoned repair from the exact report.
7. Use `--accept-repaired-head` only for reviewed, committed and pushed repairs to the same pending branch; rerun scope audit and all gates before adopting the new head. Never create duplicate PRs to evade a failed one.

Parallel-shard windows fold badly: a shard's committed files and `sync-state.json` stamps can be missing from the fold even when shard logs say ok, and invariant gate then fails on "manifest entry for missing file". On gate fail, diff each shard worktree against the base (`git -C <wt>-shardN diff --name-only <base> HEAD`) and hand-fold anything the fold dropped, then re-run the invariant check before retrying the gate. Trust no "synced=N · ok" line that has no corresponding committed file.

Treat freshness stamps as claims, not facts: if the invariant checker reports "claims freshness but there is no translated file" or "manifest src changed but the translation file did not", REVERT the bogus stamp (restore the previous stamp from git history) rather than recording a verified-noop — a noop line is only for a translation verified genuinely already correct for the new English. A stamp whose file does not exist poisons every later gate.

A loop driver that finds its PR by `--author` can pick up an unrelated open PR under the same account and run merge-when-green on it. Identify the PR from the `gh pr create` output itself, and verify the PR's head branch equals the branch just pushed before merging; an empty-diff push means nothing is left — rescan, never merge by author match.

`menu-titles-fresh` drift after adding translated pages: run `gen-menu-titles.mjs` and commit BEFORE opening the PR, and regen again on any CI drift failure — regenerating is always the fix, never hand-editing the manifest.

Retranslation quality failures repeat per page (e.g. a gate that rejects label reordering on one page fails every attempt): after the second identical failure, repair the specific line by hand instead of relaunching shards; the retry loop will not converge on its own.

Recovered translation files from shard worktrees are suspect until aligned: sync's dry run prints `translation block count (N) does not match source (M); cannot align` for files whose text no longer matches the current English block structure. Delete such files (and their stamps) and retranslate full — hand-copying them into the fold just moves the failure to the detector, and stamps copied alongside them claim freshness for files that were never valid against the new English. Verify alignment with a `--dry-run` before committing any hand-fold.

Exercise unit tests with `python3 -m unittest -v test_maintain` from the maintenance directory, then run a real unpaid scan. Tests do not establish paid translation/publication works; verify those paths through actual execution and remote readback. For long scheduled runs, use a tracked durable background process with persistent logs and a completion consumer so backgrounding does not abandon failures.

## Publication hygiene

PR title exactly `i18n translation sync`; body only page/language/unit information. Never expose machine paths, providers/models or private setup in the PR. Keep PR payload confined to `translation/` and `translations/`, and explicitly exclude `translations/ak/`. Merge only the reviewed head after required checks are all present and green. Preserve pending failed PRs for repair instead of creating duplicates on the next interval.
