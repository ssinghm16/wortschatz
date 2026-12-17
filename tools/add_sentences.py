"""Add German example sentences with English translations from Tatoeba (tatoeba.org, CC BY 2.0 FR) to dict.json.

Usage: python -I tools/add_sentences.py dict.json <folder with the three .tsv.bz2 files> [out.json]
Files (https://downloads.tatoeba.org/exports/per_language/): deu/deu_sentences.tsv.bz2, eng/eng_sentences.tsv.bz2,
deu/deu-eng_links.tsv.bz2 (about 41 MB together). Run it on a dict.json made by build_dict.py, or on one it has
already filled: sentences it added before are replaced.

A dictionary entry then has: [8] German, [9] English, [10] Tatoeba number of the German sentence (0 = from Wiktionary),
[11] up to two more sentences [[German, English, number], ...] for the more common words.

A sentence is used for a word only when its English translation contains the word's own meaning. That keeps
"Bank" (the institution) apart from "Bank" (the bench) and drops free translations that would confuse a learner.
"""
import bz2, collections, json, os, re, sys

DICT, DIR = sys.argv[1], sys.argv[2]
OUT = sys.argv[3] if len(sys.argv) > 3 else DICT
MORE_TO = 9000        # the most common words get up to two more sentences
WORD = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)*")
OLD = re.compile(r"\b(da[ß]|mu[ß]|mu[ß]te\w*|lä[ß]t|lie[ß]en?t|wi[ß]t|wu[ß]te\w*|bi[ß]chen|Ku[ß]|Schlu[ß]|Flu[ß]|Schlo[ß]|na[ß]|bewu[ß]t\w*|Fa[ß]|Nu[ß]|Schu[ß]|Pa[ß]|Proze[ß]|Entschlu[ß]|Ha[ß]|Ro[ß]|gewi[ß]|i[ß]t?|verga[ß]t|pa[ß]t\w*|Einflu[ß]|Anschlu[ß]|mi[ß]\w+|Th[uü]r\w*|Thier\w*|thun|seyn|giebt)\b")
BAD_DE = re.compile(r"(fick|fotze|hure|nutte|arsch|schei[sß]|pimmel|schwanz|titten|busen|brüste|sex|porno|nackt|vergewalt|selbstmord|umgebracht|umbring|ermord|mörder|mord\b|töte|getötet|leiche|erschoss|erschieß|erhäng|hitler|nazi|jude|jüdi|neger|zigeuner|schwuchtel|schwul|lesb|hoden|penis|vagina|sperma|onanier|masturb|kondom|bordell|prostitu|terror|muslim|islam|allah|christen\b|gott\b|jesus|bibel|drogen|kokain|heroin|besoffen|idiot|dumm|blöd|hässlich|fett\b|krebs\b|abtreib|folter|hinricht|sklave|rasse|behindert|trump|putin|obama|israel|palästin|ukrain|russland|kotz|furz|pinkel|piss|kack|eroti|affäre|verprügel|prügel|schlampe|mistkerl|hau ab|halt die klappe|schnauze|blut|waffe|pistole|versohl|hintern|droge|rauschgift|ecstasy|opfer|entführ|missbrauch|gewalt|geisel|bombe|erwürg|erstoch|ertränk|schl(ug|ägt|agen) (sie|ihn|mich|ihr|seine?|meine?)\b|geschlagen|ohrfeig|betrunken|behinder|flüchtling|messer.{0,12}(stach|stech)|stirb\b|krepier)", re.I)
# never anything about self-harm; grim topics only when there is nothing better for the word
HARM = re.compile(r"(tr[aiu]nk\w* gift|gift (ge)?tr[aiu]nk|tod\w* (ist )?der einzige|der tod der einzige|nicht mehr leben|will sterben|möchte sterben|sterben (will|möchte|wollte)|lebensmüde|das leben (zu )?nehmen|von der brücke|pulsader|überdosis|schlaftabletten)", re.I)
GRIM = re.compile(r"(krieg|\btod|\btot|toten?\b|st[ai]rb|gestorben|gefängnis|verhaft|begräbnis|beerdig|\bgrab\b|soldat|armee|angriff|gift\b|schuss|schoss|verletz|unfall|hass|feind)", re.I)
INSULT = re.compile(r"\b(du|Sie|ihr) [A-ZÄÖÜ]\w+!$|\b[Dd]u (kleiner|alter|dreckiger|elender|verdammter)\b")  # "…, du Made!"
# a prefix standing alone at the end of its clause belongs to a separable verb: "Ich leite sie an." is anleiten, not leiten
PREF = set('ab an auf aus bei ein fest fort her heraus herein herum herunter hervor hin hinaus hinein hinunter hinzu los mit nach nieder raus rein rum runter statt teil um vor voran voraus vorbei weg weiter wieder zu zurecht zurück zusammen durch über unter'.split())
BAD_EN = re.compile(r"\b(n-word|rap(ing|ist)\w*|beat (him|her|me|his|up)|drunk\w*|spank\w*|bomb\w*|hostage\w*|abus\w*|fuck\w*|shit\w*|bitch\w*|whore\w*|ass|asshole|sex\w*|naked|nude|rape\w*|suicide|murder\w*|kill\w*|corpse\w*|nazi\w*|hitler|jew\w*|nigger\w*|negro\w*|gay|lesbian|penis|vagina|dick|porn\w*|terroris\w*|muslim\w*|islam\w*|god|jesus|bible|drugs|cocaine|heroin|stupid|idiot\w*|ugly|damn|hell|torture\w*|slave\w*|abortion\w*|trump|putin|obama)\b", re.I)
IRR = {}
for row in '''be:am,is,are,was,were,been,being have:has,had,having do:does,did,done,doing go:goes,went,gone say:said see:saw,seen get:got,gotten make:made
know:knew,known think:thought take:took,taken come:came want:wanted give:gave,given tell:told find:found feel:felt leave:left put:put bring:brought
begin:began,begun keep:kept hold:held write:wrote,written stand:stood hear:heard let:let mean:meant meet:met run:ran pay:paid sit:sat speak:spoke,spoken
lie:lay,lain,lying lead:led read:read grow:grew,grown lose:lost fall:fell,fallen send:sent build:built understand:understood draw:drew,drawn break:broke,broken
spend:spent cut:cut rise:rose,risen drive:drove,driven buy:bought wear:wore,worn choose:chose,chosen eat:ate,eaten sleep:slept sing:sang,sung swim:swam,swum
drink:drank,drunk fly:flew,flown forget:forgot,forgotten throw:threw,thrown catch:caught teach:taught win:won sell:sold fight:fought ride:rode,ridden
shake:shook,shaken steal:stole,stolen hide:hid,hidden bite:bit,bitten blow:blew,blown freeze:froze,frozen tear:tore,torn wake:woke,woken dig:dug hang:hung
shoot:shot shut:shut sink:sank,sunk stick:stuck strike:struck sweep:swept swing:swung bend:bent lend:lent seek:sought shine:shone spread:spread burn:burnt
dream:dreamt learn:learnt smell:smelt spell:spelt spill:spilt spoil:spoilt can:could may:might will:would shall:should child:children man:men woman:women
foot:feet tooth:teeth mouse:mice goose:geese person:people knife:knives life:lives wife:wives leaf:leaves half:halves shelf:shelves wolf:wolves thief:thieves
ring:rang,rung feed:fed bleed:bled breed:bred weep:wept creep:crept leap:leapt kneel:knelt lay:laid set:set hit:hit hurt:hurt cost:cost cast:cast
deal:dealt slide:slid spin:spun spit:spat split:split sting:stung swear:swore,sworn tread:trod,trodden wind:wound bind:bound grind:ground cling:clung
flee:fled forgive:forgave,forgiven forbid:forbade,forbidden overcome:overcame withdraw:withdrew,withdrawn undertake:undertook,undertaken arise:arose,arisen
burst:burst light:lit prove:proven quit:quit sew:sewn show:shown shrink:shrank,shrunk speed:sped spring:sprang,sprung stink:stank,stunk stride:strode
swell:swollen become:became mistake:mistook,mistaken overtake:overtook,overtaken die:dying tie:tying
good:better,best bad:worse,worst far:further,farther little:less,least much:more,most many:more,most'''.split():
    base, forms = row.split(':')
    for f in forms.split(','): IRR.setdefault(f, set()).add(base)
SKIP_GLOSS = set('to a an the of or and sb sth something someone somebody one s oneself etc e g in on at for with by as be usually especially often also used form kind type sort certain very more'.split())


def stems(t):
    t = t.lower(); out = {t} | IRR.get(t, set())
    for a, b in (('ies', 'y'), ('ied', 'y'), ('es', ''), ('s', ''), ('ed', ''), ('ed', 'e'), ('ing', ''), ('ing', 'e'), ('er', ''), ('er', 'e'), ('est', ''), ('ly', '')):
        if t.endswith(a) and len(t) - len(a) >= 3: out.add(t[:-len(a)] + b)
    for x in list(out):
        if len(x) > 4 and x[-1] == x[-2]: out.add(x[:-1])
    return out


def senses(eng):
    """[[set of words that must all appear], ...] for every meaning, the main one first"""
    out = []
    for si, part in enumerate(str(eng).split(';')[:3]):
        for g in re.sub(r'\([^)]*\)', ' ', part).split(','):
            ws = [w.lower() for w in re.findall(r"[A-Za-z]+", g)]
            core = [w for w in ws if w not in SKIP_GLOSS] or [w for w in ws if w not in ('to', 'a', 'an', 'the')]
            if core and len(core) <= 3: out.append((si, core))
    return out


d = json.load(open(DICT, encoding='utf-8')); W = d['words']
for e in W:  # forget what this script added before
    if len(e) > 10:
        if e[10]: e[8] = e[9] = ''
        del e[10:]
        while len(e) > 6 and e[-1] == '': e.pop()

# ---- which words can a written form belong to?
low, cap = collections.defaultdict(set), collections.defaultdict(set)
split = collections.defaultdict(set)  # separable verbs: (finite form, prefix) -> entries
def add(form, i, noun):
    for f in str(form).split(' / '):
        f = f.strip()
        if f and ' ' not in f: (cap if noun else low)[f if noun else f.lower()].add(i)
for i, e in enumerate(W):
    w, pos = e[0], e[1]
    if pos == 'n':
        add(w, i, True); add(e[3], i, True); add(e[4], i, True)
        if e[3] and e[3][-1] not in 'ns': add(e[3] + 'n', i, True)
    else:
        b = re.sub(r'^sich\s+', '', w); add(b, i, False)
        if pos == 'v' and len(e) > 6 and e[6]:
            pr, pa, pe, sep = (e[6].split('|') + ['', '', '', ''])[:4]; part = pe.split(' ')[-1] if pe else ''
            add(part, i, False)
            pre = pr.replace('sich', '').split()
            if sep == '1' and len(pre) == 2:
                px = pre[1]; stem = b[len(px):]
                past = pa.replace('sich', '').split()
                fin = {pre[0], stem, re.sub(r'e?n$', 'e', stem), re.sub(r'e?n$', 'st', stem), re.sub(r'e?n$', 't', stem)} | ({past[0], past[0] + 'n', past[0] + 'en'} if past else set())
                for f in fin: split[(f.lower(), px)].add(i)
                add(px + 'zu' + stem, i, False)
            else:
                st = re.sub(r'e?n$', '', b)
                for f in (pr.replace('sich', '').strip(), pa.replace('sich', '').strip(), st + 'e', st + 'st', st + 't', st + 'en'): add(f, i, False)
                pp = pa.replace('sich', '').strip()
                if pp: add(pp + ('n' if pp.endswith('e') else 'en'), i, False); add(pp + 'st', i, False)
        if pos == 'a':
            base = [b] + ([x.replace('am ', '') for x in e[7].split('|')] if len(e) > 7 and e[7] else [])
            for x in base:
                x = re.sub(r'en$', '', x) if x.endswith('sten') else x
                for end in ('', 'e', 'en', 'er', 'es', 'em'): add(x + end, i, False)
for f, v in d['forms'].items():
    if ' ' in f: continue
    i = v[0]; (cap if W[i][1] == 'n' else low)[f[:1].upper() + f[1:] if W[i][1] == 'n' else f].add(i)

rank = {}
for i, e in enumerate(W): rank.setdefault(e[0].lower(), i)
def seldom(tok):  # how rare a word of the sentence is (frequency rank); unknown words (names, rare ones) count as rare
    r = [i for i in low.get(tok.lower(), ())] + [i for i in cap.get(tok, ())]
    return min(r) if r else 14000

# ---- sentences
def read(name):
    with bz2.open(os.path.join(DIR, name), 'rt', encoding='utf-8') as f:
        for l in f: yield l.rstrip('\n').split('\t')
links = collections.defaultdict(list)
for a, b in read('deu-eng_links.tsv.bz2'): links[int(a)].append(int(b))
de = {}
for row in read('deu_sentences.tsv.bz2'):
    n, t = int(row[0]), row[2].strip()
    if n not in links or not 12 <= len(t) <= 85 or t[-1] not in '.!?' or not t[0].isupper(): continue
    if re.search(r'[.!?].+[.!?]$', t) or re.search(r'["„“»«()\[\]/…]|\d{3,}|--', t) or OLD.search(t) or BAD_DE.search(t) or INSULT.search(t) or HARM.search(t) or re.match(r'Wie haben ein', t): continue
    if 3 <= len(WORD.findall(t)) <= 13: de[n] = t
need = {e for n in de for e in links[n]}
en = {}
for row in read('eng_sentences.tsv.bz2'):
    n = int(row[0])
    if n in need:
        t = row[2].strip()
        if 8 <= len(t) <= 110 and not BAD_EN.search(t) and not re.search(r'["“”()\[\]]', t): en[n] = t
print('usable German sentences:', len(de), '| English:', len(en))

gl = [senses(e[5]) for e in W]
cands = collections.defaultdict(list)
for n, t in de.items():
    ens = [en[x] for x in links[n] if x in en]
    if not ens: continue
    eng = min(ens, key=lambda x: (abs(len(x) - len(t)), x)); est = set().union(*(stems(x) for x in re.findall(r"[A-Za-z]+", eng)))
    found, spans = {}, list(WORD.finditer(t)); toks = [m.group() for m in spans]
    # clause number of every word, and the lone prefix that ends the clause (if any)
    clause, c, tail = [], 0, {}
    for k, m in enumerate(spans):
        clause.append(c); after = t[m.end():m.end() + 2]
        if not after.strip() or after[0] in ',;:.!?' or (k + 1 < len(toks) and toks[k + 1].lower() in ('und', 'oder', 'aber')):
            if toks[k] in PREF: tail[c] = k
            c += 1
    for k, x in enumerate(toks):
        ids = set(cap.get(x, ())) | (set(low.get(x.lower(), ())) if not x[0].isupper() or k == 0 else set())
        end = tail.get(clause[k])
        if end is not None:
            if k < end:
                sep = split.get((x.lower(), toks[end]), set()); ids = {i for i in ids if W[i][1] != 'v'} | sep
            elif k == end: ids = set()  # the prefix itself is not the preposition
        # "Warum verletzt du mich?" is the verb, not the adjective verletzt: good enough only when nothing better is there
        verb = any(W[i][1] == 'v' for i in ids) and k < len(toks) - 1
        for i in ids: found.setdefault(i, (k, verb and W[i][1] == 'a' and W[i][0].lower() == x.lower()))
    if not found: continue
    ranks = sorted((seldom(x) for x in toks), reverse=True)
    for i, (k, asverb) in found.items():
        if len(W[i][0]) < 2: continue
        hit = next((si for si, core in gl[i] if all(stems(c) & est for c in core)), None)
        if hit is None: continue
        others = ranks[1] if ranks and ranks[0] >= i and len(ranks) > 1 else ranks[0]
        sc = (12 if asverb else 0) + (8 if GRIM.search(t) else 0) + abs(len(toks) - 6) * 1.6 + others / 900 + hit * 9 + (2.5 if re.search(r'\b(Tom|Maria|Mary|Johannes|Boston)\b', t) else 0) + max(0, len(t) - 55) * 0.25 + (1 if t[-1] == '!' else 0) + (1.5 if len(toks) < 4 else 0)
        cands[i].append((sc, n, t, eng))

used, uses = collections.Counter(), 0
stats = collections.Counter()
for i, e in enumerate(W):
    best = sorted(cands.get(i, ()))
    picks, seen = [], []
    want = 3 if i < MORE_TO else 1
    for sc, n, t, g in best[:400]:
        if len(picks) >= want: break
        if used[n] >= 2 or (sc > 26 and picks): continue
        ws = {x.lower() for x in WORD.findall(t)}
        if any(len(ws & s) / len(ws | s) > 0.4 for s in seen) or any(g == p[1] for p in picks): continue  # not three times nearly the same sentence
        picks.append([t, g, n]); seen.append(ws); used[n] += 1
    old = len(e) > 9 and e[8] and e[9]
    part = old and (not re.match(r'[A-ZÄÖÜ„»]', e[8]) or e[8].rstrip()[-1:] not in '.!?“«"' or re.search(r'\.\.\.|…|\(|\[', e[8]))  # only a fragment: a whole sentence is better
    if old: stats['had one'] += 1
    if not picks: continue
    while len(e) < 10: e.append('')
    if old and not part and len(e[8]) <= 75:
        more = picks[:2]; e.append(0)
    else:
        stats['replaced a fragment' if part else 'replaced a long one' if old else 'new'] += 1
        e[8], e[9] = picks[0][:2]; e.append(picks[0][2]); more = picks[1:3]
    if more and i < MORE_TO: e.append(more); stats['extra sentences'] += len(more)
src = re.sub(r'; example sentences:.*$', '', d['src'])
d['src'] = src + '; example sentences: Wiktionary and Tatoeba (tatoeba.org, CC BY 2.0 FR; the number after a sentence is its address there)'
with open(OUT, 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, separators=(',', ':'))
tot = sum(1 for e in W if len(e) > 9 and e[8] and e[9])
print(dict(stats)); print('words with a sentence:', tot, 'of', len(W))
for lo, hi in ((0, 1000), (1000, 3000), (3000, 6000), (6000, 12000), (12000, len(W))): print(' rank', lo, hi, sum(1 for e in W[lo:hi] if len(e) > 9 and e[8] and e[9]), '/', hi - lo)
print('size', round(os.path.getsize(OUT) / 1e6, 2), 'MB')
