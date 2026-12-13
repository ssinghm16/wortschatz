"""Build the app's built-in dictionary (dict.json) from Wiktionary data (kaikki.org, CC BY-SA 4.0)
and a frequency list (hermitdave/FrequencyWords, content CC BY-SA 4.0) that decides which words go in and in what order.
Usage: python -I build_dict.py <kaikki-de.jsonl.gz> <de_50k.txt> <out dict.json> [max words]"""
import gzip, json, re, sys, unicodedata
from collections import defaultdict

SRC, FREQ, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
MAXW = int(sys.argv[4]) if len(sys.argv) > 4 else 20000
TAILW = int(sys.argv[5]) if len(sys.argv) > 5 else 6000

def fold(s):  # same as the app's fold()
    s = s.lower()
    s = re.sub('ä|ae', 'a', s); s = re.sub('ö|oe', 'o', s); s = re.sub('ü|ue', 'u', s); s = s.replace('ß', 'ss')
    s = unicodedata.normalize('NFD', s); s = re.sub('[̀-ͯ]', '', s)
    return re.sub(r'\s+', ' ', s).strip()

freq = {}
for line in open(FREQ, encoding='utf-8'):
    p = line.split()
    if len(p) == 2 and p[0] not in freq: freq[p[0]] = int(p[1])

POS = {'noun': 'n', 'verb': 'v', 'adj': 'a', 'adv': 'd', 'prep': 'p', 'postp': 'p', 'conj': 'c', 'pron': 'r', 'phrase': 'x', 'prep_phrase': 'x',
       'det': 'o', 'article': 'o', 'num': 'o', 'intj': 'o', 'particle': 'o', 'contraction': 'o'}
BAD_TAGS = {'archaic', 'obsolete', 'dated', 'historical', 'rare', 'dialectal', 'regional', 'Austria', 'Switzerland', 'Swiss', 'Austrian', 'Southern-Germany',
            'Northern-Germany', 'Bavarian', 'nonstandard', 'misspelling', 'uncommon', 'poetic', 'vulgar', 'offensive', 'derogatory', 'Liechtenstein',
            'South-Tyrol', 'East-Germany', 'Berlin', 'Swabian', 'Low-German', 'Westphalia', 'Rhineland', 'Saxony', 'Bavaria', 'Upper-German', 'Luxembourg'}
FORM_BAD = BAD_TAGS | {'error-unrecognized-form', 'table-tags', 'inflection-template', 'class', 'alternative', 'diminutive', 'feminine', 'masculine', 'romanization', 'abbreviation'}
SKIP_GLOSS = re.compile(r'^(inflection|plural|form|alternative|abbreviation|misspelling|obsolete|archaic|dated|nonstandard|superseded|initialism|clipping|diminutive) (form |spelling )?of\b', re.I)

def clean_gloss(g):
    for _ in range(3): g = re.sub(r'\([^()]*\)', '', g)
    g = re.sub(r'\[[^\]]*\]', '', g)
    g = g.split(';')[0]
    g = re.sub(r'specific uses include.*$', '', g)
    g = re.sub(r'\s+', ' ', g).strip(' ,.:')
    parts = [x.strip() for x in g.split(',') if x.strip()]
    return ', '.join(parts[:3])

def is_form_entry(e):
    ss = e.get('senses') or []
    return bool(ss) and all(s.get('form_of') or 'form-of' in (s.get('tags') or []) for s in ss)

def good_forms(e):
    for f in e.get('forms') or []:
        t = set(f.get('tags') or [])
        if not f.get('form') or t & FORM_BAD: continue
        yield f['form'], t

def gender(e):
    for s in e.get('senses') or []:
        t = s.get('tags') or []
        if 'plural-only' in t: return 'pl'
        for g, a in (('masculine', 'der'), ('feminine', 'die'), ('neuter', 'das')):
            if g in t: return a
    for h in e.get('head_templates') or []:
        m = re.match(r'^\S+(?: \S+)*? (m|f|n|pl)\b', h.get('expansion') or '')
        if m: return {'m': 'der', 'f': 'die', 'n': 'das', 'pl': 'pl'}[m.group(1)]
    return ''

def first(e, want, exact=True):
    for form, t in good_forms(e):
        if (t == want) if exact else want <= t: return form
    return ''

lemmas = []            # [key, record, score, tagged forms, technical]
TECH_TOPICS = {'engineering', 'mechanical-engineering', 'electrical-engineering', 'manufacturing', 'physics', 'technology', 'metallurgy', 'construction', 'automotive', 'tools'}
TECH_RX = re.compile(r'\b(valve|pump|gear|gearwheel|cogwheel|bearing|shaft|seal|gasket|thread|screw|bolt|nut|washer|rivet|weld|welding|drill|drilling|bore|boring|torque|pressure|flow|pipe|piping|fitting|flange|tolerance|material|steel|alloy|aluminium|aluminum|machine|machining|motor|engine|turbine|compressor|coupling|clutch|spring|lever|piston|cylinder|hydraulic|pneumatic|sensor|drawing|manufactur\w*|production|assembly|maintenance|repair|tool|lathe|milling|casting|forging|lubricant|lubrication|friction|wear|corrosion|leak|leakage|nozzle|impeller|housing|axle|spindle|pulley|belt|chain|sprocket|hinge|joint|tube|hose|tank|vessel|boiler|heat exchanger|cooling|coolant|filter|fan|blower|actuator|gauge|meter|measurement|measuring|calibration|inspection|test bench|prototype|specification|standard|norm|dimension|diameter|radius|thickness|surface|roughness|hardness|strength|stress|strain|load|vibration|noise|efficiency|power|voltage|current|resistor|circuit|switch|relay|cable|wire|plug|socket|component|part|spare part|workpiece|workshop|factory|plant|operator|engineer|technician|safety)\b', re.I)
formof = defaultdict(list)
n_lines = 0
with gzip.open(SRC, 'rt', encoding='utf-8') as fh:
    for line in fh:
        n_lines += 1
        e = json.loads(line)
        if e.get('lang_code') not in (None, 'de'): continue
        word, pos = e.get('word') or '', POS.get(e.get('pos'))
        if not word or not pos or len(word) > 40: continue
        if is_form_entry(e):
            for s in e.get('senses') or []:
                for fo in s.get('form_of') or []:
                    if fo.get('word') and (s.get('glosses') or [''])[0]: formof[word].append((fo['word'], s['glosses'][0], pos))
            continue
        senses, ex = [], None
        for s in e.get('senses') or []:
            t = set(s.get('tags') or [])
            gls = s.get('glosses') or ['']
            gl = gls[-1] if len(gls) > 1 and (re.match(r'^(As an? |In |With |Used |forms the )', gls[0]) or (gls[0].rstrip().endswith(':') and 'specific uses' not in gls[0])) else gls[0]
            if re.match(r'^(former|obsolete|dated|archaic|superseded|alternative|nonstandard) (spelling|form)', gl, re.I): continue
            if re.match(r'^(A |An )?(native|inhabitant|resident)s? of', gl, re.I) or re.match(r'^forms the ', gl) or re.match(r'^of [A-ZÄÖÜ]', gl): continue
            if senses and re.match(r'^Used ', gl): continue
            if not gl or SKIP_GLOSS.match(gl) or t & BAD_TAGS or s.get('form_of'): continue
            c = clean_gloss(gl)
            if c and c not in senses: senses.append(c)
            if ex is None:
                for x in s.get('examples') or []:
                    en = x.get('english') or x.get('translation')
                    if en and x.get('text') and not x.get('ref') and 12 <= len(x['text']) <= 110 and ' ' in x['text']:
                        ex = (x['text'].strip(), en.strip()); break
            if len(senses) >= 3 and ex: break
        if not senses: continue
        english = '; '.join(senses[:3])
        if len(english) > 110: english = english[:110].rsplit(' ', 1)[0].rstrip(',;')
        art = gender(e) if pos == 'n' else ''
        if pos == 'n' and not art: continue
        rec = {'w': word, 'p': pos, 'a': art, 'en': english, 'ex': ex}
        if pos == 'n':
            pl = first(e, {'plural'}) or first(e, {'nominative', 'plural', 'definite'}, False)
            rec['pl'] = '' if art == 'pl' or pl == '-' else pl
            rec['g'] = first(e, {'genitive'}) or first(e, {'genitive', 'singular'}, False)
        if pos == 'v':
            pres, past, part = first(e, {'present', 'singular', 'third-person'}), first(e, {'past'}), first(e, {'participle', 'past'})
            aux = [f for f, t in good_forms(e) if t == {'auxiliary'}]
            hv = 'hat/ist' if 'sein' in aux and 'haben' in aux else 'ist' if 'sein' in aux else 'hat'
            if pres or past or part:
                rec['v'] = '|'.join([pres, past, (hv + ' ' + part) if part else '', '1' if ' ' in pres else '0'])
        if pos == 'a':
            comp, sup = first(e, {'comparative'}), first(e, {'superlative'})
            if comp or sup: rec['adj'] = comp + '|' + sup
        tagged = [(f, tuple(sorted(t))) for f, t in good_forms(e) if f != word]
        topics = {t for s in e.get('senses') or [] for t in s.get('topics') or []}
        tech = pos in 'nva' and (bool(topics & TECH_TOPICS) or bool(TECH_RX.search(english)))
        if freq.get(word.lower(), 0) <= 0 and not any(f.lower() in freq for f, _ in tagged) and not tech: continue
        lemmas.append([(word, pos, art), rec, 0, tagged, tech])
        if n_lines % 200000 == 0: print('...', n_lines, len(lemmas), flush=True)

# merge entries for the same word, part of speech and gender (different etymologies)
merged = {}
for key, rec, score, tagged, tech in lemmas:
    if key in merged:
        m = merged[key]
        m[4] = m[4] or tech
        extra = [g for g in rec['en'].split('; ') if g not in m[1]['en'].split('; ')]
        if extra and m[1]['en'].count(';') < 2: m[1]['en'] = '; '.join(m[1]['en'].split('; ') + extra)[:110]
        if not m[1]['ex'] and rec['ex']: m[1]['ex'] = rec['ex']
        m[3] += tagged
    else: merged[key] = [key, rec, score, list(tagged), tech]

# a form counts towards a word's frequency only if no other word has it (lauter, laute ... would lift rare verbs)
owners, headset = defaultdict(set), {k[0].lower() for k in merged}
for key, rec, score, tagged, tech in merged.values():
    for f, _ in tagged:
        if ' ' not in f: owners[f.lower()].add(key)
lowheads = defaultdict(set)
for k in merged: lowheads[k[0].lower()].add(k)
for m in merged.values():
    key, rec = m[0], m[1]
    own = {f.lower() for f, _ in m[3] if ' ' not in f and len(owners[f.lower()]) == 1 and f.lower() not in headset}
    lw = rec['w'].lower()
    others = [k for k in lowheads.get(lw, ()) if k != key and k[1] != 'n'] + [k for k in owners.get(lw, ()) if k != key]
    twin = rec['p'] == 'n' and rec['w'][:1].isupper() and any(freq.get(k[0].lower(), 0) >= 0.5 * max(1, freq.get(lw, 0)) for k in others)
    m[2] = (0 if twin else freq.get(rec['w'].lower(), 0)) + sum(freq.get(f, 0) for f in own)
top = sorted([m for m in merged.values() if m[2] > 0], key=lambda m: -m[2])[:MAXW]
inTop = {id(m) for m in top}
tail = sorted([m for m in merged.values() if m[4] and id(m) not in inTop], key=lambda m: (len(m[1]['w']), m[1]['w']))[:TAILW]
ranked, seenw = [], {}
for m in top + tail:
    k2 = (m[1]['w'], m[1]['a']) if m[1]['p'] == 'n' else (m[1]['w'], '')
    if k2 in seenw:
        f = seenw[k2][1]
        extra = [g for g in m[1]['en'].split('; ') if g not in f['en'].split('; ')]
        if extra and f['en'].count(';') < 2: f['en'] = '; '.join(f['en'].split('; ') + extra)[:110]
        continue
    seenw[k2] = m; ranked.append(m)
words, idx = [], {}
for i, (key, rec, score, tagged, tech) in enumerate(ranked):
    ex = rec['ex'] or ('', '')
    row = [rec['w'], rec['p'], rec['a'], rec.get('pl', ''), rec.get('g', ''), rec['en'], rec.get('v', ''), rec.get('adj', ''), ex[0], ex[1]]
    while row and row[-1] == '': row.pop()
    words.append(row)
    idx.setdefault(key, i)

PERS = [({'first-person', 'singular'}, 'ich'), ({'second-person', 'singular'}, 'du'), ({'third-person', 'singular'}, 'er/sie/es'),
        ({'first-person', 'plural'}, 'wir'), ({'second-person', 'plural'}, 'ihr'), ({'third-person', 'plural'}, 'sie/Sie')]
def describe(pos, sets):
    if pos == 'v':
        if any({'participle', 'past'} <= t for t in sets): return 'the Partizip II (used in the Perfekt)'
        if any({'participle', 'present'} <= t for t in sets): return 'the Partizip I'
        if any('infinitive-zu' in t for t in sets): return 'the zu-infinitive'
        groups = {}
        for t in sets:
            tense = 'Imperativ' if 'imperative' in t else 'Konjunktiv II' if 'subjunctive-ii' in t else 'Konjunktiv I' if 'subjunctive-i' in t else 'Präteritum (simple past)' if ('past' in t or 'preterite' in t) else 'present tense' if 'present' in t else None
            if not tense: continue
            per = next((v for k, v in PERS if k <= t), 'du' if 'imperative' in t and 'singular' in t else 'ihr' if 'imperative' in t and 'plural' in t else '')
            groups.setdefault(tense, [])
            if per and per not in groups[tense]: groups[tense].append(per)
        for tn in groups: groups[tn].sort(key=lambda x: [v for _, v in PERS].index(x) if x in [v for _, v in PERS] else 9)
        for tn in ('present tense', 'Präteritum (simple past)', 'Konjunktiv II', 'Konjunktiv I', 'Imperativ'):
            if tn in groups: return 'the %s%s' % (tn, ' (%s)' % ', '.join(groups[tn]) if groups[tn] else '')
        return 'a form'
    if pos == 'n':
        pl = [t for t in sets if 'plural' in t]
        if pl:
            cases = {c for t in pl for c in ('nominative', 'accusative', 'dative', 'genitive') if c in t}
            return 'the dative plural' if cases == {'dative'} else 'the plural'
        sg = {c for t in sets for c in ('accusative', 'dative', 'genitive') if c in t}
        if sg == {'genitive'}: return 'the genitive'
        if sg: return 'the %s singular' % '/'.join(c for c in ('accusative', 'dative', 'genitive') if c in sg)
        return 'a form'
    if pos == 'a':
        if any('comparative' in t for t in sets): return 'the comparative'
        if any('superlative' in t for t in sets): return 'the superlative'
        return 'a form with an adjective ending'
    if pos in 'or':
        cases = [c for c in ('nominative', 'accusative', 'dative', 'genitive') if any(c in t for t in sets)]
        if cases: return 'the %s form' % '/'.join(cases)
    return 'a form'

heads = {r[0].lower() for r in words}
fset = set(freq)
cand = {}
for (key, rec, score, tagged, tech) in ranked:
    i = idx[key]
    by = defaultdict(list)
    for f, t in tagged: by[f].append(set(t))
    for f, sets in by.items():
        single = ' ' not in f
        if (single and f.lower() not in fset) or (not single and f not in (rec.get('v') or '').split('|')[:2] and f not in (rec.get('adj') or '').split('|')): continue
        k = f.lower()
        if k in heads or not k: continue
        if k not in cand or cand[k][0] > i: cand[k] = (i, describe(rec['p'], sets))
# forms Wiktionary lists as their own entries (e.g. old spellings), only where the base word is in the dictionary
by_word = defaultdict(list)
for (w, p, a), i in idx.items(): by_word[(w, p)].append(i)
for form, lst in formof.items():
    k = form.lower()
    if k in heads or k in cand or k not in fset: continue
    for lemma, gl, pos in lst:
        hit = by_word.get((lemma, pos))
        if hit:
            d = re.sub(r'\s+of\s+\S+\s*$', '', gl).strip()
            d = d.replace('preterite', 'Präteritum').replace('past participle', 'Partizip II').replace('subjunctive II', 'Konjunktiv II').replace('subjunctive I', 'Konjunktiv I')
            cand[k] = (min(hit), 'the ' + d if not d.startswith(('the ', 'a ', 'an ')) else d); break

descs, dix, forms = [], {}, {}
for k, (i, d) in cand.items():
    if d not in dix: dix[d] = len(descs); descs.append(d)
    forms[k] = [i, dix[d]]

out = {'v': 1, 'src': 'English Wiktionary (en.wiktionary.org), extracted by Wiktextract / kaikki.org, CC BY-SA 4.0; word order: hermitdave/FrequencyWords (OpenSubtitles 2018), content CC BY-SA 4.0',
       'words': words, 'fdesc': descs, 'forms': forms}
s = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
open(OUT, 'w', encoding='utf-8').write(s)
from collections import Counter
print('lines', n_lines, 'lemma entries', len(lemmas), 'merged', len(merged), 'kept', len(words), 'forms', len(forms), 'descs', len(descs), 'bytes', len(s.encode('utf-8')))
print('pos', Counter(r[1] for r in words))
print('with example', sum(1 for r in words if len(r) > 8 and r[8]))
