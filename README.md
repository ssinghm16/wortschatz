# Mein Wortschatz

A German vocabulary and grammar app for learners (A1 to C1) that runs in the browser, installs
on iPhone, iPad, Android and desktop, and works offline. No account, no subscription and no
paid service is needed.

**Use it:** https://ssinghm16.github.io/wortschatz/

- Look up words: article, plural, forms, separable verbs, example sentences. A built-in
  dictionary of about 22,600 words works offline, about 13,900 of them with example sentences
  (*More sentences with this word*); you can also type in your own words.
- **One path a day:** learn 3 new things, say 3 out loud, use one sentence pattern. Two numbers grow:
  what you understand and what you can say.
- **Two designs:** a glass one and the older one. Settings, first line *Design*, switches; words and progress stay the same.
- **Library by color:** nine topics, each with its own color and a small German sign (*ge…t*, *der*, *den*, *1 2 3*).
  One card at a time with Back and Next, a swipe or the arrow keys; long explanations open on a tap.
- **Learn 3, then test them:** a word, a sentence and a quick code to look at first, then questions about
  exactly these three. What you miss comes back; what you know fills your collection. No streaks.
- **Quick codes:** 40 small signs that tell you something at once (*-ung* is die, *ge-...-t* is the past).
- **Sie or du:** 42 situations, each said to a boss, a colleague and a friend.
- **Build a sentence** by swiping its parts (office, CAD, pumps, friends): 1,241 reviewed sentences, 2,611 with endings.
- **Tip of the day**, picked from your own mistakes: guess, see why, use it somewhere else.
- **Learn today:** a five-minute session made from your words, a trick ("-ung is always die"), what to
  say when something happens, a mistake to fix, a one-minute read and a sentence to write.
- **Spoken German:** 137 things people really say (*Nee. Passt schon. Ich bin gleich da.*), each with the
  neutral version, an example and who you can say it to. **How to learn:** 24 short tips.
- **Flashcards** to look at: word, sentence, meaning; by hand or changing by themselves. On a PC
  (Chrome, Edge) a small card can stay on top of your other programs.
- **Translate** both ways: with your AI, with the browser's own offline translator where it has one,
  and always word by word from the built-in dictionary.
- 100 tricks, 72 "when this happens, say that" situations, 90 common mistakes and 36 short reads,
  all offline.
- Review with spaced repetition (FSRS), drills, comparison and verb-form practice.
- Grammar: 67 lessons A1 to C1, grammar cards, cheat sheets, word-order practice, 742 phrases
  (the 118 most useful ones first).
- Check your sentences: free LanguageTool check, plus a full explanation if you connect an AI.
- Your data stays on your device (IndexedDB). Backup and restore as a JSON file. Optional sync
  between your devices through one secret Gist in your own free GitHub account.
- AI without any key: **Ask ChatGPT** opens ChatGPT with the request already sent (free, no
  account needed); copy its answer, tap **Paste the answer**, and the app uses it. Claude,
  Gemini and Copilot work the same way with one paste.
- Optional AI that answers by itself (your own key): Gemini (free tier), ChatGPT or Claude
  (paid per use), tried in your order.
- iPhone and iPad widgets through the free Scriptable app: see [widgets/](widgets/README.md).

## Update it

The app looks for a new version when you open it or come back to it, and shows **Update now**. By hand: Settings →
**Check for an update**. Your words stay.

## Install it

| Device | How |
|---|---|
| iPhone, iPad | Open the link in **Safari** → Share → **Add to Home Screen**. Open the new icon once while online and wait for "Ready to use offline". From then on, use the icon: it keeps its own storage, separate from Safari. |
| Android | Open the link in **Chrome** → ⋮ menu → **Install app** (or *Add to Home screen*). Samsung Internet: menu → *Add page to* → *Home screen*. |
| Windows, Mac, Linux | Open the link in **Chrome** or **Edge** → install icon in the address bar (or menu → *Install Mein Wortschatz*). Safari on Mac: File → *Add to Dock*. Firefox works in a normal tab. |

Full colours need iOS/iPadOS 17.5 or newer, or a current Chrome, Edge or Firefox. Older
browsers get a simpler colour scheme.

## Share it

- **With a friend:** they open the web app. It starts empty and keeps its own words; nothing is shared between copies.
- **With a teacher:** `teacher.html` (published at `/lehrer/`) needs no install and no account. It turns a typed list, a PDF with text or a Word file into a link that adds the words, and it shows a learner's report when the learner sends one. Everything travels inside the link; nothing is stored on a server.
- Sentence patterns, topics, quick codes, Sie-or-du situations, tips and "when do I say it" notes come from `content/build.json`, `packs.json`, `codes.json`, `ways.json`, `moves.json` and `use.json` (`tools/make_build.py`, then `tools/merge_content.py --write`).

## Your data

- **Backup:** Settings → Your data → *Download a backup (.json)*. **Restore:** *Restore a
  backup*: the app shows what will change and asks before it changes anything. Restoring
  merges: words you changed more recently on this device are kept.
- **Moving from the version inside Claude:** Settings → *Copy all my words* there, then *Paste my
  words* here (or use a backup file).
- **Sync:** Settings → *Sync between your devices*. See [PUT-IT-ONLINE.md](PUT-IT-ONLINE.md#5-sync-between-devices).
- Browsers can clear website data (for example when you delete website data, remove the app,
  or the device runs out of space). Keep a backup now and then, or turn on sync.

## Build and run it yourself

Needs only **Python 3.8 or newer** (standard library; no packages to install).

```sh
python tools/build_site.py                      # builds docs/ from index.html + data files
python -m http.server 8000 --directory docs     # then open http://localhost:8000/
```

The service worker also runs on `localhost`, so offline mode can be tested locally
(DevTools → Network → Offline).

| Task | Command |
|---|---|
| After changing lessons in `grammar/` or `content/` | `python tools/merge_content.py --write`, then raise `DATA_V` in `index.html`, then build |
| After changing `index.html` | `python tools/build_site.py` |
| Redraw the icons (only if their design changes) | `pip install -r requirements-icons.txt`, then `python tools/build_site.py --icons` |
| Rebuild the dictionary (optional) | see below |

`docs/` is the published site and is committed, so the repository builds the same output
on any machine (the build is deterministic: same input, same files, same service-worker version).

### Rebuilding the built-in dictionary (optional)

`dict.json` is committed; rebuilding is only needed for a newer Wiktionary snapshot.
Download (separately, about 1 GB): `kaikki.org-dictionary-German.jsonl.gz` from
https://kaikki.org/dictionary/German/ and `de_50k.txt` from
https://github.com/hermitdave/FrequencyWords (content/2018/de/). Then:

```sh
python -I tools/build_dict.py kaikki.org-dictionary-German.jsonl.gz de_50k.txt dict.json 22000 6000
python tools/dict_check.py dict.json Haus,fahren,aufräumen
```

Then add the example sentences. Download three files from
https://downloads.tatoeba.org/exports/per_language/ (about 41 MB: `deu/deu_sentences.tsv.bz2`,
`eng/eng_sentences.tsv.bz2`, `deu/deu-eng_links.tsv.bz2`) into one folder and run:

```sh
python -I tools/add_sentences.py dict.json <folder>
```

`tools/conj.js` builds all verb forms; the same text stands in `index.html` between the `conj` marks.
Check it with `node tools/test_conj.mjs <kaikki file> dict.json`.

Raise `DATA_V` in `index.html` afterwards.

## Deploy

GitHub Pages, free: repository **Settings → Pages → Deploy from a branch → `main` / `docs`**.
Step-by-step, including other free hosts: [PUT-IT-ONLINE.md](PUT-IT-ONLINE.md).

## Folder map

| Path | What |
|---|---|
| `index.html` | The whole app (HTML, CSS, JavaScript). The same file also runs as a claude.ai artifact. |
| `dict.json`, `grammar.json`, `extras.json` | Built-in dictionary and lesson content |
| `grammar/`, `content/` | Lesson sources, merged into `grammar.json` / `extras.json` by `tools/merge_content.py` |
| `tools/` | `build_site.py` (site build), `merge_content.py`, `build_dict.py`, `dict_check.py` |
| `assets/icons/` | App icons (the build copies them) |
| `docs/` | Built site for GitHub Pages (do not edit by hand) |
| `widgets/` | Scriptable widget for iPhone/iPad |
| `ARCHITECTURE.md` | How it works, limits, costs and quotas, maintenance |
| `TESTING.md` | Test checklist and results |

## Licence

Code and lesson content: MIT (see [LICENSE](LICENSE)). The built-in dictionary is adapted from
Wiktionary and shared under CC BY-SA 4.0. Details: [THIRD-PARTY.md](THIRD-PARTY.md).
