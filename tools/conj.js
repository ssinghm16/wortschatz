// Every verb form from the three main forms ("versucht", "versuchte", "hat versucht"): offline, no AI.
// The same text stands in index.html (between the "conj" marks) and in the word widget. Check it with tools/test_conj.mjs.
const CJ = { sein: ['bin', 'bist', 'ist', 'sind', 'seid', 'sind'], haben: ['habe', 'hast', 'hat', 'haben', 'habt', 'haben'], werden: ['werde', 'wirst', 'wird', 'werden', 'werdet', 'werden'], wissen: ['weiß', 'weißt', 'weiß', 'wissen', 'wisst', 'wissen'], tun: ['tue', 'tust', 'tut', 'tun', 'tut', 'tun'],
  können: ['kann', 'kannst', 'kann', 'können', 'könnt', 'können'], müssen: ['muss', 'musst', 'muss', 'müssen', 'müsst', 'müssen'], dürfen: ['darf', 'darfst', 'darf', 'dürfen', 'dürft', 'dürfen'], mögen: ['mag', 'magst', 'mag', 'mögen', 'mögt', 'mögen'], wollen: ['will', 'willst', 'will', 'wollen', 'wollt', 'wollen'], sollen: ['soll', 'sollst', 'soll', 'sollen', 'sollt', 'sollen'] };
const CJ2 = { sein: 'wäre', haben: 'hätte', werden: 'würde', wissen: 'wüsste', können: 'könnte', müssen: 'müsste', dürfen: 'dürfte', mögen: 'möchte', wollen: 'wollte', sollen: 'sollte' }; // own "would" forms that people really use; all others take würde
const CJ_MODAL = ['können', 'müssen', 'dürfen', 'mögen', 'wollen', 'sollen'];
const CJ_ES = /^(donnern|regnen|schneien|hageln|blitzen|nieseln|dämmern|gewittern)$/, CJ_3 = /^(stattfinden|passieren|geschehen|gelingen|misslingen|dauern|vorkommen|entstehen|bestehen aus)$/;
const CJ_WHO = ['ich', 'du', 'er/sie/es', 'wir', 'ihr', 'sie/Sie'];
function conj(word, present, past, perfect, dative) {
  const tidy = x => String(x || '').replace(/\([^)]*\)/g, ' ').split(/[;,]| \/ /)[0].replace(/\s+/g, ' ').trim();
  const refl = /^sich\s/.test(word), inf = String(word).replace(/^sich\s+/, '').trim(), noSich = x => tidy(x).replace(/\bsich\b/g, '').replace(/\s+/g, ' ').trim();
  const [er, ...pt] = noSich(present).split(' '), [prt] = noSich(past).split(' '), perf = noSich(perfect).split(' '), part = pt.join(' '), glued = pt.join('');
  if (!er || !prt || perf.length < 2 || / /.test(inf) || !/n$/.test(inf) || (part && !inf.startsWith(glued))) return null;
  const aux = /^(ist|sein)/.test(perf[0]) ? 'sein' : 'haben', pp = perf.slice(1).join(' '), base = inf.slice(glued.length);
  const stem = /(el|er)n$/.test(base) ? base.slice(0, -1) : base.replace(/e?n$/, ''), own = Object.keys(CJ).find(k => base.endsWith(k) && er.endsWith(CJ[k][2]) && (base === k || er === base.slice(0, -k.length) + CJ[k][2]));
  let pres, same = false;
  if (own) { const pre = base.slice(0, -own.length); pres = CJ[own].map(f => pre + f); }
  else {
    same = er === stem + 'et'; const t = /t$/.test(stem), root = er.replace(/t$/, ''); // same: the e of arbeitet, findet, zeichnet
    const du = same ? stem + 'est' : /[sßzx]t$/.test(er) ? er : (t && !/et$/.test(er) ? er : root) + 'st';
    const ich = /eln$/.test(base) ? stem.slice(0, -2) + 'le' : stem + 'e';
    pres = [ich, du, er, base, stem + (same || /[td]$/.test(stem) ? 'et' : 't'), base];
  }
  const pa = /e$/.test(prt) ? [prt, prt + 'st', prt, prt + 'n', prt + 't', prt + 'n'] : [prt, prt + (/([td]|[sßzx])$/.test(prt) ? 'est' : 'st'), prt, prt + 'en', prt + (/[td]$/.test(prt) ? 'et' : 't'), prt + 'en'];
  const self = dative ? ['mir', 'dir', 'sich', 'uns', 'euch', 'sich'] : ['mich', 'dich', 'sich', 'uns', 'euch', 'sich'];
  const put = (v, i, end) => [v, refl ? self[i] : '', end].filter(Boolean).join(' '), main = (a, end) => a.map((v, i) => put(v, i, end));
  const k2 = CJ2[base] && !part ? CJ2[base] : '', wurde = ['würde', 'würdest', 'würde', 'würden', 'würdet', 'würden'];
  const kon = k2 ? [k2, k2 + 'st', k2, k2 + 'n', k2 + 't', k2 + 'n'].map((v, i) => put(v, i, '')) : main(wurde, inf);
  // the command: nimm, gib, lies (e becomes i), but fahr, lauf (a stays)
  let imp = null;
  if (!CJ_MODAL.includes(own || '') && !CJ_ES.test(inf) && !CJ_3.test(inf)) {
    const e2i = !own && /e[^aeiouäöü]*$/.test(stem) && !/(el|er)$/.test(stem) && /i/.test(pres[1]) && !/i[^aeiouäöü]*$/.test(stem), cut = /[sßzx]$/.test(stem) ? pres[1].replace(/t$/, '') : /[sßzx]t$/.test(stem) ? pres[1] : pres[1].replace(/st$/, '');
    const du = own === 'sein' ? 'sei' : own === 'haben' ? base.slice(0, -2) : own === 'werden' ? base.slice(0, -1) : own === 'wissen' ? base.slice(0, -1) : own === 'tun' ? base.slice(0, -1) : e2i ? cut : /eln$/.test(base) ? pres[0] : /ern$/.test(base) ? stem + 'e' : same || /([td]|ig|ier)$/.test(stem) ? stem + 'e' : stem;
    imp = [put(du, 1, part), put(pres[4], 4, part), [own === 'sein' ? 'seien' : base, 'Sie', refl ? self[5] : '', part].filter(Boolean).join(' ')];
  }
  return { aux, part, pp, only: CJ_ES.test(inf) ? [2] : CJ_3.test(inf) ? [2, 5] : null, pres: main(pres, part), past: main(pa, part), perf: main(CJ[aux], pp), plus: main(aux === 'sein' ? ['war', 'warst', 'war', 'waren', 'wart', 'waren'] : ['hatte', 'hattest', 'hatte', 'hatten', 'hattet', 'hatten'], pp), fut: main(CJ.werden, inf), kon, imp };
}
