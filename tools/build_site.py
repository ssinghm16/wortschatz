"""Build the stand-alone web app (installable, works offline) into docs/ (or another folder).

The same index.html runs in two places:
  * claude.ai artifact: Claude, the account database and the voice come from the Claude app.
  * this site (GitHub Pages or any static host): your own AI keys, sync through a private GitHub Gist,
    and a service worker that keeps everything on the device for offline use.

Needs only Python 3.8+ (standard library). Run from anywhere:
    python tools/build_site.py              # builds docs/ (GitHub Pages: branch main, folder /docs)
    python tools/build_site.py --out site   # builds another folder instead
    python tools/build_site.py --icons      # also redraws assets/icons/ (needs Pillow, see requirements-icons.txt)
Test locally:  python -m http.server 8000 --directory docs   then open http://localhost:8000/
"""
import argparse, hashlib, io, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = ['grammar.json', 'extras.json', 'dict.json']
ICONS = ['icon-192.png', 'icon-512.png', 'icon-maskable-512.png', 'apple-touch-icon.png', 'favicon-32.png']
NAME, SHORT = 'Mein Wortschatz', 'Wortschatz'
INK, BG = '#15171b', '#0f1216'


def draw_icons(dst):
    """Redraw the icons into dst (assets/icons). Only needed when the design changes; the build copies the PNGs."""
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(dst, exist_ok=True)

    def font(px):
        for f in ('segoeuib.ttf', 'arialbd.ttf', 'DejaVuSans-Bold.ttf', 'Arial Bold.ttf'):
            try:
                return ImageFont.truetype(f, px)
            except OSError:
                pass
        sys.exit('No bold system font found (Segoe UI, Arial or DejaVu Sans). The icons were not changed.')

    def draw(size, safe):
        # near-black card, "Wö" in white, and the three gender colours of the app (der blue, die red, das green)
        im = Image.new('RGB', (size, size), INK)
        d = ImageDraw.Draw(im)
        inner = size * safe
        f = font(int(inner * 0.46))
        text = 'Wö'
        box = d.textbbox((0, 0), text, font=f)
        tw, th = box[2] - box[0], box[3] - box[1]
        cy = size / 2 - inner * 0.08
        d.text(((size - tw) / 2 - box[0], cy - th / 2 - box[1]), text, font=f, fill='#ffffff')
        bw, bh, gap = inner * 0.2, inner * 0.07, inner * 0.05
        x0 = (size - (3 * bw + 2 * gap)) / 2
        y0 = size / 2 + inner * 0.25
        for k, col in enumerate(('#1b5bd0', '#cf2637', '#0b8a50')):
            x = x0 + k * (bw + gap)
            d.rounded_rectangle([x, y0, x + bw, y0 + bh], radius=bh / 2, fill=col)
        return im

    draw(512, 0.86).save(os.path.join(dst, 'icon-512.png'))
    draw(512, 0.86).resize((192, 192), Image.LANCZOS).save(os.path.join(dst, 'icon-192.png'))
    draw(512, 0.66).save(os.path.join(dst, 'icon-maskable-512.png'))  # keeps everything inside the round "safe zone"
    draw(512, 0.80).resize((180, 180), Image.LANCZOS).save(os.path.join(dst, 'apple-touch-icon.png'))
    draw(512, 0.92).resize((32, 32), Image.LANCZOS).save(os.path.join(dst, 'favicon-32.png'))


HEAD = '''<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#ffffff">
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#0f1216">
<meta name="description" content="Your German vocabulary and grammar: look up words, review with spaced repetition, check sentences. Works offline.">
<link rel="icon" type="image/png" sizes="32x32" href="icons/favicon-32.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="apple-mobile-web-app-title" content="Wortschatz">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
'''

REGISTER = '''<script>
if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1')) {
  addEventListener('load', () => { navigator.serviceWorker.register('sw.js').catch(e => { window.__swError = String(e && e.message || e); }); });
}
</script>
'''

# A mistyped address on GitHub Pages lands here: go to the app instead (keeps a #route if there is one).
NOT_FOUND = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Mein Wortschatz</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<script>
(function () {
  var seg = location.pathname.split('/')[1] || '';
  // project sites live at /<repository>/ on *.github.io; anywhere else the app is at the site root
  var base = /\\.github\\.io$/.test(location.hostname) && seg && seg !== '404.html' ? '/' + seg + '/' : '/';
  location.replace(base + location.hash);
})();
</script></head>
<body><p><a href="./">Open Mein Wortschatz</a></p></body></html>
'''

SW = r'''// Mein Wortschatz offline worker. Version: __V__
// The app and its data are kept on the device, so it opens and works without internet.
// AI, GitHub and LanguageTool requests always go straight to the network.
const V = 'mw-__V__', LIB = 'mw-lib-2';
const CORE = __CORE__;
const SCOPE = new URL(self.registration.scope);
const isShell = u => u.origin === SCOPE.origin && (u.pathname === SCOPE.pathname || u.pathname === SCOPE.pathname + 'index.html');
self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const c = await caches.open(V);
    for (const u of CORE) {
      // data files carry their version in the address: reuse a copy an older version of the app already has
      if (u.includes('?v=')) { const old = await caches.match(u); if (old) { await c.put(u, old); continue; } }
      const res = await fetch(new Request(u, { cache: 'reload' }));
      if (!res.ok) throw new Error('could not fetch ' + u);
      await c.put(u, res);
    }
    await self.skipWaiting();
  })());
});
self.addEventListener('activate', e => {
  // only this app's old caches (other sites on the same github.io address keep theirs)
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('mw-') && k !== V && k !== LIB).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
const LIBS = /^(cdn\.jsdelivr\.net|cdnjs\.cloudflare\.com|fonts\.googleapis\.com|fonts\.gstatic\.com)$/;
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET' || r.url.includes('/version.txt')) return;
  const u = new URL(r.url);
  if (u.origin === self.location.origin) {
    if (r.mode === 'navigate') {
      // the page: try the network for a fresh version (3 s), otherwise the copy on the device
      e.respondWith((async () => {
        const c = await caches.open(V);
        const net = fetch(r).then(res => {
          if (!res.ok) throw res;
          // only the app page itself replaces the offline copy (not a data file or README opened in a tab)
          if (isShell(u) && (res.headers.get('content-type') || '').includes('text/html')) c.put('./', res.clone());
          return res;
        });
        const late = new Promise(res => setTimeout(res, 3000)).then(() => isShell(u) ? c.match('./') : null);
        try { return (await Promise.race([net, late])) || await net; }
        catch (err) {
          // another address inside the app's folder that failed (mistyped, or offline): go to the app itself,
          // because the app's relative links only work from its own folder
          if (!isShell(u)) return Response.redirect(SCOPE.href, 302);
          return (await c.match('./')) || (err instanceof Response ? err : Response.error());
        }
      })());
      return;
    }
    // data files carry their version in the address, so the copy on the device is always right;
    // offline with a version the device never got, an older copy is better than nothing
    e.respondWith(caches.match(r).then(hit => hit || fetch(r).then(res => { if (res.ok) { const cp = res.clone(); caches.open(V).then(c => c.put(r, cp)); } return res; })
      .catch(() => caches.match(r, { ignoreSearch: true }).then(h => h || Response.error()))));
    return;
  }
  if (LIBS.test(u.hostname)) {
    // libraries and fonts: kept after the first good download (they load with CORS, so a failed one is never kept)
    e.respondWith(caches.open(LIB).then(c => c.match(r).then(hit => hit || fetch(r).then(res => { if (res.ok) c.put(r, res.clone()); return res; }))));
  }
});
'''


def main():
    ap = argparse.ArgumentParser(description='Build the stand-alone Mein Wortschatz site.')
    ap.add_argument('--out', default='docs', help='output folder, relative to the project (default: docs)')
    ap.add_argument('--icons', action='store_true', help='redraw assets/icons first (needs Pillow)')
    a = ap.parse_args()
    out = os.path.join(ROOT, a.out)
    src_icons = os.path.join(ROOT, 'assets', 'icons')
    if a.icons:
        draw_icons(src_icons)
    missing = [n for n in ICONS if not os.path.isfile(os.path.join(src_icons, n))]
    if missing:
        sys.exit(f'Missing icons in assets/icons: {", ".join(missing)} (run with --icons to draw them)')

    html = io.open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = re.search(r"const DATA_V = '([^']+)'", html)
    if not m:
        sys.exit('DATA_V not found in index.html')
    dv = m.group(1)
    if html.count('</head>') != 1 or html.count('</body>') != 1:
        sys.exit('index.html must contain exactly one </head> and one </body>')
    for f in DATA:
        if not os.path.isfile(os.path.join(ROOT, f)):
            sys.exit(f'{f} is missing (run tools/merge_content.py --write, or see README for dict.json)')

    os.makedirs(os.path.join(out, 'icons'), exist_ok=True)
    for n in ICONS:
        shutil.copyfile(os.path.join(src_icons, n), os.path.join(out, 'icons', n))
    # the page knows its own version; version.txt holds the newest one, and the app compares the two (Settings > Check for an update)
    build = hashlib.sha256((HEAD + REGISTER + html).encode()).hexdigest()[:10]
    io.open(os.path.join(out, 'version.txt'), 'w', encoding='utf-8', newline='\n').write(build + '\n')
    page = html.replace('</head>', HEAD + f'<meta name="app-build" content="{build}">\n</head>', 1).replace('</body>', REGISTER + '</body>', 1)
    io.open(os.path.join(out, 'index.html'), 'w', encoding='utf-8', newline='\n').write(page)
    for f in DATA:
        shutil.copyfile(os.path.join(ROOT, f), os.path.join(out, f))
    # the teacher's page: a small page of its own at lehrer/, with the same link code as the app
    codec = html[html.index('/*codec*/'):html.index('/*end codec*/')]
    os.makedirs(os.path.join(out, 'lehrer'), exist_ok=True)
    t = io.open(os.path.join(ROOT, 'teacher.html'), encoding='utf-8').read()
    if t.count('/*CODEC*/') != 1:
        sys.exit('teacher.html must contain /*CODEC*/ once')
    io.open(os.path.join(out, 'lehrer', 'index.html'), 'w', encoding='utf-8', newline='\n').write(t.replace('/*CODEC*/', codec))
    io.open(os.path.join(out, 'lehrer', 'manifest.webmanifest'), 'w', encoding='utf-8', newline='\n').write(json.dumps({
        'name': 'Wörter für den Unterricht', 'short_name': 'Wörter schicken', 'start_url': './', 'scope': './', 'display': 'standalone', 'lang': 'de',
        'background_color': '#ffffff', 'theme_color': '#ffffff',
        'icons': [{'src': '../icons/icon-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': '../icons/icon-512.png', 'sizes': '512x512', 'type': 'image/png'}]}, indent=1, ensure_ascii=False))
    # tricks and phrases for the iPhone widget: a small file of its own, so the widget never loads the whole lesson file
    x = json.load(io.open(os.path.join(ROOT, 'extras.json'), encoding='utf-8'))
    daily = {'v': dv, 'tips': [{'t': t['t'].replace('**', ''), 'say': t['say'].replace('**', '')} for t in x['tips']],
             'sits': [{'when': t['when'], 'say': [{'de': y['de'], 'en': y['en']} for y in t['say']]} for t in x['sits']]}
    io.open(os.path.join(out, 'daily.json'), 'w', encoding='utf-8', newline='\n').write(json.dumps(daily, ensure_ascii=False, separators=(',', ':')))
    # the widget script, so the app can copy it to the clipboard on the phone
    shutil.copyfile(os.path.join(ROOT, 'widgets', 'Wortschatz-Widget.js'), os.path.join(out, 'widget.js'))
    # the cards of the word widget in the Claude app (it loads them from here)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import widget_cards
    for k, text in widget_cards.cards(json.load(io.open(os.path.join(ROOT, 'extras.json'), encoding='utf-8'))).items():
        io.open(os.path.join(out, 'cards-%s.txt' % k), 'w', encoding='utf-8', newline='\n').write(text + '\n')
    shortcut_icon = [{'src': 'icons/icon-192.png', 'sizes': '192x192', 'type': 'image/png'}]
    manifest = {
        'name': NAME, 'short_name': SHORT, 'start_url': './', 'scope': './',
        'description': 'German vocabulary and grammar: look up words, review with spaced repetition, check sentences. Works offline.',
        'display': 'standalone', 'orientation': 'any', 'lang': 'en', 'dir': 'ltr', 'categories': ['education'],
        'background_color': BG, 'theme_color': INK,
        'icons': [
            {'src': 'icons/icon-192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'any'},
            {'src': 'icons/icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'},
            {'src': 'icons/icon-maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'},
        ],
        # long-press the app icon on Android (and right-click in Windows) for these
        'shortcuts': [
            {'name': 'Speak', 'short_name': 'Speak', 'url': './#speak', 'icons': shortcut_icon},
            {'name': 'Look up a word', 'short_name': 'Look up', 'url': './#lookup', 'icons': shortcut_icon},
            {'name': 'Check a sentence', 'short_name': 'Check', 'url': './#check', 'icons': shortcut_icon},
            {'name': 'Translate', 'short_name': 'Translate', 'url': './#translate', 'icons': shortcut_icon},
            {'name': 'Learn today', 'short_name': 'Learn', 'url': './#today', 'icons': shortcut_icon},
        ],
    }
    io.open(os.path.join(out, 'manifest.webmanifest'), 'w', encoding='utf-8', newline='\n').write(json.dumps(manifest, indent=1, ensure_ascii=False))
    io.open(os.path.join(out, '404.html'), 'w', encoding='utf-8', newline='\n').write(NOT_FOUND)
    core = ['./', 'manifest.webmanifest'] + ['icons/' + n for n in ICONS] + [f'{f}?v={dv}' for f in DATA]
    h = hashlib.sha256()
    for name in ['index.html', 'manifest.webmanifest', '404.html', 'daily.json', 'widget.js'] + ['cards-%s.txt' % k for k in 'tpigc'] + DATA + ['icons/' + n for n in ICONS]:
        h.update(name.encode()); h.update(open(os.path.join(out, name), 'rb').read())
    ver = h.hexdigest()[:12]
    io.open(os.path.join(out, 'sw.js'), 'w', encoding='utf-8', newline='\n').write(SW.replace('__V__', ver).replace('__CORE__', json.dumps(core)))
    io.open(os.path.join(out, '.nojekyll'), 'w').write('')
    stale = os.path.join(out, 'README.md')  # older builds wrote one; the project README covers it now
    if os.path.isfile(stale):
        os.remove(stale)
    total = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(out) for f in fs)
    print(f'built {out}: version {ver}, data v{dv}, {total / 1e6:.1f} MB')


if __name__ == '__main__':
    main()
