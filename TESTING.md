# Test checklist and results

**Passed** = run and passed (where and how is noted). **Not yet tested** = still to do, usually
on a real iPhone or Android phone. Nothing is marked as passed without having been run.

Test setup on 13 December 2026: Windows 11, the built-in Chromium browser of the Claude
desktop app. "Fake servers" means a test copy of the app in which the Gemini, OpenAI, Anthropic,
GitHub and LanguageTool servers are replaced by stand-ins inside the page, so no real key,
account or data was used. "Real build" means the `docs/` folder served by
`python -m http.server`, with its service worker.

## Acceptance tests from the requirements

| # | Test | Result |
|---|---|---|
| 1 | Build from a clean checkout with the documented commands | **Passed**: a fresh `git clone` of github.com/ssinghm16/wortschatz, then `python tools/build_site.py` (Python standard library only), produced files byte-for-byte identical to the committed `docs/`. |
| 2 | Open the deployed app in iPhone Safari and a desktop browser; install it on the iPhone Home Screen | **Desktop passed** (see "Live site" below). **iPhone: not yet tested.** |
| 3 | After the first load, go offline, reopen, create/edit/delete records, close and reopen | **Passed** (real build, desktop): the server was stopped; the app opened from the device copy; a word typed in by hand (Zahnrad) and a dictionary word (Werkzeug) were added, Zahnrad's meaning, genitive and example were edited, Schlüssel was deleted; after a reload, still offline, all three changes were there. **iPhone airplane mode: not yet tested.** |
| 4 | Deploy an update and confirm existing records remain intact | **Passed** (real build, desktop): an origin running the previous version (with a saved word) received the new version: the new service worker took over, old caches were removed, the saved word was still there. |
| 5 | Export data, import it into a fresh instance and confirm integrity | **Passed** (fake servers): backup → restore showed a summary first ("1 new word, 1 story, 7 already up to date…"), applied only on Restore, kept hand-edited fields, dropped a broken story sentence and an invalid field name. **Fresh instance passed** (real build): a backup exported at `localhost:8767` was restored into an empty copy at `127.0.0.1:8767` (a different web address, so separate storage); after a reload both words were there with the edited meaning, genitive and example. |
| 6 | Sync: two devices, offline edits, conflicts | **Passed with fake GitHub**: a deleted word was recorded in `mw-deleted.json`; a second device joining with an old copy of that word did not bring it back, while its own new word was uploaded; with GitHub unreachable the status showed "Offline, 1 to sync" with the reason, and the change uploaded when the connection returned. **With your real GitHub account: not yet tested.** |
| 7 | Widgets: setup, rendering, offline copy, tap-through on a real iPhone | **Logic passed** in Node with a stand-in for Scriptable: small, medium, large and the three lock-screen sizes; numbers checked by hand (due, new, streak, known, word of the day, next up); sync file with a truncated bucket, snapshot file (also the real snapshot exported by the app), GitHub down with and without a cached copy, rejected token, nothing set up. **On a real iPhone: not yet tested.** |
| 8 | No mandatory paid service, signing or subscription | **Passed** by design: GitHub Pages, Scriptable, the built-in dictionary, LanguageTool and the chatbot buttons are free; paid AI keys are optional. |

## Other checks run

| Check | Result |
|---|---|
| Ask ChatGPT without a key | **Passed** with the real ChatGPT website, logged out: `chatgpt.com/?q=` with the app's real 6,100-character dictionary request and 12,700-character sentence-check request; ChatGPT answered both in the requested JSON; the dictionary answer pasted into the app produced the full word card. |
| claude.ai version still works | **Passed** (claude.ai test copy): lookup, verb panel, Settings (Appearance setting, widget snapshot button), chatbot sheet when Claude is at its limit, no console errors. |
| Deep links | **Passed**: `#word/<id>` opens that word, `#review/start` starts a review, `#lookup/Haus` looks up Haus. |
| Phone width (375 px) | **Passed** for the chatbot sheet and Settings. |
| Light and dark | **Passed**: Light / Dark / Automatic switch the colours at once and are remembered on the device. |
| Personal data in the repository | **Passed**: a scan of every committed file found no e-mail address, user name, token or key (only input placeholders such as "ghp_…"). |

## Live site (https://ssinghm16.github.io/wortschatz/, 13 December 2026)

| Check | Result |
|---|---|
| Site served by GitHub Pages from `main` / `docs` | **Passed**: HTTP 200, offline worker version 775e135034df (same as the local build). |
| Manifest, icons, Apple tags, data files | **Passed**: manifest (name, start, scope, 3 icons, 3 shortcuts), all icons and the three data files load with the right types. |
| Dictionary lookup and links | **Passed**: `#lookup/Schraube` showed die Schraube (screw) from the built-in dictionary; a mistyped address (`/wortschatz/does-not-exist#words`) landed on My words. |
| Example sentences (17 December 2026) | **Passed**: 13,876 of 22,607 dictionary words have at least one sentence with translation, 26,633 sentences in total (before: 3,477 words); words and forms in `dict.json` are unchanged. About 300 sentences were read by AI in random samples, plus all sentences for 147 real saved words; unsuitable ones led to stricter rules. Flashcards and Learn today use only sentences that match the saved meaning. Cards, flashcards and source links checked at 375 px and desktop width, in both versions. **Not checked by a German teacher**: Tatoeba is written by volunteers and a few sentences contain mistakes. |
| All forms without AI (17 December 2026) | **Passed**: `tools/conj.js` builds every tense from the three main forms. Compared with the verb tables of Wiktionary: 4,253 of 4,257 verbs agree in present, simple past and command; two of the four differences are mistakes in Wiktionary. The app uses it for *All forms* and for the forms practice, also offline. |
| A link opens the word; Safari shows the same words (17 December 2026) | **Passed** with a fake GitHub and a pretend iPhone browser: `#w/<word>` opens the saved card, or looks the word up; *Copy the connection* in the app and *Paste the connection* in Safari brought all 147 words, emptied the clipboard, and a word saved in Safari reached the sync file. **Real iPhone: not yet tested.** |
| Damaged sync file (17 December 2026) | **Passed** with a fake GitHub: one part of the sync file was broken and another removed. Before the fix, 18 of 148 words disappeared without a message. Now none do: an open app keeps its last good copy and repairs the file with its next upload; an app that starts with a damaged file changes nothing, says *Sync problem* and explains what to do. |
| Scriptable widget on a clear or tinted Home Screen | Reported from a real iPhone on 17 December 2026: solid boxes became blank white blocks. The boxes are now see-through. **The fix is not yet tested on a real iPhone.** |
| LanguageTool from the live address | **Passed**: "Ich habe mit meine Kollege gesprochen." → "meine → meinem / meiner / meinen". |
| Offline worker on the live site | **Not verified here**: the Claude app's built-in browser refuses to install offline workers for any internet site (Google's own squoosh.app fails the same way), while it allows them on localhost, where the identical files passed the offline tests above. To be checked on the iPhone (step 1 below) or in Chrome/Edge. |

## Learn today, flashcards, translate, widget (17 December 2026)

| Check | Result |
|---|---|
| Moving 147 real words from the version inside Claude | **Passed** in local test copies of both versions: 147 restored, 0 skipped; copy and paste through the clipboard finds the same words "already up to date"; no keys or token in the copied text. |
| Learn today, full session of 14 steps | **Passed** with and without saved words, no errors, no sideways scrolling at 402 px. |
| Flashcards and the small floating card | **Passed**: next, "Not yet", "I know it", both cards stay in step. The floating window itself was replaced by a stand-in (the test browser has none). **In real Chrome or Edge: not yet tested.** |
| Translate | **Passed** with a stand-in AI, and without any AI (word list and links). The browser's own offline translator: **not yet tested**. |
| Widget: all sizes, `quiz`, `tip`, `stats`, reminders, offline copy, no setup | **Logic passed** in Node with a stand-in for Scriptable. **On a real iPhone: not yet tested.** |
| Widget set-up with one button (Connect the widget, then Paste from the app) | **Passed** in Node with 147 real words: words arrive, reminders are planned, the clipboard is emptied; also with a sync connection, and with nothing copied. Same steps on iPhone and iPad. **On real devices: not yet tested.** |
| New Gemini keys (starting with `AQ.`) | Google's server accepts calls from the app's address with this kind of key (tested with made-up keys: refused as "not valid", not blocked). **With a real key: not yet tested.** |
| Learning content (298 items) | Structure checked by script; German checked by a second AI pass, 31 items corrected. **Not checked by a human teacher.** |

## Spoken German, useful phrases, how to learn (17 December 2026)

| Check | Result |
|---|---|
| 137 spoken phrases | German checked by two separate AI reviewers, all corrections applied. 94 of the first 124 occur at least 3 times in 789,000 real sentences (Tatoeba); the others are known idioms. **Not checked by a human teacher.** |
| New pages at 375 px, stand-alone and inside Claude | **Passed**: filter, "Add to my review", most useful / all, one-item links, no sideways scrolling, no errors. |
| Learn today with the 3 new steps | **Passed**, the session ends normally. |
| Cards for the widget in the Claude app | **Passed**: unpacked text equals the source (439 cards), every link opens a known page, 7,194 pages drawn without a fault, works offline after the first load. **On a real iPhone: not yet tested.** |

## Quick cards, Hindi links, the new widget (18 December 2026)

| Check | Result |
|---|---|
| 39 cheat cards, 23 why cards, 40 new tips, 8 how-to-learn tips | Researched on the web (58 tricks), written, then checked by a German teacher reviewer (111 items, 3 fixes) and a Hindi speaker reviewer (112 items, 9 fixes). Every size limit checked by script. **Not checked by a human teacher.** |
| Learn > Quick cards, Compare with Hindi (Settings) | **Passed** at 390 px in both versions: 39 + 23 cards, tables fit, switch on and off, no errors. |
| Word links from the widget into an empty Safari copy | **Passed** for all 147 words: the right word opens (das Vorhaben, not the verb vorhaben), nothing is saved by itself, the connect note shows. |
| Widget: 8 modes, quiz, page choice, Claude explains | **Passed** in a full simulation: 9,751 pages in 4 sizes without a fault, 300 quiz questions with 3 different answers, offline use, state under 64 KB; the official widget check passes. The squeezed code gives the same output as the plain code. **On a real iPhone: not yet tested.** |

## Example sentence in every tense (20 December 2026)

**Passed** with a stand-in AI at 390 px: one request fills six tenses, switching needs no new request, "Hide the German first", "Another sentence" renews the tenses, level change, changed words marked against the Präsens, building pattern per tense, no errors. **With a real AI: not yet tested.**

**One sentence, every tense** (Learn > Sentence building, offline): 4 sentences x 5 levels x 6 tenses, all 120 read through. **Not checked by a human teacher.**

Explanation per tense: made by the app from the two sentences (no AI). An AI breakdown whose words differ from the sentence (seen for real: "tanzt" for "getanzt") is asked again once and otherwise not shown. **Passed** with a stand-in AI.

Colours in every tense come from one checked breakdown of the word's own sentence; the verbs are found by comparing the sentences. **Passed** with a stand-in AI in both versions.

## Code review rounds

Two rounds of independent review, each followed by a separate check that tried to disprove
every finding:

1. **Against the requirements:** 65 gaps found, all confirmed (some overstated), all fixed.
2. **Of the fixes themselves:** 19 findings, 17 confirmed and 2 partly confirmed; all fixed.
   The important ones:
   - restoring a backup with sync on brought deleted words back only until the next sync;
   - deletions made while sync was off came back after reconnecting;
   - a failed first sync could overwrite words that were only on this device;
   - a storage failure at start could let the next save overwrite the stored list;
   - a dropped download paused sync until the user acted;
   - "Paste the answer" could take the request itself as the answer;
   - "Look up again" on a hand-typed word made a second copy.

   Each fix was proved with the reviewers' own reproduction scripts (Node, running the real
   code from `index.html` against fake storage and a fake GitHub): they failed before the fix
   and pass after it. 46 + 30 + 19 regression checks pass on the final file.

3. **Of the December 17 additions:** one reviewer, 15 findings (8 important), all fixed: for example a word
   could be graded twice after Back, removed words could block the flashcards, and the widget's reminders
   could skip a day when planned late in the evening.

## Still to test on real devices (please do after installing)

1. iPhone: Safari → Add to Home Screen → open the icon once online → "Ready to use offline" →
   airplane mode → close the app completely → open it → add, edit and delete a word → close and
   open again: the changes are there.
2. iPhone: Settings → Your data → Widget snapshot (.json) → Save to Files → iCloud Drive →
   Scriptable; set up the widget (see `widgets/README.md`) and add it to the Home Screen; tap it.
3. Android (Chrome): ⋮ → Install app; the same offline test.
4. Real sync: make the token, connect on two devices, add a word on one, see it on the other;
   delete it on one, see it go on the other.

**Calmer app, sentence patterns, mistakes, topics, sharing** (23 December 2026): all 1,911 combinations of start, idea and ending were generated, read by an AI German reviewer and corrected; the app's output equals the reviewed list (0 differences). Six kinds of session walked through with right and wrong answers, none stuck. 23 pages at 402, 820 and 1280 px: no overflow. Known: 1 of 30 storage tests fails, it covers the older Scriptable widget format. **Not checked by a human teacher, not tested on a real iPhone or iPad.**

**Learn 3 then test 3, swipe builder, quick codes, Sie or du, tips, centred look** (23 December 2026): 1,241 sentences and 2,611 with endings generated, read by an AI German reviewer and corrected; the app builds the same list (0 differences). Learn 3: 120 random rounds with 147 words, 958 questions, each with one marked right answer and no double options. 20 pages at 402, 820 and 1280 px, light and dark, with an Android Chrome identity on the small size: nothing sticks out. Sessions walked with right and wrong answers, none stuck. Known: 1 of 30 storage tests fails (older Scriptable widget format). **Not checked by a human teacher; not tested on a real iPhone, iPad or Android phone.**

**Library by color, one card at a time** (24 December 2026): the version before is kept as git tag `v33`. A script opened all 84 decks with 599 cards up to level A2, with every fold open, at 360, 402, 820 and 1280 px: every card has a way forward and back, nothing sticks out. 26 checks for places, filters, own topics, ways back, swipe and arrow keys pass. Code and sorting were reviewed by two AI reviewers, and their findings are fixed. The older design still shows its own pages. Known: 1 of 30 storage tests fails, it covers the older Scriptable widget format. **Not checked by a human teacher, not tested on a real iPhone, iPad or Android phone.**

**Glass design with a switch, one path a day, say 3, colours in sentences** (24 December 2026): the version before is kept as git tag `v32`. Found and fixed an older bug: Learn 3 could swap the sentence between learning and testing. Learn 3: 260 random sets, 1,206 questions; Say 3: 25 rounds, 99 steps; no faults. 264 colour-marked sentences checked by script and read by an AI. 26 pages at 360, 402, 820 and 1280 px in the glass design and at 402 px in the older one: nothing sticks out; main pages looked at in light and dark. Known: 1 of 30 storage tests fails, it covers the older Scriptable widget format. **Not checked by a human teacher, not tested on a real iPhone, iPad or Android phone.**
