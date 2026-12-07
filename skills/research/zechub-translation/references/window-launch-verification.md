# Verify a translation window before reporting it live

- Scope Arabic holds by exact page, never by locale. A held Arabic BTCPay page does not exclude Arabic exchange updates or missing guides; inspect each manifest entry and include other eligible ar pairs in the window.
- Preflight with the supported `--dry-run --report-json <path>` flags. `--pages` takes a comma-separated list, not separate positional page names. Pass `--include-missing` explicitly for new pages.
- Validate the selected provider in the actual codex process/session metadata. `--model` alone does not select NEAR. Put the NEAR wrapper directory first in PATH and pass the matching model for honest manifest provenance; a hardcoded Luna wrapper overrides any Sol model argument.
- Refuse an existing shard worktree rather than ignoring `git worktree add` failures. Reused old worktrees can silently translate an old base. Assert each shard HEAD equals the captured run base before invoking sync.
- Fold only changed translated files and manifest entries differing from the immutable run-base manifest. Never union whole shard manifests: a later shard's inherited entry overwrites an earlier shard's fresh entry.
- Preserve shard commits/worktrees when a gate fails; do not remove the only recoverable outputs automatically.
- Inspect `translation/menu-titles/<locale>.json`, not nonexistent `translation/menu-titles.json`. An unchanged generator diff before a new page is translated does not prove no menu work is needed: localized titles appear after translated headings exist.
- A detached driver only performs steps actually coded into it. Do not promise automatic PR creation or merge when it only translates and gates. Verify the remote head after PR creation, and read back merged state after merging.
- Treat a successful worker process exit separately from its summary: sync can exit zero with failed units. Review the report and full gate before publishing.
