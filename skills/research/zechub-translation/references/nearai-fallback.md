# NEAR.AI fallback for codex quota exhaustion

Standing rule (user mandate): when the ChatGPT/codex quota runs out mid-window, switch to NEAR.AI inference — SAME model. Never pause the window waiting for quota reset.

## Governor wrapper pattern (proven)
Wrap `codex` in a PATH-forwarding shim so every call tries ChatGPT first and falls through to NEAR only on failure:
- Shim is a bash script named `codex` in a private bin dir (see the workspace, e.g. the `ha-gov-bin` dir used for the Hausa window), prepended to PATH before the nvm bin dir. Logic: strip any `-m` pairs from args, run real codex with output captured to a temp file; on nonzero exit matching a quota/usage-limit/model error, source the Hermes env file (the NEAR key lives there, never inline it), re-run with `CODEX_HOME` pointed at the NEAR codex profile, `-m openai/<model>`, `-c model_provider=nearai`; else cat the captured output. Log each fallback line to a governor log.
- CRITICAL stdin passthrough: sync.mjs feeds the prompt on STDIN (execFile + stdin write). A shim that runs the engine with stdin redirected from /dev/null breaks EVERY call — codex exits 1 instantly on EOF stdin and the whole pass FAILs in seconds with synced=0. The shim must buffer stdin to a temp file first and feed both legs (primary and fallback) from that buffer.
- NEAR model naming takes the provider prefix: `-m openai/<model> -c model_provider=nearai`; the bare id is for ChatGPT codex.
- Verify BOTH legs before trusting the shim: one direct ChatGPT call and one NEAR-profile call, each a trivial `"Reply OK"`.

## Swapping a RUNNING window over
systemctl --user stop the unit; patch the driver's PATH export to put the shim bin first; truncate the old log; relaunch with systemd-run + systemd-inhibit. Already-synced pages skip automatically on resume. Driver gating bug to avoid: gate "engine down" on the EXIT CODE of the pass that just ran (capture `$?` into a per-pass line), NOT on grepping the whole log — old passes' lines re-fire the guard and abort a healthy run.
