"""The cards of the word widget in the Claude app, one card a line: spoken German (t), Redemittel (p), tips (i), grammar questions (g).
Used by build_site.py, which writes them to docs/cards-<letter>.txt. Nothing personal is in them."""
import json, os, re
pl = lambda s: re.sub(r'\{[a-z]:([^{}]+?)\}', r'\1', s or '').replace('**', '').replace('_', '').replace('`', "'").replace('|', '/').replace('\\', '').strip()
def short(t, n):   # whole sentences only
    out = ''
    for s in re.split(r'(?<=[.!?]) (?=[A-Z\u00c4\u00d6\u00dc"\'(])', pl(t)):
        if len(out) + len(s) + 1 > n: break
        out = (out + ' ' + s).strip()
    return out


CODES = [chr(c) for c in range(0x400, 0x460)]   # Cyrillic letters: they never stand in a card
def pack(text):
    """Smaller, so that all 4 kinds fit on the phone: each frequent piece becomes 1 sign. The first line lists the pieces."""
    assert not any(c in text for c in CODES)
    found, sign = [], re.compile('[\u0400-\u045f\n|]')
    for code in CODES:
        n = {}
        for size in range(3, 16):
            for k in range(len(text) - size):
                part = text[k:k + size]
                n[part] = n.get(part, 0) + 1
        best = max((t for t in n if n[t] > 4 and not sign.search(t)), key=lambda t: (text.count(t) * (len(t.encode()) - 2), t))
        found.append(best); text = text.replace(best, code)
    return '|'.join(found) + '\n' + text

def unpack(text):
    head, body = text.split('\n', 1)
    for code, part in reversed(list(zip(CODES, head.split('|')))): body = body.replace(code, part)
    return body

def packed(k, text):
    """Packing is slow: a file that already holds exactly these cards is used again."""
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'docs', 'cards-%s.txt' % k)
    if os.path.exists(p):
        old = open(p, encoding='utf-8', newline='').read()
        if old.endswith('\n') and old.count('\n') > 1 and unpack(old[:-1]) == text: return old[:-1]
    return pack(text)

def cards(X):
    TOPIC = {'greetings': 'Greeting', 'introducing': 'Introducing yourself', 'not-understanding': 'Not understanding', 'thanks-sorry': 'Thanks and sorry', 'asking-help': 'Asking for help', 'invitations': 'Inviting', 'appointments': 'Appointments', 'restaurant': 'In a restaurant', 'shopping': 'Shopping', 'directions': 'Directions', 'doctor': 'At the doctor', 'phone': 'On the phone', 'travel-living': 'Travel and home', 'feelings': 'Feelings', 'opinion': 'Your opinion', 'agree-disagree': 'Agreeing', 'suggestions': 'Suggestions', 'advice': 'Advice', 'past': 'About the past', 'fillers': 'Keep talking', 'informal-message': 'Message to a friend', 'complaint': 'Complaining', 'wishes-plans': 'Wishes and plans'}
    seen, phrases = set(), []
    for c in X['rede']:
        for p in c['phrases']:
            if p.get('core') and pl(p['de']) not in seen: seen.add(pl(p['de'])); phrases.append('|'.join([TOPIC[c['id']], pl(p['de']), pl(p['en']), pl(p['ex']['de']), pl(p['ex']['en'])]))
    talk = ['|'.join([i['id'], i['who'], pl(i['de']), pl(i['en']), pl(i['std']), pl(i['ex']['de']), pl(i['ex']['en']), pl(i['tip']), c['title']]) for c in X['talk'] for i in c['items']]
    LV = ['A1', 'A2', 'B1']; tips, learn, gram = [], [], []
    for t in sorted((t for t in X['tips'] if t['lv'] in LV), key=lambda t: LV.index(t['lv'])):
        e = sorted(t['ex'], key=lambda e: len(e['de']))[:2]; tips.append('|'.join([t['id'], pl(t['t']), short(t['say'], 150)] + [pl(v) for x in e for v in (x['de'], x['en'])]))
    for t in X['learn']: learn.append('|'.join([t['id'], pl(t['t']), pl(t['say']), pl(t['do'])]))
    out = 0
    for c in X['cards']:
        b = c['back']; rule, hook, ex = short(b.get('rule'), 150), short(b.get('hook'), 150), b.get('ex')
        ex = ex[0] if isinstance(ex, list) and ex else ex if isinstance(ex, dict) else {}
        if c['level'] not in LV or not rule or len(pl(c['front'])) > 110: out += 1; continue
        ok = ex.get('de') and len(pl(ex['de'])) <= 68 and len(pl(ex.get('en'))) <= 68
        gram.append('|'.join([c['id'], c['lesson'], pl(c['topic']), pl(c['front']), rule, hook, pl(ex['de']) if ok else '', pl(ex['en']) if ok else '']))
    both = []   # tips from easy to harder, and after every second one a tip on how to learn
    for n, t in enumerate(tips):
        both.append(t)
        if n % 3 == 2 and n // 3 < len(learn): both.append(learn[n // 3] + '|learn')
    quick = []   # cheat cards (c-) and why cards (y-), 10 parts each; a cheat table: cells by commas, rows by semicolons
    for x in X.get('quick', []):
        if x['id'][0] == 'c': f = [x['id'], x['lv'], x['group'], x['title'], ','.join(x['head']), ';'.join(','.join(r) for r in x['rows']), x['trick'], x['hi'], x['exDe'], x['exEn']]
        else: f = [x['id'], x['lv'], x['pattern'], x['title'], x['de'], x['lit'], x['en'], x['hi'], x['rule'], x['link']]
        assert not any('|' in v or '\n' in v for v in f), x['id']
        quick.append('|'.join(f))
    for x in X.get('terms', []):   # grammar terms (b-): the term, an example with English, what it is, how to spot it
        e = (x.get('ex') or [{}])[0]
        f = ['b-' + x['id'], 'A1', '', pl(x['de']) + ' = ' + pl(x['en']), pl(e.get('de', '')), pl(e.get('en', '')), '', '', short(x['what'], 150) or pl(x['what'])[:150], short(x.get('spot', ''), 150)]
        assert not any('|' in v or '\n' in v for v in f), x['id']
        quick.append('|'.join(f))
    return {k: packed(k, '\n'.join(v)) for k, v in (('t', talk), ('p', phrases), ('i', both), ('g', gram), ('c', quick))}
