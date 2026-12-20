"""Write content/tenses.json: 4 sentences, each from A1 to C1 and in 6 tenses, cut into slots (Learn > Sentence building).
Order of the tenses everywhere: Präsens, Präteritum, Perfekt, Plusquamperfekt, Futur I, Konjunktiv II.
A part is (slot, text, role); a text is one string, or 6 strings when the tense changes it ('' = the slot is empty in that tense)."""
import io, json, os

C = ('C', '', '')
weil = ['weil'] * 5 + ['wenn']
Weil = ['Weil'] * 5 + ['Wenn']
hab = lambda a, b, c: [a, b, b, b, a, c]   # in a weil clause people keep the short past: hatte, war
ich = ('P1', 'Ich', 'subject')


def tail(now, past, would): return [now, past, past, past, now, would]
def en(forms, rest, front=None): return [(f + ' ' if f else '') + m + r for f, m, r in zip(front or [''] * 6, forms, rest if isinstance(rest, list) else [rest] * 6)]


koch1 = ('V1', ['koche', 'kochte', 'habe', 'hatte', 'werde', 'würde'], 'verb')
koch2 = ('V2', ['', '', 'gekocht', 'gekocht', 'kochen', 'kochen'], '')
fahr1 = ('V1', ['fahre', 'fuhr', 'bin', 'war', 'werde', 'würde'], 'verb')
fahr2 = ('V2', ['', '', 'gefahren', 'gefahren', 'fahren', 'fahren'], '')
ruf1 = ('V1', ['rufe', 'rief', 'habe', 'hatte', 'werde', 'würde'], 'verb')
ruf2 = ('V2', ['an', 'an', 'angerufen', 'angerufen', 'anrufen', 'anrufen'], '')
muss1 = ('V1', ['muss', 'musste', 'habe', 'hatte', 'werde', 'müsste'], 'verb')
muss2 = ('V2', ['arbeiten', 'arbeiten', 'arbeiten müssen', 'arbeiten müssen', 'arbeiten müssen', 'arbeiten'], '')
suppe, freunde = ('MF', 'eine Suppe', 'object (acc.)'), ('MF', 'für meine Freunde', 'complement')
zug, berlin = ('MF', 'mit dem Zug', 'manner'), ('MF', 'nach Berlin', 'place')
chef, woende, mich = ('MF', 'den Chef', 'object (acc.)'), ('MF', 'am Wochenende', 'time'), ('MF', 'ich', 'subject')

COOK = ["I'm cooking", 'I cooked', 'I cooked', 'I had cooked', 'I will cook', 'I would cook']
GO = ["I'm going", 'I went', 'I went', 'I had gone', 'I will go', 'I would go']
CALL = ["I'm calling", 'I called', 'I called', 'I had called', 'I will call', 'I would call']
MUST = ['I have to', 'I had to', 'I had to', 'I had had to', 'I will have to', 'I would have to']

STORIES = [
    ('kochen', 'Ich koche eine Suppe', 'A regular verb, Perfekt with haben', [
        ('A1', [ich, koch1, suppe, koch2], en(COOK, ' soup.')),
        ('A2', [ich, koch1, freunde, suppe, koch2], en(COOK, ' soup for my friends.')),
        ('B1', [ich, koch1, suppe, koch2, C, ('K', weil, ''), ('NMF', 'meine Freunde Hunger', ''), ('NV', hab('haben', 'hatten', 'hätten'), '')],
         en(COOK, [' soup because my friends ' + x for x in ('are', 'were', 'were', 'were', 'are')] + [' soup if my friends were'])),
        ('B2', [('K', ['Obwohl'] * 5 + ['Auch wenn'], ''), ('NMF', 'ich wenig Zeit', ''), ('NV', hab('habe', 'hatte', 'hätte'), ''), C, koch1, mich, freunde, suppe, koch2],
         en(COOK, ' soup for my friends.', ['Although I have little time,', 'Although I had little time,', 'Although I had little time,', 'Although I had little time,', 'Although I have little time,', 'Even if I had little time,'])),
        ('C1', [('P1', 'Statt essen zu gehen', 'manner'), C, koch1, mich, freunde, suppe, koch2, C, ('K', 'die', ''), ('NMF', 'allen', ''), ('NV', ['schmeckt', 'schmeckte', 'geschmeckt hat', 'schmeckte', 'schmecken wird', 'schmecken würde'], '')],
         en(COOK, [' soup for my friends that everyone ' + x + '.' for x in ('likes', 'liked', 'liked', 'liked', 'will like', 'would like')], ['Instead of eating out,'] * 6)),
    ]),
    ('fahren', 'Ich fahre nach Berlin', 'Movement from A to B, Perfekt with sein', [
        ('A1', [ich, fahr1, berlin, fahr2], en(GO, ' to Berlin.')),
        ('A2', [ich, fahr1, zug, berlin, fahr2], en(GO, ' to Berlin by train.')),
        ('B1', [ich, fahr1, zug, berlin, fahr2, C, ('K', weil, ''), ('NMF', 'ich dort einen Termin', ''), ('NV', hab('habe', 'hatte', 'hätte'), '')],
         en(GO, tail(' to Berlin by train because I have an appointment there.', ' to Berlin by train because I had an appointment there.', ' to Berlin by train if I had an appointment there.'))),
        ('B2', [('K', Weil, ''), ('NMF', 'das Auto kaputt', ''), ('NV', hab('ist', 'war', 'wäre'), ''), C, fahr1, mich, zug, berlin, fahr2],
         en(GO, ' to Berlin by train.', tail('Because the car is broken,', 'Because the car was broken,', 'If the car were broken,'))),
        ('C1', [('K', ['Da'] * 5 + ['Wenn'], ''), ('NMF', 'der Flug', ''), ('NV', ['gestrichen wird', 'gestrichen wurde', 'gestrichen wurde', 'gestrichen worden war', 'gestrichen wird', 'gestrichen würde'], ''), C, fahr1, mich, zug, berlin, fahr2, C, ('K', 'um', ''), ('NMF', 'den Termin nicht', ''), ('NV', 'zu verpassen', '')],
         en(GO, ' to Berlin by train so as not to miss the appointment.', ['As the flight is being cancelled,', 'As the flight was cancelled,', 'As the flight was cancelled,', 'As the flight had been cancelled,', 'As the flight is being cancelled,', 'If the flight were cancelled,'])),
    ]),
    ('anrufen', 'Ich rufe den Chef an', 'A separable verb: an splits off and comes back', [
        ('A1', [ich, ruf1, chef, ruf2], en(CALL, ' the boss.')),
        ('A2', [ich, ruf1, chef, ('MF', 'wegen der Rechnung', 'reason'), ruf2], en(CALL, ' the boss about the invoice.')),
        ('B1', [ich, ruf1, chef, ruf2, C, ('K', weil, ''), ('NMF', 'die Maschine nicht', ''), ('NV', ['funktioniert', 'funktionierte', 'funktioniert hat', 'funktioniert hatte', 'funktioniert', 'funktionieren würde'], '')],
         en(CALL, [' the boss because the machine ' + x for x in ("isn't working.", "wasn't working.", "wasn't working.", "hadn't been working.", "isn't working.")] + [" the boss if the machine weren't working."])),
        ('B2', [('K', Weil, ''), ('NMF', 'der Fehler wieder', ''), ('NV', ['auftritt', 'auftrat', 'aufgetreten ist', 'aufgetreten war', 'auftritt', 'auftreten würde'], ''), C, ruf1, mich, chef, ruf2],
         en(CALL, ' the boss.', ['Because the error is occurring again,', 'Because the error occurred again,', 'Because the error occurred again,', 'Because the error had occurred again,', 'Because the error is occurring again,', 'If the error occurred again,'])),
        ('C1', [('P1', 'Ohne lange zu überlegen', 'manner'), C, ruf1, mich, chef, ruf2, C, ('K', 'der', ''), ('NMF', 'sofort eine Lösung', ''), ('NV', ['findet', 'fand', 'gefunden hat', 'gefunden hatte', 'finden wird', 'finden würde'], '')],
         en(CALL, [' the boss, who ' + x + ' a solution straight away.' for x in ('finds', 'found', 'found', 'had found', 'will find', 'would find')], ['Without thinking twice,'] * 6)),
    ]),
    ('arbeiten', 'Ich muss arbeiten', 'A modal verb: two verbs at the end in the Perfekt', [
        ('A1', [ich, muss1, muss2], en(MUST, ' work.')),
        ('A2', [ich, muss1, woende, muss2], en(MUST, ' work at the weekend.')),
        ('B1', [ich, muss1, woende, muss2, C, ('K', weil, ''), ('NMF', 'ein Kollege krank', ''), ('NV', hab('ist', 'war', 'wäre'), '')],
         en(MUST, tail(' work at the weekend because a colleague is ill.', ' work at the weekend because a colleague was ill.', ' work at the weekend if a colleague were ill.'))),
        ('B2', [('K', Weil, ''), ('NMF', 'wir zu wenige Leute', ''), ('NV', hab('haben', 'hatten', 'hätten'), ''), C, muss1, mich, woende, muss2],
         en(MUST, ' work at the weekend.', tail('Because we have too few people,', 'Because we had too few people,', 'If we had too few people,'))),
        ('C1', [('K', ['Obwohl'] * 5 + ['Auch wenn'], ''), ('NMF', 'es mir nicht', ''), ('NV', ['passt', 'passte', 'gepasst hat', 'gepasst hatte', 'passt', 'passen würde'], ''), C, muss1, mich, woende, muss2, C, ('K', 'um', ''), ('NMF', 'das Projekt rechtzeitig', ''), ('NV', 'abzuschließen', '')],
         en(MUST, ' work at the weekend to finish the project on time.', ["Although it doesn't suit me,", "Although it didn't suit me,", "Although it didn't suit me,", "Although it hadn't suited me,", "Although it doesn't suit me,", "Even if it didn't suit me,"])),
    ]),
]
# 'Hunger haben' is 'are hungry' in English
for s in STORIES:
    for lv, parts, e in s[3]:
        if lv == 'B1' and s[0] == 'kochen': e[:] = [x + ' hungry.' for x in e]


def build():
    out = []
    for sid, title, note, levels in STORIES:
        rows = {}
        for lv, parts, e in levels:
            assert len(e) == 6, (sid, lv, len(e))
            six = []
            for n in range(6):
                ps = []
                for slot, text, role in parts:
                    x = text if isinstance(text, str) else text[n]
                    if slot == 'C': ps.append({'t': ',', 's': 'C'})
                    elif x: ps.append({'t': x, 's': slot, 'r': role, **({'ch': 1} if not isinstance(text, str) and x != text[0] else {})})
                six.append({'p': ps, 'en': e[n]})
            rows[lv] = six
        out.append({'id': sid, 't': title, 'note': note, 'lv': rows})
    return out


if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data = build()
    io.open(os.path.join(root, 'content', 'tenses.json'), 'w', encoding='utf-8', newline='\n').write(json.dumps(data, ensure_ascii=False, indent=1) + '\n')
    for s in data:
        for lv, six in s['lv'].items():
            for x in six: print(lv, ' '.join(p['t'] for p in x['p']).replace(' ,', ',') + '.', '|', x['en'])
