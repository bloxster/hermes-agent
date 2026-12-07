// Combine regen worker output onto the current worktree (branch from upstream/main).
// Usage: node combine.mjs <loc>
import fs from 'node:fs';
import path from 'node:path';
import { execSync } from 'node:child_process';
const LOC = process.argv[2];
const H = process.env.HOME;
const ss = JSON.parse(fs.readFileSync('translation/sync-state.json', 'utf8'));
const mainL = ss[LOC] || {};
const neu = {};
for (let i = 1; i <= 4; i++) {
  const wt = `${H}/zechub-${LOC}-regen-w${i}`;
  const ws = JSON.parse(fs.readFileSync(`${wt}/translation/sync-state.json`, 'utf8'));
  for (const [k, v] of Object.entries(ws)) if (k !== LOC && JSON.stringify(v) !== JSON.stringify(ss[k])) throw new Error(`w${i} differs in ${k}`);
  const list = fs.readFileSync(`${H}/zechub-translations/${LOC}-regen-w${i}.txt`, 'utf8').split('\n').filter(Boolean);
  for (const p of list) {
    const src = `${wt}/translations/${LOC}/site/${p}`;
    if (!fs.existsSync(src)) continue;
    fs.mkdirSync(path.dirname(`translations/${LOC}/site/${p}`), { recursive: true });
    fs.copyFileSync(src, `translations/${LOC}/site/${p}`);
    neu[p] = ws[LOC][p];
  }
}
let bump = 0;
for (const [p, v] of Object.entries(neu)) {
  const old = mainL[p];
  if (old && old.tool === v.tool) { v.tool += '+glossary-v3'; bump++; }
}
const out = {};
for (const k of Object.keys(mainL)) out[k] = neu[k] || mainL[k];
for (const k of Object.keys(neu)) if (!(k in out)) out[k] = neu[k];
ss[LOC] = out;
fs.writeFileSync('translation/sync-state.json', JSON.stringify(ss, null, 2) + '\n');
console.log('pages', Object.keys(neu).length, 'bumped', bump, `${LOC} entries`, Object.keys(out).length);
