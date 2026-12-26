"""Rebuild grammar.json and extras.json from the source files in grammar/ and content/, and check them."""
import json, os, re, sys

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the project folder (this file is in tools/)
J = lambda p: json.load(open(os.path.join(SRC, p), encoding='utf-8'))
SKIP = [a.split('=',1)[1].split(',') for a in sys.argv if a.startswith('--skip=')]
SKIP = SKIP[0] if SKIP else []
have = lambda p: os.path.exists(os.path.join(SRC, p)) and os.path.basename(p)[:-5] not in SKIP
problems = []

# ---- grammar lessons
lessons = []
for f in ['grammar/A1.json', 'grammar/A2.json', 'grammar/B1.json', 'grammar/B2-1.json', 'grammar/B2-2.json', 'grammar/B2-3.json', 'grammar/C1-1.json', 'grammar/C1-2.json']:
    if have(f):
        lessons += J(f)
ids = [c['id'] for c in lessons]
dup = {i for i in ids if ids.count(i) > 1}
if dup: problems.append('duplicate lesson ids: %s' % dup)
LB = {'h', 'p', 'ul', 'table', 'ex', 'tip', 'note'}
for c in lessons:
    for k in ('id', 'level', 'order', 'title', 'blocks'):
        if k not in c: problems.append('lesson %s lacks %s' % (c.get('id'), k))
    for b in c.get('blocks', []):
        if not (set(b) & {'h', 'p', 'ul', 'table', 'ex', 'tip'}) or set(b) - LB:
            problems.append('lesson %s odd block keys %s' % (c['id'], sorted(b)))
    for q in c.get('quiz', []):
        if not (isinstance(q.get('answer'), int) and 0 <= q['answer'] < len(q.get('options', []))):
            problems.append('lesson %s bad quiz answer: %s' % (c['id'], q.get('q', '')[:50]))
lesson_ids = set(ids)

# ---- extras
practice = []
for lv in ('A1', 'A2', 'B1', 'B2', 'C1'):
    if have('content/practice-%s.json' % lv):
        practice += J('content/practice-%s.json' % lv)
cards = []
for lv in ('A1', 'A2', 'B1', 'B2', 'C1'):
    if have('content/cards-%s.json' % lv):
        cards += J('content/cards-%s.json' % lv)
rede = []
for n in range(1, 10):
    if have('content/redemittel-%d.json' % n):
        rede += J('content/redemittel-%d.json' % n)
cheats = []
for n in range(1, 7):
    if have('content/cheats-%d.json' % n):
        cheats += J('content/cheats-%d.json' % n)

for name, arr in (('cards', cards), ('rede', rede), ('cheats', cheats)):
    ii = [x.get('id') for x in arr]
    d = {i for i in ii if ii.count(i) > 1}
    if d: problems.append('duplicate %s ids: %s' % (name, d))
for c in cards:
    if c.get('lesson') and c['lesson'] not in lesson_ids: problems.append('card %s -> unknown lesson %s' % (c['id'], c['lesson']))
CB = {'h', 'p', 'table', 'list', 'ex', 'note'}
for c in cheats:
    for k in ('id', 'group', 'title', 'idea', 'blocks'):
        if k not in c: problems.append('cheat %s lacks %s' % (c.get('id'), k))
    for b in c.get('blocks', []):
        if not (set(b) & {'h', 'p', 'table', 'list', 'ex'}) or set(b) - CB:
            problems.append('cheat %s odd block keys %s' % (c['id'], sorted(b)))
    for l in c.get('lessons', []):
        if l not in lesson_ids: problems.append('cheat %s -> unknown lesson %s' % (c['id'], l))
for c in rede:
    for p in c.get('phrases', []):
        if not p.get('de') or p.get('level') not in ('A1', 'A2', 'B1', 'B2', 'C1'):
            problems.append('rede %s phrase odd: %s %s' % (c['id'], p.get('de', '')[:40], p.get('level')))

# colour tokens: every { must open a well-formed token
TOK = re.compile(r'\{[vsadgekmfnp]:[^{}]+?\}')
def walk(o, where):
    if isinstance(o, str):
        rest = TOK.sub('', o)
        if '{' in rest or '}' in rest: problems.append('bad token in %s: %s' % (where, o[:90]))
    elif isinstance(o, list):
        for i, v in enumerate(o): walk(v, where)
    elif isinstance(o, dict):
        for v in o.values(): walk(v, where)
for c in cheats: walk(c, 'cheat ' + c['id'])
for c in cards: walk(c, 'card ' + c['id'])
for c in lessons: walk(c, 'lesson ' + c['id'])

frames = J('content/frames.json')
terms = J('content/terms.json')
# short daily content (Learn today, the widget): tricks, situations, common mistakes, one-minute reads
tips, sits, fixes, reads = (J('content/%s.json' % k) for k in ('tips', 'sits', 'fixes', 'reads'))
known = {c['id'] for c in lessons} | {c['id'] for c in cheats}
for kind in (tips, sits, fixes, reads):
    ids = [x['id'] for x in kind]
    if len(ids) != len(set(ids)): problems.append('double id in daily content: ' + ids[0])
    for x in kind:
        if x.get('lesson') and x['lesson'] not in known: problems.append('%s: unknown lesson %s' % (x['id'], x['lesson']))

# spoken everyday German (content/everyday.txt) and how to learn (content/learn.txt): one item a line, the format stands at the top of each file
talk, learn = [], []
for l in open(os.path.join(SRC, 'content/everyday.txt'), encoding='utf-8').read().split('\n'):
    if l.startswith('## '): a, b = l[3:].split(' | '); talk.append({'id': 'talk-' + a, 'title': b, 'items': []}); continue
    if not l.strip() or l.startswith('#'): continue
    f = l.split('|')
    if len(f) != 8 or f[0] not in ('A1', 'A2', 'B1') or f[1] not in 'afc' or not all(f): problems.append('everyday.txt: ' + l[:60]); continue
    c = talk[-1]; c['items'].append({'id': 'k-' + re.sub(r'[^a-z0-9]+', '-', f[2].lower().translate(str.maketrans({'ä': 'ae', 'ö': 'oe', 'ü': 'ue', 'ß': 'ss'}))).strip('-'), 'lv': f[0], 'who': f[1], 'de': f[2], 'en': f[3], 'std': '' if f[4] == '-' else f[4], 'ex': {'de': f[5], 'en': f[6]}, 'tip': f[7]})
ids = [i['id'] for c in talk for i in c['items']]
if len(ids) != len(set(ids)): problems.append('double id in everyday.txt: ' + str([i for i in ids if ids.count(i) > 1][:4]))
for n, l in enumerate(l for l in open(os.path.join(SRC, 'content/learn.txt'), encoding='utf-8').read().split('\n') if l.strip() and not l.startswith('#')):
    f = l.split('|')
    if len(f) != 3: problems.append('learn.txt: ' + l[:60]); continue
    learn.append({'id': 'l-%02d' % (n + 1), 'lv': 'A1', 't': f[0], 'say': f[1], 'do': f[2]})
# quick cards (the widget and Learn > Quick cards): small cheat tables (c-) and why a sentence is built so, with Hindi (y-)
quick = J('content/cheatcards.json') + J('content/why.json')
for x in quick:
    if x['id'][:2] == 'c-' and any(len(r) != len(x['head']) for r in x['rows']): problems.append('cheat card %s: a row has the wrong number of cells' % x['id'])
if len({x['id'] for x in quick}) != len(quick): problems.append('double id in the quick cards')
# the Redemittel people need most: shown first
core = J('content/core.json')
for c in rede:
    for p in c['phrases']:
        p.pop('core', None)
        if p['de'] in core.get(c['id'], []): p['core'] = 1

# office and friends: the same thing said to three people (ways), quick codes (codes), the tip of the day (moves)
ways, codes, moves = (J('content/%s.json' % k) for k in ('ways', 'codes', 'moves'))
for kind in (ways, codes, moves):
    if len({x['id'] for x in kind}) != len(kind): problems.append('double id near ' + kind[0]['id'])
# how often an ending really means this article, counted in dict.json (words of one's own, not the ending alone)
nouns = [w for w in J('dict.json')['words'] if w[1] == 'n' and w[2] in ('der', 'die', 'das', 'm', 'f', 'n')]
for c in codes:
    c.pop('hit', None)
    if c.get('end') and c.get('art'):
        g = {'der': 'm', 'die': 'f', 'das': 'n'}
        L = [w for w in nouns if any(e and w[0].lower().endswith(e) and len(w[0]) > len(e) + 1 for e in (c['end'], c.get('end2')))]
        if len(L) >= 20: c['hit'] = [sum(1 for w in L if w[2] in (c['art'], g[c['art']])), len(L)]; print('code', c['id'], c['hit'])

# one topic a day (content/days.txt): the app and both widgets show the same words, and every word stands in the sentence of its situation
days, day_marks = [], {}
W, K = {w['id']: w for w in ways}, {c['id'] for c in codes}
for l in open(os.path.join(SRC, 'content/days.txt'), encoding='utf-8').read().split('\n'):
    if l.startswith('## '): a, b, t = [x.strip() for x in l[3:].split(' | ')]; days.append({'id': a, 't': t, 'w': b, 's': []}); continue
    if not l.strip() or l.startswith('#'): continue
    f = [x.strip() for x in l.split(' | ')]; way = W.get('w-' + f[0])
    if len(f) != 5 or not way or 'c-' + f[1] not in K: problems.append('days.txt: ' + l[:60]); continue
    de = way['k']['de']; day_marks[de] = f[2]
    if re.sub(r'\{[vsadk]:([^{}]+)\}', r'\1', f[2]) != de: problems.append('days.txt, not the sentence of the situation: ' + f[2])
    x = []
    for w in f[3:]:
        g = w.split(';'); g += [''] * (5 - len(g)); art = g[0].split(' ')[0] if g[0].split(' ')[0] in ('der', 'die', 'das') and g[3] == 'n' else ''
        form = g[4] or (g[0][len(art) + 1:] if art else g[0])
        if g[3] not in ('n', 'v', 'a') or len(g) != 5 or (g[3] == 'n') != bool(art): problems.append('days.txt, word: ' + w)
        at = 0
        for part in form.split('...'):
            at = de.find(part, at)
            if at < 0: problems.append('days.txt: "%s" is not in "%s"' % (part, de)); break
            at += len(part)
        x.append({'de': g[0], 'en': g[1], **({'f': g[2]} if g[2] else {}), 'k': g[3], **({'art': art} if art else {}), **({'in': g[4]} if g[4] else {})})
    days[-1]['s'].append({'w': way['id'], 'c': 'c-' + f[1], 'x': x})
used = [s['w'] for d in days for s in d['s']]; words = [x['de'] for d in days for s in d['s'] for x in s['x']]
if sorted(used) != sorted(W): problems.append('days.txt: situations missing or twice: %s' % (set(W) ^ set(used) or [u for u in used if used.count(u) > 1]))
if len(set(words)) != len(words): problems.append('days.txt: word twice: %s' % sorted({w for w in words if words.count(w) > 1}))
if any(len(d['s']) != 3 for d in days): problems.append('days.txt: a topic needs 3 situations')

# the parts of a sentence in color (marks): without the marks it must be the sentence itself, and the sentence must still be in a topic or a code
marks = J('content/marks.json'); said = {x['de'] for p in J('content/packs.json') for x in p['say']} | {x['de'] for c in codes for x in c['ex']}
for de, m in marks.items():
    if re.sub(r'\{[vsadk]:([^{}]+)\}', r'\1', m) != de or de not in said: problems.append('marks: ' + de)
marks = {**day_marks, **marks}

def dump_arr(items):
    return '[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in items) + '\n]'

if '--write' in sys.argv:
    open(os.path.join(SRC, 'grammar.json'), 'w', encoding='utf-8').write(dump_arr(lessons) + '\n')
    keys = [('frames', frames), ('practice', practice), ('cards', cards), ('terms', terms), ('rede', rede), ('cheats', cheats), ('tips', tips), ('sits', sits), ('fixes', fixes), ('reads', reads), ('talk', talk), ('learn', learn), ('quick', quick), ('tenses', J('content/tenses.json'))]
    # sentence kit (tools/make_build.py), topic packs, and when to say a word
    one = lambda f: json.dumps(J('content/%s.json' % f), ensure_ascii=False, separators=(',', ':'))
    out = '{\n' + ',\n'.join(['"%s": %s' % (k, dump_arr(v)) for k, v in keys] + ['"%s": %s' % (k, one(k)) for k in ('build', 'packs', 'use')] + ['"marks": ' + json.dumps(marks, ensure_ascii=False, separators=(',', ':'))] + ['"%s": %s' % (k, dump_arr(v)) for k, v in (('ways', ways), ('codes', codes), ('moves', moves), ('days', days))]) + '\n}\n'
    open(os.path.join(SRC, 'extras.json'), 'w', encoding='utf-8').write(out)
    json.load(open(os.path.join(SRC, 'extras.json'), encoding='utf-8'))
    json.load(open(os.path.join(SRC, 'grammar.json'), encoding='utf-8'))

lv = {}
for c in lessons: lv[c['level']] = lv.get(c['level'], 0) + 1
rl = {}
for c in rede:
    for p in c['phrases']: rl[p['level']] = rl.get(p['level'], 0) + 1
print('lessons', len(lessons), lv)
from collections import Counter
print('practice', Counter(p.get('level') for p in practice), 'cards', Counter(c.get('level') for c in cards))
print('cards', len(cards), 'cheats', len(cheats), 'rede', len(rede), 'categories,', sum(len(c['phrases']) for c in rede), 'phrases', rl)
print('quick cards: %d cheat, %d why' % (sum(x['id'][0] == 'c' for x in quick), sum(x['id'][0] == 'y' for x in quick)))
print('spoken: %d phrases, how to learn: %d, most useful Redemittel: %d' % (len(ids), len(learn), sum(1 for c in rede for p in c['phrases'] if p.get('core'))))
print('daily: %d tips, %d situations, %d mistakes, %d reads' % (len(tips), len(sits), len(fixes), len(reads)))
print('sizes: grammar %d KB, extras %d KB' % (os.path.getsize(os.path.join(SRC, 'grammar.json')) // 1024, os.path.getsize(os.path.join(SRC, 'extras.json')) // 1024))
print('PROBLEMS (%d):' % len(problems))
for p in problems[:60]: print(' -', p.encode('ascii', 'backslashreplace').decode())
