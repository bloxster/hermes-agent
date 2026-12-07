# Arabic publication — 2026-11-19

MERGED with Gianni's explicit authorization on 2026-11-19; merge commits only, no force or auto-merge. Content #2800 merged before dependent #2801; #2801 updated after #2800 and all six jobs passed on each refreshed head. Website five Actions jobs passed; only the documented Vercel deployment-authorization status was ignored.

| PR | Final head | Verified two-parent merge commit |
|---|---|---|
| https://github.com/ZecHub/zechub/pull/2800 | 8393f1c1fb0f888d8cfb51259d9869e6ac920992 | e11bff3a483774d6949b821360230553135664ff |
| https://github.com/ZecHub/zechub/pull/2801 | 1e0bef6f2662f0200d104fa3f1d3e46f6b314f1b | 3847aaba2a79818c84b70d21982961e6930cd964 |
| https://github.com/ZecHub/zechub-wiki/pull/1229 | b851dd764cb80950d37fea2865d73f1cfaff73a5 | 1c061233bc80dfaccd6a7afc690c6cfaf7689988 |

Website update-branch returned HTTP 422 `There are no new commits on the base branch.` Exact head remained unchanged, so the successful isolated production build of that head remained valid; no rebuild needed. #1229 merged at 16:33:09Z, #2800 at 16:34:29Z, #2801 at 16:35:57Z. All merged states and commit parent counts read back via API.

After all imports merged, approved thank-you posted exactly once and exact body read back: https://github.com/ZecHub/zechub/pull/2664#issuecomment-7015443687 . #2664 then closed as superseded; API readback verifies CLOSED, merged=false, merged_at=null. No bounty-payment claim or bounty action. Comment readback saved in ~/.hermes/cache/scratch/ar-reviewer-closure-comment.json; content merge logs ar-merge-{2800,2801}.log.

Historical publication snapshot (heads/worktrees below are pre-update):

| PR | Head | Worktree / branch |
|---|---|---|
| https://github.com/ZecHub/zechub/pull/2800 | 5afce78cbcb850b9a58646851852e34403019738 | ~/zechub-ar-publish / i18n/ar-glossary-reviewed |
| https://github.com/ZecHub/zechub/pull/2801 | f908cdcaae02873d1ac1338447317e0d47087d3c | ~/zechub-ar-pages-publish / i18n/ar-pages-reviewed |
| https://github.com/ZecHub/zechub-wiki/pull/1229 | b851dd764cb80950d37fea2865d73f1cfaff73a5 | ~/zechub-wiki-ar-publish / i18n/ar-menus-reviewed |

Bases: content d0a25f844, website 572b371b8. Normal pushes with Brog hooks verified via ls-remote. Full paginated PR files, bodies, heads, open/unmerged/no-auto-merge state verified by readback. Six passing CI jobs per content PR. Website Actions still running at last read; Vercel fails because deployment authorization is required. Local fresh real-node_modules yarn production build succeeds (1363 static pages); absent OWNER/REPO caused content-fetch/sitemap fallback warnings.

Latest #2664 reply issuecomment-6876094358 overrides the earlier English-faucet suggestion. Term صنبور; plural menus صنابير; fixed in scripts, glossary, style, final kits, dictionary and seven pages contextually, preserving links/code/brands and literal Faucet Wallet. At publication time native review #2664 remained OPEN with no new reviewer-thread post. Superseded by the authorized thank-you and closed/unmerged readback recorded above.

Refresh carries 193 prepared regenerated pages and retains 43 newer upstream Arabic translations plus two newer added pages. All seven November 15 updates have newer main equivalents and were not rolled back. Total page PR: 195 Arabic pages / 201 files, including glossary import. Merge #2800 first only if later authorized; page PR targets main and includes the glossary dependency. Do NOT claim all original 236 pages / 195 alts were republished over newer main, or complete locale-wide glossary adoption. Some newer retained pages use older terminology.

Recovered original full-regeneration manifest from pre-rebase 4b549964; a77578100 had silently lost most manifest changes. Other locales and key order retained. Reproduction in ~/zechub-ar-repro compared all 201 files byte-for-byte, zero differences. Canonical glossary serialization, import reproducibility, faucet idempotence verified. 62 terms / 103 phrases / 171 reviewed menu rows: zero mismatches. Website ar.json only: 51 values, no added/deleted keys. Original ~/zechub-wiki-ar uncommitted next.config.mjs Tailscale change untouched and excluded.

Checks: 17 content commands pass on committed refreshed heads. Translation lib 317/317, glossary lib 123/123, extra gate suite 69/69. Structure: 195 audited, 0 new/worsened flags; 3 inherited stale-source findings (Crosslink_Protocol, Private_Information_Retrieval, Crosslink_Feature_Net). Numbers: 0 new blockers / 7 warnings / 22 inherited missing-number findings. Brand-drift passes (8 known candidates). Image-alt audit exits 0 but remains advisory. Dictionary keys clean; Arabic menu advisory warnings 58→57.

Scripts, drafts and readbacks under ~/zechub-translations/review-kits/ar-import/: fill.py, steward.py, rebuild.sh, prepare-pages.py, faucet_pass.py, check-final.py, run-gates.py, publish-provenance.json, published-{2800,2801,1229}.json, pr-*.md. Logs under ~/.hermes/cache/scratch/ar-*. Brog content reviews passed via Codex after Claude OAuth expired; website hook could not review stale-fork giant comparison, so exact one-file PR was checked manually. No cleanup/bounty approval performed.
