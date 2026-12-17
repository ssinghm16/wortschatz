// Compare conj.js with the verb tables of Wiktionary.
// Usage: node tools/test_conj.mjs kaikki.org-dictionary-German.jsonl.gz dict.json [verb,verb]
import fs from 'fs'; import zlib from 'zlib'; import readline from 'readline'; import vm from 'vm'; import path from 'path'; import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url)), ctx = {}; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(here, 'conj.js'), 'utf8') + '\nthis.conj = conj;', ctx);
const [gz, dict, some] = process.argv.slice(2), W = new Map();
for (const e of JSON.parse(fs.readFileSync(dict, 'utf8')).words) if (e[1] === 'v' && e[6]) { const [a, b, c] = e[6].split('|'); W.set(e[0], [a, b, c]); }
const want = some && !some.startsWith('@') ? new Set(some.split(',')) : null;
const real = new Map(), P = ['first-person', 'second-person', 'third-person'];
for await (const l of readline.createInterface({ input: fs.createReadStream(gz).pipe(zlib.createGunzip()) })) {
  if (!/"pos": ?"verb"/.test(l)) continue;
  const j = JSON.parse(l); if (j.pos !== 'verb' || (j.lang_code && j.lang_code !== 'de') || !W.has(j.word)) continue;
  const r = real.get(j.word) || { pres: [], past: [], imp: [] };
  for (const f of j.forms || []) {
    const t = new Set(f.tags || []); if (t.has('subjunctive') || t.has('subjunctive-i') || t.has('multiword-construction') || t.has('subordinate-clause') || t.has('obsolete') || t.has('archaic') || t.has('nonstandard') || !f.form) continue;
    const p = P.findIndex(x => t.has(x)), n = t.has('plural') ? 3 : t.has('singular') ? 0 : -1; if (p < 0 || n < 0) continue;
    if (t.has('imperative')) (r.imp[n ? 1 : 0] ||= new Set()).add(f.form); else if (t.has('present')) (r.pres[p + n] ||= new Set()).add(f.form); else if (t.has('preterite')) (r.past[p + n] ||= new Set()).add(f.form);
  }
  if (r.pres.length) real.set(j.word, r);
}
let ok = 0, bad = 0, none = 0; const list = [];
for (const [word, r] of real) {
  if (want && !want.has(word)) continue;
  const m = W.get(word), c = ctx.conj(word, ...m); if (!c) { none++; list.push(word + ': no table'); continue; }
  const errs = [], clean = x => x.replace(/[!]/g, '').replace(/\s+/g, ' ').trim(), plain = x => x.replace(/\b(mich|dich|sich|uns|euch)\b/g, '').replace(/\s+/g, ' ').trim();
  for (const k of ['pres', 'past']) for (let i = 0; i < 6; i++) { const s = r[k][i]; if (s && ![...s].some(x => clean(x) === plain(c[k][i]) || plain(clean(x)) === plain(c[k][i]))) errs.push(`${k}${i} ${c[k][i]} (${[...s].join('/')})`); }
  if (c.imp) for (const i of [0, 1]) { const s = r.imp[i]; if (s && ![...s].some(x => plain(clean(x)) === plain(c.imp[i]))) errs.push(`imp${i} ${c.imp[i]} (${[...s].join('/')})`); }
  if (errs.length) { bad++; list.push(word + ': ' + errs.slice(0, 4).join(', ')); } else ok++;
}
console.log(`verbs with a Wiktionary table: ${ok + bad + none}, all forms right: ${ok}, with a difference: ${bad}, no table made: ${none}`);
fs.writeFileSync(path.join(process.env.TEMP || '.', 'conj-diff.txt'), list.join('\n')); console.log(list.slice(0, 70).join('\n'));
