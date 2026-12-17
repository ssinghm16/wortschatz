// Variables used by Scriptable.
// These must be at the very top of the file. Do not edit.
// icon-color: deep-blue; icon-glyph: book-open;

// Mein Wortschatz: flashcard widget and word reminders for the free Scriptable app (iPhone / iPad).
//
// The widget shows one of your words with its sentence and changes about every half hour: words
// that are due come first, then new ones. Medium and large widgets have buttons for Look up,
// Check, Translate and Learn. Reminders: run this script and choose "Word reminders"; your
// phone then shows a few words a day as notifications.
//
// Widget parameter (long-press the widget -> Edit Widget -> Parameter), all optional:
//   quiz   the meaning stays hidden; tap to see it in the app
//   tip    a trick or a "when this happens, say that" phrase instead of a word
//   stats  the numbers: due, new, streak, next words
//
// Where the words come from (choose when you run this script inside Scriptable):
//   Easiest: in the app, Settings -> "Connect the widget", then here "Paste from the app".
//   1. Sync: the secret GitHub Gist that the app's "Sync between your devices" writes, read with
//      your own GitHub token (kept in Scriptable's Keychain on this device only).
//   2. Snapshot file: in the app, Settings -> Your data -> "Widget snapshot (.json)" saves a small
//      file; save it to iCloud Drive -> Scriptable. Works offline.
//
// Limits (iOS, not this script): iOS decides when a widget refreshes, often every 15-60 min.
// Scriptable cannot read the app's own storage. Taps open the app's web address; iOS may open it
// in Safari instead of the Home Screen app (with sync on in both, the words are the same).
//
// Licence: MIT. Nothing leaves your phone except the request to GitHub (and one to the app's own
// page for the tricks).

// Your copy of the app. If you host it somewhere else, change this address (keep the / at the end).
const APP_URL = 'https://ssinghm16.github.io/wortschatz/';
const GIST_DESC = 'Mein Wortschatz sync (made by the app; do not edit)';
const SNAPSHOT_NAME = 'wortschatz-widget.json';
const CACHE_NAME = 'wortschatz-widget-cache.json';
const DAILY_NAME = 'wortschatz-daily.json';
const KC_REMIND = 'wortschatz.reminders'; // {on, n, from, to}
const SLOT = 30 * 60000; // a new word every half hour (when iOS refreshes the widget)
const KC_TOKEN = 'wortschatz.github.token';
const KC_GIST = 'wortschatz.github.gist';
const KC_SOURCE = 'wortschatz.source'; // 'gist' | 'file'
const STALE_MS = 6 * 3600 * 1000; // older than this: say so on the widget
const DAY = 86400000;

// ---------- colours (match the app; light / dark follow the phone)
const C = {
  bg: Color.dynamic(new Color('#ffffff'), new Color('#15171b')),
  // see-through on purpose: on a clear or tinted Home Screen iOS draws box and words in one color, and a solid box would hide its words
  pan: Color.dynamic(new Color('#15171b', 0.07), new Color('#eef0f3', 0.13)),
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
      ex: exs.length ? clean(exs[0].de, 160) : '', exEn: exs.length ? clean(exs[0].en, 180) : '' });
  }
  return out;
}
function fromSnapshot(j) {
  if (!j || j.app !== 'Mein Wortschatz' || j.kind !== 'widget-snapshot') throw new Error('That file is not a Mein Wortschatz widget snapshot.');
  if (Number(j.v) > 1) throw new Error('This snapshot comes from a newer app version. Update this widget script.');
  const words = (Array.isArray(j.items) ? j.items : []).filter(r => Array.isArray(r) && typeof r[0] === 'string').map(r => ({
    w: clean(r[0], 80), a: clean(r[1], 3), e: clean(r[2], 120), due: Number(r[3]) || 0, last: Number(r[4]) || 0, s: Number(r[5]) || 0, lv: clean(r[6], 3), ex: clean(r[7], 160), id: clean(r[8], 120), exEn: clean(r[9], 180) }));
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
  let best = null; // pasted from the app or saved as a file: the newest one counts
  for (const [fm, p] of places) {
    try {
      if (!fm.fileExists(p)) continue;
      if (fm === ic && !fm.isFileDownloaded(p)) await fm.downloadFileFromiCloud(p);
      const m = fromSnapshot(JSON.parse(fm.readString(p))); if (!best || m.made > best.made) best = m;
    } catch (e) {}
  }
  if (best) return best;
  throw new Error('No words yet. In the app: Settings → Connect the widget. Then run this script and choose Paste from the app.');
}

// ---------- which word to show: due words first, then new ones, then the rest, in an order that changes every day
function cardList(words, t) {
  const eot = endOfToday(), day = dayKey(new Date(t)), mix = l => l.slice().sort((a, b) => hashStr(day + a.w) - hashStr(day + b.w)), ok = words.filter(x => x.e);
  const due = mix(ok.filter(x => x.last && x.due <= eot)), fresh = mix(ok.filter(x => !x.last)).sort((a, b) => /^C/.test(a.lv) - /^C/.test(b.lv)).slice(0, 24), // very rare words come last
     rest = mix(ok.filter(x => x.last && x.due > eot)), out = [];
  while (due.length || fresh.length) { if (due.length) out.push(due.shift()); if (fresh.length) out.push(fresh.shift()); }
  return out.length >= 12 ? out : out.concat(rest);
}
function cardAt(words, t) { const l = cardList(words, t); return l.length ? l[Math.floor((t - startOfDay(t)) / SLOT) % l.length] : null; }

// ---------- tricks and phrases: a small file next to the app, fetched once a week
async function loadDaily() {
  const f = local.joinPath(local.documentsDirectory(), DAILY_NAME); let c = null;
  try { if (local.fileExists(f)) c = JSON.parse(local.readString(f)); } catch (e) {}
  if (c && Date.now() - c.at < 7 * DAY) return c.d;
  try { const r = new Request(APP_URL + 'daily.json'); r.timeoutInterval = 12; const d = JSON.parse(await r.loadString()); if (d && Array.isArray(d.tips)) { local.writeString(f, JSON.stringify({ at: Date.now(), d })); return d; } } catch (e) {}
  return c ? c.d : null;
}
function tipAt(d, t) { if (!d) return null; const l = [...d.tips.map(x => ({ h: x.t, b: x.say })), ...d.sits.map(x => ({ h: x.when, b: x.say.map(y => y.de).join('\n') }))]; return l.length ? l[hashStr(dayKey(new Date(t)) + Math.floor((t - startOfDay(t)) / (4 * SLOT))) % l.length] : null; }

// ---------- word reminders: notifications planned for the next days; renewed whenever the widget or the script runs
const remindCfg = () => { try { return Object.assign({ on: false, n: 6, from: 9, to: 20 }, JSON.parse(kcGet(KC_REMIND) || '{}')); } catch (e) { return { on: false, n: 6, from: 9, to: 20 }; } };
async function planReminders(model, force) {
  const c = remindCfg();
  if (c.on && !force && Date.now() - (c.at || 0) < 8 * 3600000) return 0;
  if (!c.on && !force) return 0;
  const old = (await Notification.allPending()).map(n => n.identifier).filter(i => String(i).startsWith('wz-'));
  if (old.length) await Notification.removePending(old);
  if (!c.on) return 0;
  let made = 0;
  for (let d = 0; d < 4; d++) {
    const dd = new Date(); dd.setHours(0, 0, 0, 0); dd.setDate(dd.getDate() + d); // calendar days, right at any hour and when the clocks change
    const day = dd.getTime(), l = cardList(model.words, day), step = Math.max(1, c.to - c.from) * 3600000 / c.n;
    for (let i = 0; i < c.n && l.length; i++) {
      const at = day + c.from * 3600000 + step * (i + 0.5), x = l[i % l.length]; if (at < Date.now() + 60000 || made >= 48) continue;
      const n = new Notification(); n.identifier = `wz-${d}-${i}`; n.threadIdentifier = 'wortschatz';
      n.title = (x.a ? x.a + ' ' : '') + x.w; n.body = x.e + (x.ex ? `\n${x.ex}` : ''); n.openURL = wordUrl(x); n.setTriggerDate(new Date(at));
      await n.schedule(); made++;
    }
  }
  kcSet(KC_REMIND, JSON.stringify(Object.assign({}, c, { at: Date.now() })));
  return made;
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
    streak, today: Number(days[today]) || 0, wotd, card: cardAt(words, now), made: model.made || now };
}

// ---------- drawing
let previewSize = ''; // set by the previews below
const fam = () => previewSize || config.widgetFamily || 'medium';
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

const BTN = [['Look up', '#lookup', 'magnifyingglass'], ['Check', '#check', 'checkmark.circle'], ['Translate', '#translate', 'character.bubble'], ['Learn', '#today', 'star']];
function buttons(w) {
  const row = w.addStack(); row.layoutHorizontally(); row.spacing = 6;
  for (const [label, hash, icon] of BTN) {
    const b = row.addStack(); b.url = APP_URL + hash; b.backgroundColor = C.pan; b.cornerRadius = 9; b.setPadding(7, 4, 7, 4); b.layoutHorizontally(); b.centerAlignContent();
    b.addSpacer(); const im = b.addImage(SFSymbol.named(icon).image); im.imageSize = new Size(12, 12); im.tintColor = C.ink; b.addSpacer(3); text(b, label, 11, C.ink, { semi: true, lines: 1 }); b.addSpacer();
  }
}
function header(w, st) {
  const h = w.addStack(); h.layoutHorizontally(); h.centerAlignContent();
  text(h, st.due ? `${st.due} due` : st.newLeft ? `${st.newLeft} new today` : 'All reviewed', 11, C.mut, { semi: true, lines: 1 }); h.addSpacer();
  if (st.streak) { const fl = h.addImage(SFSymbol.named('flame.fill').image); fl.imageSize = new Size(11, 11); fl.tintColor = C.warn; text(h, ` ${st.streak}`, 11, C.mut, { semi: true, lines: 1 }); }
}
function cardView(w, st, from, f, quiz) {
  const x = st.card, big = f === 'small' ? 21 : f === 'medium' ? 25 : 32;
  header(w, st); w.addSpacer(f === 'small' ? 5 : 6);
  const box = w.addStack(); box.layoutVertically(); box.url = wordUrl(x);
  wordLine(box, x, big);
  text(box, quiz ? 'What does it mean?' : x.e, f === 'small' ? 13 : 15, quiz ? C.mut : C.ink, { lines: f === 'small' ? 2 : 1 });
  if (x.ex) { box.addSpacer(4); text(box, x.ex, f === 'small' ? 12 : f === 'medium' ? 14 : 17, C.ink, { lines: f === 'small' ? 3 : 2 }); if (!quiz && x.exEn && f !== 'small') text(box, x.exEn, f === 'medium' ? 11 : 13, C.mut, { lines: f === 'medium' ? 1 : 2 }); }
}
function build(st, from, err, daily) {
  const w = new ListWidget();
  w.backgroundColor = C.bg;
  w.refreshAfterDate = new Date((Math.floor(Date.now() / SLOT) + 1) * SLOT + 5000);
  const f = fam(), mode = String(args.widgetParameter || '').trim().toLowerCase();

  if (!st) { // nothing ever loaded
    w.setPadding(12, 12, 12, 12);
    text(w, 'Mein Wortschatz', 13, C.ink, { bold: true });
    w.addSpacer(4);
    text(w, err ? `No words to show yet. ${err}` : 'Run this script in Scriptable to set it up.', 11, C.mut, { lines: 6 });
    w.url = APP_URL;
    return w;
  }
  w.url = reviewUrl(st);

  if (st.card && mode !== 'stats' && (f === 'accessoryInline' || f === 'accessoryRectangular')) {
    const x = st.card, t = (x.a ? x.a + ' ' : '') + x.w; w.url = wordUrl(x);
    if (f === 'accessoryInline') { text(w, mode === 'quiz' ? t : `${t}: ${x.e}`, 12, C.ink); return w; }
    text(w, t, 14, Color.white(), { bold: true, lines: 1 }); if (mode !== 'quiz') text(w, x.e, 12, Color.white(), { lines: 1 }); if (x.ex) text(w, x.ex, 11, Color.white(), { lines: 2 });
    return w;
  }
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
  const tip = tipAt(daily, Date.now());
  if (mode === 'tip' && tip) {
    w.url = APP_URL + '#today'; text(w, 'Did you know?', 11, C.mut, { semi: true, lines: 1 }); w.addSpacer(5);
    text(w, tip.h, f === 'small' ? 14 : 17, C.ink, { bold: true, lines: 3 }); w.addSpacer(4); text(w, tip.b, f === 'small' ? 11 : 13, C.ink, { lines: f === 'large' ? 12 : 5 }); w.addSpacer();
    if (f !== 'small') buttons(w); return w;
  }
  if (st.card && mode !== 'stats') {
    cardView(w, st, from, f, mode === 'quiz');
    if (f === 'small') { w.url = wordUrl(st.card); w.addSpacer(); staleNote(w, st, from); return w; }
    if (f !== 'medium') {
      w.addSpacer(12);
      if (tip) { const t = w.addStack(); t.layoutVertically(); t.backgroundColor = C.pan; t.cornerRadius = 10; t.setPadding(9, 11, 9, 11); t.url = APP_URL + '#today'; text(t, tip.h, 13, C.ink, { bold: true, lines: 2 }); t.addSpacer(2); text(t, tip.b, 12, C.ink, { lines: 4 }); }
    }
    w.addSpacer(); staleNote(w, st, from); buttons(w); return w;
  }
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
    return { st: stats(model), from: { cached: false }, model };
  } catch (e) {
    const c = readCache();
    if (c && c.model) return { st: stats(c.model), from: { cached: true }, err: e.message, model: c.model };
    return { st: null, from: { cached: false }, err: e.message };
  }
}

// ---------- setup when run inside Scriptable
async function tell(title, message) { const x = new Alert(); x.title = title; x.message = message; x.addAction('OK'); await x.presentAlert(); }
// the app's "Connect the widget" button puts either the sync connection or a copy of the words on the clipboard
async function pasteFromApp() {
  let j = null; try { j = JSON.parse(Pasteboard.paste() || ''); } catch (e) {}
  if (!j || j.app !== 'Mein Wortschatz') return tell('Nothing from the app yet', 'Open Mein Wortschatz → Settings → “A word on your iPhone or iPad Home Screen” → Connect the widget. Then run this script again and choose Paste from the app. If iOS asks, allow pasting.');
  try {
    if (j.kind === 'widget-connection' && j.token) { kcSet(KC_TOKEN, String(j.token)); kcSet(KC_GIST, String(j.gist || '')); kcSet(KC_SOURCE, 'gist'); }
    else if (j.kind === 'widget-snapshot') { fromSnapshot(j); local.writeString(local.joinPath(local.documentsDirectory(), SNAPSHOT_NAME), JSON.stringify(j)); kcSet(KC_SOURCE, 'file'); }
    else throw new Error('This copy is not for the widget. In the app, press Connect the widget.');
  } catch (e) { return tell('That did not work', String(e.message || e)); }
  Pasteboard.copy(''); // the token must not stay on the clipboard
  if (!(await report()) || remindCfg().on) return;
  const q = new Alert(); q.title = 'Remind you of your words?'; q.message = 'Six words a day as notifications, between 9:00 and 20:00, each with its sentence. You can change this later. If iOS asks, choose Allow.'; q.addAction('Yes, remind me'); q.addCancelAction('Not now');
  if (await q.presentAlert() !== 0) return;
  kcSet(KC_REMIND, JSON.stringify({ on: true, n: 6, from: 9, to: 20 }));
  const r = await load(), made = r.model ? await planReminders(r.model, true) : 0;
  await tell(made ? 'Reminders are on' : 'No reminders planned', made ? `${made} words are planned for the next days.` : 'iOS may not allow notifications for Scriptable: Settings → Notifications → Scriptable.');
}
async function setup() {
  const a = new Alert();
  a.title = 'Mein Wortschatz widget';
  const src = kcGet(KC_SOURCE) || (kcGet(KC_TOKEN) ? 'gist' : 'file');
  a.message = kcGet(KC_SOURCE) || kcGet(KC_TOKEN) ? `Your words come from: ${src === 'gist' ? 'sync (always up to date)' : 'a copy (connect again for newer words)'}.` : 'First, in the app Mein Wortschatz: Settings → Connect the widget. Then choose Paste from the app.';
  a.addAction('Paste from the app');
  a.addAction('Other way: type a GitHub token');
  a.addAction('Other way: a snapshot file');
  const rc = remindCfg(); a.addAction(`Word reminders: ${rc.on ? `on, ${rc.n} a day` : 'off'}`);
  a.addAction('Preview small');
  a.addAction('Preview medium');
  a.addAction('Preview large');
  a.addDestructiveAction('Forget token and settings');
  a.addCancelAction('Done');
  const i = (await a.presentSheet()) - 1; // Cancel is -2 now, the first button -1
  if (i === -1) await pasteFromApp();
  else if (i === 0) {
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
  } else if (i === 2) {
    const m = new Alert(); m.title = 'Word reminders'; m.message = 'How many words a day should pop up as a notification, and between which hours? Your iPhone asks once if Scriptable may send notifications: choose Allow.';
    m.addTextField('Words a day (1 to 12)', String(rc.n)); m.addTextField('From (hour)', String(rc.from)); m.addTextField('To (hour)', String(rc.to));
    m.addAction('Turn on'); m.addDestructiveAction('Turn off'); m.addCancelAction('Cancel');
    const k = await m.presentAlert(); if (k < 0) return;
    const num = (j, lo, hi, d) => { const v = Math.round(Number(m.textFieldValue(j))); return Number.isFinite(v) ? Math.min(hi, Math.max(lo, v)) : d; };
    const from = num(1, 0, 22, 9), cfg = { on: k === 0, n: num(0, 1, 12, 6), from, to: Math.max(from + 1, num(2, 1, 24, 20)) }; kcSet(KC_REMIND, JSON.stringify(cfg));
    const r = await load(), made = r.model ? await planReminders(r.model, true) : 0, x = new Alert();
    x.title = cfg.on ? (made ? 'Reminders are on' : 'No words yet') : 'Reminders are off'; x.message = cfg.on ? (made ? `${made} reminders are planned for the next days. They renew by themselves while you have the widget on your Home Screen.` : r.err || 'Connect your words first.') : ''; x.addAction('OK'); await x.presentAlert();
  } else if (i >= 3 && i <= 5) {
    const r = await load(), daily = await loadDaily(); previewSize = ['small', 'medium', 'large'][i - 3];
    const w = build(r.st, r.from, r.err, daily);
    if (i === 3) await w.presentSmall(); else if (i === 4) await w.presentMedium(); else await w.presentLarge();
  } else if (i === 6) {
    kcSet(KC_REMIND, JSON.stringify({ on: false })); await planReminders({ words: [] }, true);
    [KC_TOKEN, KC_GIST, KC_SOURCE, KC_REMIND].forEach(k => kcSet(k, ''));
    try { if (local.fileExists(cachePath)) local.remove(cachePath); } catch (e) {}
  }
}
async function report() {
  const r = await load();
  const m = new Alert();
  if (r.st && !r.from.cached) { m.title = 'Working'; m.message = `${r.st.total} words, ${r.st.due} due today. Add the widget: long-press the Home Screen → + → Scriptable → choose a size → Edit Widget → Script: ${Script.name()}.`; }
  else { m.title = 'Not working yet'; m.message = r.err || 'Unknown problem.'; }
  m.addAction('OK'); await m.presentAlert();
  return !!(r.st && !r.from.cached);
}

if (config.runsInApp) {
  await setup();
} else { // the widget itself, Siri or Shortcuts
  const [r, daily] = [await load(), await loadDaily()];
  if (r.model) { try { await planReminders(r.model, false); } catch (e) {} }
  Script.setWidget(build(r.st, r.from, r.err, daily));
}
Script.complete();
