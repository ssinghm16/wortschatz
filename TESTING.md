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
| 1 | Build from a clean checkout with the documented commands | **Passed**: `python tools/build_site.py` needs only the Python standard library; two builds give byte-identical output. (Clean clone test: see below.) |
| 2 | Open the deployed app in iPhone Safari and a desktop browser; install it on the iPhone Home Screen | Desktop: see "After publishing" below. **iPhone: not yet tested.** |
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

## Still to test on real devices (please do after installing)

1. iPhone: Safari → Add to Home Screen → open the icon once online → "Ready to use offline" →
   airplane mode → close the app completely → open it → add, edit and delete a word → close and
   open again: the changes are there.
2. iPhone: Settings → Your data → Widget snapshot (.json) → Save to Files → iCloud Drive →
   Scriptable; set up the widget (see `widgets/README.md`) and add it to the Home Screen; tap it.
3. Android (Chrome): ⋮ → Install app; the same offline test.
4. Real sync: make the token, connect on two devices, add a word on one, see it on the other;
   delete it on one, see it go on the other.
