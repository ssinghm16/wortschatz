import json, re, sys, unicodedata
d = json.load(open(sys.argv[1], encoding='utf-8'))
def fold(s):
    s = s.lower(); s = re.sub('ä|ae', 'a', s); s = re.sub('ö|oe', 'o', s); s = re.sub('ü|ue', 'u', s); s = s.replace('ß', 'ss')
    s = unicodedata.normalize('NFD', s); s = re.sub('[\u0300-\u036f]', '', s); return re.sub(r'\s+', ' ', s).strip()
W = d['words']; ix = {}; en = {}; ixl = {}
for i, e in enumerate(W):
    ixl.setdefault(e[0].lower(), []).append(i)
    ix.setdefault(fold(e[0]), i)
    for g in re.split('[;,]', e[5] if len(e) > 5 else ''):
        t = re.sub(r'^\s*(to|a|an|the)\s+', '', re.sub(r'\([^)]*\)', '', g), flags=re.I).strip().lower()
        if t and len(t.split()) <= 3: en.setdefault(t, i)
def find(q):
    b = re.sub(r'^(der|die|das|den|dem|des|ein|eine)\s+', '', q.strip(), flags=re.I); k = fold(b)
    lo = b.lower()
    if lo in ixl:
        L = ixl[lo]; ex = [i for i in L if W[i][0] == b]
        return 'exact', (ex or L)[0], ''
    if lo in d['forms']: f = d['forms'][lo]; return 'form', f[0], d['fdesc'][f[1]]
    if k in ix: return 'folded', ix[k], ''
    ek = re.sub(r'^(to|a|an|the)\s+', '', b.lower())
    if ek in en: return 'english', en[ek], ''
    return None
print('TOP:', ', '.join(e[0] for e in W[:60]))
print('TAIL sample:', ', '.join(e[0] for e in W[-8:]))
for q in sys.argv[2].split(','):
    r = find(q)
    if not r: print(f'{q:12} -> NOT FOUND'); continue
    how, i, note = r; e = W[i]
    print(f'{q:12} -> {how:7} #{i+1:<6} {e[:8]} {note}')
