// Variables used by Scriptable.
// These must be at the very top of the file. Do not edit.
// icon-color: deep-blue; icon-glyph: book-open;

// Mein Wortschatz — home-screen and lock-screen widget for the free Scriptable app (iPhone / iPad).
//
// What it shows: words due for review today, new words left for today, your streak, today's
// reviews, and a "word of the day" from your own list (medium and large widgets also list the
// next words due).
//
// Where the numbers come from (pick one when you run this script inside Scriptable):
//   1. Sync: the private GitHub Gist that the app's "Sync between your devices" writes. The
//      widget reads it with your own GitHub token, stored in Scriptable's Keychain on this
//      device only. Updates whenever iOS refreshes the widget and the phone is online.
//   2. Snapshot file: in the app, Settings -> Your data -> "Widget snapshot (.json)" saves a small
//      file; save it to iCloud Drive -> Scriptable. Works offline; it shows the state at the time you saved it,
//      except that due counts move on with the clock.
//
// Limits (iOS, not this script): iOS decides when a widget refreshes (often every 15-60 min,
// sometimes less often), so the numbers can be behind. Scriptable cannot read the app's own
// storage. Tapping the widget opens the app's web address; iOS may open it in Safari instead of
// the Home Screen app.
//
// Licence: same as the app (MIT). No data leaves your phone except the request to GitHub.

// Your copy of the app. If you host it somewhere else, change this address (keep the / at the end).
const APP_URL = 'https://ssinghm16.github.io/wortschatz/';
const GIST_DESC = 'Mein Wortschatz sync (made by the app; do not edit)';
const SNAPSHOT_NAME = 'wortschatz-widget.json';
const CACHE_NAME = 'wortschatz-widget-cache.json';
const KC_TOKEN = 'wortschatz.github.token';
const KC_GIST = 'wortschatz.github.gist';
const KC_SOURCE = 'wortschatz.source'; // 'gist' | 'file'
const STALE_MS = 6 * 3600 * 1000; // older than this: say so on the widget
const DAY = 86400000;

// ---------- colours (match the app; light / dark follow the phone)
const C = {
  bg: Color.dynamic(new Color('#ffffff'), new Color('#15171b')),
  pan: Color.dynamic(new Color('#f3f4f7'), new Color('#1f242d')),
  ink: Color.dynamic(new Color('#15171b'), new Color('#eef0f3')),
  mut: Color.dynamic(new Color('#596070'), new Color('#a3abb8')),
  der: Color.dynamic(new Color('#1b5bd0'), new Color('#86aeff')),
  die: Color.dynamic(new Color('#cf2637'), new Color('#ff8e98')),
  das: Color.dynamic(new Color('#0b8a50'), new Color('#5ad79b')),
  yel: new Color('#ffcc00'),
  warn: Color.dynamic(new Color('#b25e00'), new Color('#ffb35a')),
};
const artColor = a => a === 'der' ? C.der : a === 'die' ? C.die : a === 'das' ? C.das : C.ink;

// ---------- dates (same rules as the app: a day starts at local midnight)
const pad = n => String(n).padStart(2, '0');
const dayKey = (d = new Date()) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const startOfDay = (t = Date.now()) => { const d = new Date(t); d.setHours(0, 0, 0, 0); return d.getTime(); };
const endOfToday = () => { const d = new Date(startOfDay()); d.setDate(d.getDate() + 1); return d.getTime() - 1; };
const hashStr = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
const timeText = t => { const f = new DateFormatter(); f.useNoDateStyle(); f.useShortTimeStyle(); const d = new Date(t); return startOfDay(t) === startOfDay() ? f.string(d) : (f.useShortDateStyle(), f.string(d)); };

// ---------- storage
const local = FileManager.local();
const cachePath = local.joinPath(local.documentsDirectory(), CACHE_NAME);
function readCache() { try { return local.fileExists(cachePath) ? JSON.parse(local.readString(cachePath)) : null; } catch (e) { return null; } }
function writeCache(model) { try { local.writeString(cachePath, JSON.stringify({ at: Date.now(), model })); } catch (e) {} }
const kcGet = k => Keychain.contains(k) ? Keychain.get(k) : '';
const kcSet = (k, v) => { if (v) Keychain.set(k, v); else if (Keychain.contains(k)) Keychain.remove(k); };

// ---------- one shape for both sources: { words: [{w, a, e, lv, due, last, s, ex}], prof: {days, newPerDay, newDay}, made }
const clean = (v, n) => typeof v === 'string' ? v.slice(0, n) : '';
function fromWordMap(map) {
  const out = [];
  for (const [id, x] of Object.entries(map || {})) {
    if (!x || id === '__example' || typeof x.word !== 'string') continue;
    const srs = x.srs || {};
    const exs = x.examples && typeof x.examples === 'object' ? Object.values(x.examples).filter(e => e && e.de) : [];
    out.push({ id: clean(id, 120), w: clean(x.word, 80), a: clean(x.article, 3), e: clean(x.english, 120), lv: clean(x.level, 3),
      due: Number(srs.due) || 0, last: Number(srs.last) || 0, s: Number(srs.v === 5 ? srs.s : srs.ivl) || 0,
      ex: exs.length ? clean(exs[0].de, 140) : '' });
  }
  return out;
}
function fromSnapshot(j) {
  if (!j || j.app !== 'Mein Wortschatz' || j.kind !== 'widget-snapshot') throw new Error('That file is not a Mein Wortschatz widget snapshot.');
  if (Number(j.v) > 1) throw new Error('This snapshot comes from a newer app version. Update this widget script.');
  const words = (Array.isArray(j.items) ? j.items : []).filter(r => Array.isArray(r) && typeof r[0] === 'string').map(r => ({
    w: clean(r[0], 80), a: clean(r[1], 3), e: clean(r[2], 120), due: Number(r[3]) || 0, last: Number(r[4]) || 0, s: Number(r[5]) || 0, lv: clean(r[6], 3), ex: clean(r[7], 140), id: clean(r[8], 120) }));
  return { words, prof: j.prof || {}, made: Date.parse(j.made) || 0 };
}

// ---------- GitHub
async function gh(path, token) {
  const r = new Request('https://api.github.com' + path);
  r.headers = { Accept: 'application/vnd.github+json', Authorization: 'Bearer ' + token, 'X-GitHub-Api-Version': '2022-11-28' };
  r.timeoutInterval = 20;
  const body = await r.loadString();
  const st = r.response && r.response.statusCode;
  if (st === 401) throw new Error('GitHub did not accept the token. Run the script in Scriptable to paste a new one.');
  if (st === 404) throw new Error('The sync file was not found. Run the script in Scriptable to connect again.');
  if (st === 403 || st === 429) throw new Error('GitHub asked to slow down. The widget tries again later.');
  if (!st || st >= 400) throw new Error('GitHub answered ' + st + '.');
  return JSON.parse(body);
}
async function findGist(token) {
  for (let page = 1; page <= 3; page++) {
    const list = await gh(`/gists?per_page=100&page=${page}`, token);
    const g = (list || []).find(x => x.description === GIST_DESC && x.files && x.files['mw-meta.json']);
    if (g) return g.id;
    if (!list || list.length < 100) break;
  }
  throw new Error('No Mein Wortschatz sync file in this GitHub account. Turn on sync in the app first.');
}
async function loadGist() {
  const token = kcGet(KC_TOKEN);
  if (!token) throw new Error('Not connected. Run the script in Scriptable to connect.');
  let id = kcGet(KC_GIST);
  if (!id) { id = await findGist(token); kcSet(KC_GIST, id); }
  const g = await gh('/gists/' + id, token);
  const words = {}; let prof = {};
  for (const [name, f] of Object.entries(g.files || {})) {
    if (!/^mw-(words-\d+|profile)\.json$/.test(name)) continue;
    let t = f.content;
    if (f.truncated || t == null) { const r = new Request(f.raw_url); r.timeoutInterval = 20; t = await r.loadString(); }
    let d; try { d = JSON.parse(t); } catch (e) { continue; }
    if (name === 'mw-profile.json') prof = d || {}; else Object.assign(words, d || {});
  }
  return { words: fromWordMap(words), prof, made: Date.now() };
}

// ---------- snapshot file in iCloud Drive -> Scriptable (or on this device)
async function loadFile() {
  const ic = (() => { try { return FileManager.iCloud(); } catch (e) { return null; } })();
  const places = [];
  if (ic) places.push([ic, ic.joinPath(ic.documentsDirectory(), SNAPSHOT_NAME)]);
  places.push([local, local.joinPath(local.documentsDirectory(), SNAPSHOT_NAME)]);
  for (const [fm, p] of places) {
    if (!fm.fileExists(p)) continue;
    if (fm === ic && !fm.isFileDownloaded(p)) await fm.downloadFileFromiCloud(p);
    return fromSnapshot(JSON.parse(fm.readString(p)));
  }
  throw new Error('No snapshot file yet. In the app: Settings → Your data → Widget snapshot (.json), then save it to iCloud Drive → Scriptable.');
}

// ---------- the numbers (same rules as the app)
function stats(model) {
  const now = Date.now(), eot = endOfToday(), today = dayKey(), p = model.prof || {};
  const words = model.words || [];
  const learned = words.filter(x => x.last);
  const due = learned.filter(x => x.due <= eot).sort((a, b) => a.due - b.due);
  const fresh = words.filter(x => !x.last);
  const doneNew = p.newDay && p.newDay.date === today ? Number(p.newDay.count) || 0 : 0;
  const newPerDay = Number(p.newPerDay); const perDay = Number.isFinite(newPerDay) ? newPerDay : 10;
  const newLeft = Math.min(fresh.length, Math.max(0, perDay - doneNew));
  const days = p.days || {};
  let d = new Date(), streak = 0;
  if (!days[dayKey(d)]) d.setDate(d.getDate() - 1);
  while (days[dayKey(d)]) { streak++; d.setDate(d.getDate() - 1); }
  const pool = words.filter(x => x.e);
  const wotd = pool.length ? pool[hashStr(today) % pool.length] : null;
  return { total: words.length, known: learned.filter(x => x.s >= 21).length, due: due.length, next: due.slice(0, 6), newLeft,
    streak, today: Number(days[today]) || 0, wotd, made: model.made || now };
}

// ---------- drawing
const fam = () => config.widgetFamily || 'medium';
function text(stack, s, size, color, opts = {}) {
  const t = stack.addText(s);
  t.font = opts.bold ? Font.boldSystemFont(size) : opts.semi ? Font.semiboldSystemFont(size) : Font.systemFont(size);
  t.textColor = color; if (opts.lines) t.lineLimit = opts.lines; t.minimumScaleFactor = opts.scale || 0.7;
  return t;
}
function wordLine(stack, x, size) {
  const row = stack.addStack(); row.layoutHorizontally(); row.centerAlignContent();
  if (x.a) { text(row, x.a + ' ', size, artColor(x.a), { semi: true, lines: 1 }); }
  text(row, x.w, size, x.a ? artColor(x.a) : C.ink, { bold: true, lines: 1 });
  return row;
}
function staleNote(stack, st, from) {
  const old = Date.now() - st.made > STALE_MS;
  if (!from.cached && !old) return;
  const why = from.cached ? `Offline copy · ${timeText(st.made)}` : `As of ${timeText(st.made)}`;
  text(stack, why, 10, C.warn, { lines: 1 });
}
const reviewUrl = st => APP_URL + (st.due || st.newLeft ? '#review/start' : '#words');
// a saved word opens its own card; older snapshots without ids look the word up instead
const wordUrl = x => APP_URL + (x.id ? '#word/' + encodeURIComponent(x.id) : '#lookup/' + encodeURIComponent(x.w));

function statBlock(stack, n, label, color) {
  const s = stack.addStack(); s.layoutVertically();
  text(s, String(n), 26, color, { bold: true, lines: 1 });
  text(s, label, 11, C.mut, { lines: 1 });
}

function build(st, from, err) {
  const w = new ListWidget();
  w.backgroundColor = C.bg;
  w.refreshAfterDate = new Date(Date.now() + 30 * 60000);
  const f = fam();

  if (!st) { // nothing ever loaded
    w.setPadding(12, 12, 12, 12);
    text(w, 'Mein Wortschatz', 13, C.ink, { bold: true });
    w.addSpacer(4);
    text(w, err ? `No words to show yet. ${err}` : 'Run this script in Scriptable to set it up.', 11, C.mut, { lines: 6 });
    w.url = APP_URL;
    return w;
  }
  w.url = reviewUrl(st);

  if (f === 'accessoryInline') { text(w, st.due ? `${st.due} due · ${st.newLeft} new` : `Streak ${st.streak} · nothing due`, 12, C.ink); return w; }
  if (f === 'accessoryCircular') {
    w.addSpacer();
    const s = w.addStack(); s.layoutVertically(); s.centerAlignContent();
    const a = s.addStack(); a.addSpacer(); text(a, String(st.due), 20, Color.white(), { bold: true, lines: 1 }); a.addSpacer();
    const b = s.addStack(); b.addSpacer(); text(b, 'due', 10, Color.white(), { lines: 1 }); b.addSpacer();
    w.addSpacer();
    return w;
  }
  if (f === 'accessoryRectangular') {
    text(w, 'Wortschatz', 12, Color.white(), { bold: true, lines: 1 });
    text(w, `${st.due} due · ${st.newLeft} new · ${st.streak} d`, 12, Color.white(), { lines: 1 });
    if (st.wotd) text(w, `${st.wotd.a ? st.wotd.a + ' ' : ''}${st.wotd.w} – ${st.wotd.e}`, 11, Color.white(), { lines: 1 });
    return w;
  }

  w.setPadding(14, 14, 12, 14);
  const head = w.addStack(); head.layoutHorizontally(); head.centerAlignContent();
  text(head, 'WORTSCHATZ', 11, C.mut, { bold: true, lines: 1 });
  head.addSpacer();
  if (st.streak) { const fl = head.addImage(SFSymbol.named('flame.fill').image); fl.imageSize = new Size(11, 11); fl.tintColor = C.warn; text(head, ` ${st.streak}`, 11, C.mut, { semi: true, lines: 1 }); }
  w.addSpacer(6);

  if (f === 'small') {
    text(w, String(st.due), 40, st.due ? C.ink : C.das, { bold: true, lines: 1 });
    text(w, st.due ? 'due today' : 'all reviewed', 12, C.mut, { lines: 1 });
    w.addSpacer(4);
    text(w, `${st.newLeft} new · ${st.today} done today`, 11, C.mut, { lines: 1 });
    w.addSpacer();
    staleNote(w, st, from);
    return w;
  }

  // medium and large: numbers on the left, word of the day on the right
  const row = w.addStack(); row.layoutHorizontally(); row.topAlignContent();
  const left = row.addStack(); left.layoutVertically(); left.url = reviewUrl(st);
  const nums = left.addStack(); nums.layoutHorizontally(); nums.spacing = 14;
  statBlock(nums, st.due, 'due', st.due ? C.ink : C.das);
  statBlock(nums, st.newLeft, 'new', C.ink);
  left.addSpacer(4);
  text(left, `${st.today} done today · ${st.known}/${st.total} known`, 11, C.mut, { lines: 1 });
  row.addSpacer(12);
  if (st.wotd) {
    const right = row.addStack(); right.layoutVertically(); right.backgroundColor = C.pan; right.cornerRadius = 10; right.setPadding(8, 10, 8, 10);
    right.url = wordUrl(st.wotd);
    text(right, 'Word of the day', 10, C.mut, { lines: 1 });
    wordLine(right, st.wotd, 16);
    text(right, st.wotd.e, 11, C.mut, { lines: 2 });
    if (f !== 'medium' && st.wotd.ex) { right.addSpacer(2); text(right, st.wotd.ex, 11, C.ink, { lines: 3 }); }
  }
  if (f !== 'medium' && st.next.length) {
    w.addSpacer(10);
    text(w, 'Next up', 11, C.mut, { bold: true, lines: 1 });
    w.addSpacer(2);
    for (const x of st.next) {
      const r = w.addStack(); r.layoutHorizontally(); r.centerAlignContent(); r.url = wordUrl(x);
      wordLine(r, x, 13); r.addSpacer(6);
      text(r, x.e, 11, C.mut, { lines: 1 });
      r.addSpacer();
      w.addSpacer(2);
    }
  }
  w.addSpacer();
  staleNote(w, st, from);
  return w;
}

// ---------- load: live source, else the last good copy
async function load() {
  const src = kcGet(KC_SOURCE) || (kcGet(KC_TOKEN) ? 'gist' : 'file');
  try {
    const model = src === 'gist' ? await loadGist() : await loadFile();
    writeCache(model);
    return { st: stats(model), from: { cached: false } };
  } catch (e) {
    const c = readCache();
    if (c && c.model) return { st: stats(c.model), from: { cached: true }, err: e.message };
    return { st: null, from: { cached: false }, err: e.message };
  }
}

// ---------- setup when run inside Scriptable
async function setup() {
  const a = new Alert();
  a.title = 'Mein Wortschatz widget';
  const src = kcGet(KC_SOURCE) || (kcGet(KC_TOKEN) ? 'gist' : 'file');
  a.message = `Now using: ${src === 'gist' ? 'GitHub sync' : 'snapshot file'}.`;
  a.addAction('Use GitHub sync (paste token)');
  a.addAction('Use a snapshot file');
  a.addAction('Preview small');
  a.addAction('Preview medium');
  a.addAction('Preview large');
  a.addDestructiveAction('Forget token and settings');
  a.addCancelAction('Done');
  const i = await a.presentSheet();
  if (i === 0) {
    const t = new Alert();
    t.title = 'GitHub sync';
    t.message = 'Paste a GitHub token with access to your gists: the same kind of token the app uses (classic, "gist" ticked), or a fine-grained token with the "Gists" permission. It stays in this phone\'s Keychain. Leave the sync code empty to find the file automatically (with a fine-grained token, paste the sync code from the app\'s Settings instead).';
    t.addSecureTextField('Token (ghp_… or github_pat_…)', '');
    t.addTextField('Sync code (optional)', kcGet(KC_GIST));
    t.addAction('Save'); t.addCancelAction('Cancel');
    if (await t.presentAlert() === 0) {
      const tok = t.textFieldValue(0).trim(), gid = t.textFieldValue(1).trim().replace(/^.*\//, '');
      if (tok) kcSet(KC_TOKEN, tok);
      kcSet(KC_GIST, gid);
      kcSet(KC_SOURCE, 'gist');
      await report();
    }
  } else if (i === 1) {
    kcSet(KC_SOURCE, 'file');
    const n = new Alert();
    n.title = 'Snapshot file';
    n.message = 'In the app: Settings → Your data → Widget snapshot (.json) → Save to Files → iCloud Drive → Scriptable (keep the name wortschatz-widget.json). Make a new one whenever you want fresher words. Or pick the file now.';
    n.addAction('Pick the file now'); n.addCancelAction('OK');
    if (await n.presentAlert() === 0) {
      try {
        const paths = await DocumentPicker.open(['public.json']);
        if (paths && paths[0]) {
          let txt = null;
          for (const fm of [local, FileManager.iCloud()]) { try { txt = fm.readString(paths[0]); if (txt) break; } catch (e) {} }
          if (!txt) throw new Error('That file could not be read.');
          fromSnapshot(JSON.parse(txt)); // check it first
          local.writeString(local.joinPath(local.documentsDirectory(), SNAPSHOT_NAME), txt);
        }
      } catch (e) { const x = new Alert(); x.title = 'Could not use that file'; x.message = String(e.message || e); x.addAction('OK'); await x.presentAlert(); }
    }
    await report();
  } else if (i >= 2 && i <= 4) {
    const r = await load();
    const w = build(r.st, r.from, r.err);
    if (i === 2) await w.presentSmall(); else if (i === 3) await w.presentMedium(); else await w.presentLarge();
  } else if (i === 5) {
    [KC_TOKEN, KC_GIST, KC_SOURCE].forEach(k => kcSet(k, ''));
    try { if (local.fileExists(cachePath)) local.remove(cachePath); } catch (e) {}
  }
}
async function report() {
  const r = await load();
  const m = new Alert();
  if (r.st && !r.from.cached) { m.title = 'Working'; m.message = `${r.st.total} words, ${r.st.due} due today. Add the widget: long-press the Home Screen → + → Scriptable → choose a size → Edit Widget → Script: ${Script.name()}.`; }
  else { m.title = 'Not working yet'; m.message = r.err || 'Unknown problem.'; }
  m.addAction('OK'); await m.presentAlert();
}

if (config.runsInWidget) {
  const r = await load();
  Script.setWidget(build(r.st, r.from, r.err));
} else if (config.runsInApp) {
  await setup();
} else { // Siri, Shortcuts, share sheet
  const r = await load();
  Script.setWidget(build(r.st, r.from, r.err));
}
Script.complete();
