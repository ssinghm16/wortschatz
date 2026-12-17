# How Mein Wortschatz works

## One file, two places

`index.html` is the whole app: HTML, CSS and one script, with no framework and no build step
of its own. The same file runs in two places:

| | claude.ai artifact | Stand-alone web app (this repository) |
|---|---|---|
| Detected by | `window.claude` exists (`C`) | `SA_ON = !C` |
| AI | Claude through the claude.ai app | Your own keys: Gemini, OpenAI or Anthropic, tried in your order |
| Storage | claude.ai account database, IndexedDB as a cache | IndexedDB on the device |
| Sync | the claude.ai account | optional: one secret Gist in your GitHub account |
| Offline | needs claude.ai to open | service worker keeps app and data on the device |

`tools/build_site.py` turns `index.html` into the stand-alone site in `docs/`. It adds the
manifest, icons, a `404.html` that sends mistyped addresses to the app, the service-worker
registration and `sw.js`. Everything else is identical, so a fix in `index.html` reaches both
versions. The React + TypeScript + Vite stack suggested in the requirements was not used,
because the existing working code base already meets them; the requirements allow reusing it.

## Where your data lives

IndexedDB database `wortschatz` (one key-value store):

| Key | Contents |
|---|---|
| `words` | Your words, with review state (FSRS), examples, lists, notes |
| `prof` | Settings and progress: daily review counts, grammar progress, grammar-card schedule (also kept in localStorage for a fast start) |
| `stories`, `topics`, `checks` | Your stories, your own phrase topics, your sentence checks |
| `grammar`, `extras`, `dict`, `bd` | Copies of the lesson files, the dictionary and sentence breakdowns (rebuildable) |
| `ghq` | Changes waiting to be uploaded to the sync file |

localStorage (small, per device): `wb.prof` (fast copy of the profile), `wb.ai` (your AI keys),
`wb.gh` (GitHub token and sync-file id), `wb.theme`, `wb.draft` (unsent text in the check and
import boxes; never keys or tokens), `wb.last` (last screen), `wb.pend` (only in the claude.ai
version: changes waiting for the account database).

Writes go to IndexedDB first (local first). If the browser refuses to save (storage full,
private browsing, storage blocked), the app says so and offers a backup download. If storage
could not be read at start and starts working later, the next save first reads back what was
stored and merges it, so nothing stored is overwritten.

Two open windows of the app (for example the installed app and a browser tab) pick up each
other's saves when sync is off. **While syncing, use one window at a time**: each window then
gets the other's changes only through GitHub.

**Browsers can clear this storage.** The app asks for persistent storage
(`navigator.storage.persist()`) and shows whether the browser agreed, but that is only a request.
Data is lost if you delete website data, remove the Home Screen app, or the device evicts it.
Safari tabs (not Home Screen apps) lose their storage after 7 days without use. Keep backups
or turn on sync.

## Backup and restore

`Download a backup (.json)` writes `{app: "Mein Wortschatz", version: 1, exported, words, stories,
topics, checks, profile}`. Restore checks the file (size up to 30 MB, `app` name, `version` not
newer than the app knows), shows a summary of what will change and asks before applying.
Restore merges: a word whose copy on this device is newer is kept; settings and progress are
merged with the same rules as sync. The CSV export is for Anki or Excel. `Widget snapshot (.json)`
is a small file for the Scriptable widget (see `widgets/`).

## Sync between devices (optional)

The app keeps one **secret Gist** in your GitHub account, using your own token:

| File | Contents |
|---|---|
| `mw-words-00.json` … `mw-words-15.json` | Words, split into 16 files by a hash of the word id, so a change rewrites one small file |
| `mw-profile.json` | Settings and progress |
| `mw-stories.json`, `mw-topics.json`, `mw-checks.json` | Stories, own topics, sentence checks |
| `mw-deleted.json` | Deletions of the last 180 days (`"words/<id>": time`), so a deleted word does not come back from another device |
| `mw-meta.json` | Format version |

- Every change goes into a queue stored in IndexedDB (`ghq`) and is uploaded a few seconds
  later, or when the connection returns. Failed uploads are retried with growing waits
  (30 s up to 15 min); problems that need you (rejected token, missing file) stop the retries
  and show "Sync problem" until you act.
- Conflicts: for each word (story, topic, check) the copy with the later change time wins.
  A delete wins over older edits; an edit made after a delete brings the word back.
  This compares the devices' clocks, so keep them roughly right.
- Deletions made while sync is off are remembered on the device and sent when sync is turned
  on again, so they do not come back from GitHub.
- Restoring a backup brings back items deleted after the backup was made (they count as a new
  change), also with sync on, and they go to your other devices.
- Connecting while GitHub cannot be reached: the app says *Connected. Your words will upload
  when GitHub can be reached.* and keeps your words on the device; they are merged with the
  sync file on the first try that works. *Sync is on* appears only once GitHub has answered.
- A dropped connection is retried by itself with growing waits; sync pauses until you act only
  for lasting problems (token not accepted or missing the gist permission, sync file missing,
  wrong sync code, or a newer app version wrote the file).
- Settings and progress are merged: daily review counts take the higher number per day
  (reviews done on two devices on the same day are not added up); grammar results keep the
  best score; each grammar card keeps its latest review; other settings come from the newer copy.
- A **secret Gist is not private**: it is unlisted, but anyone with its link can read it.
  The app never puts your keys or token in it.
- The token is a classic token with the `gist` scope (it can read and write all your gists) or
  a fine-grained token with the "Gists" permission. Give it an expiry and make a new one when it ends.

## Offline (service worker)

- On the first visit `sw.js` stores the app page, manifest, icons and the three data files
  (about 7 MB) and the app shows "Ready to use offline" once that has finished.
- The page itself: network first with a 3-second limit, then the stored copy, so an update is
  picked up on the next start while online. Data files carry their version in the address
  (`dict.json?v=…`) and are served from the device.
- Fonts, and the libraries for importing Word/PDF files and for Claude keys, are stored after
  their first use. Without them the app falls back to system fonts, and Word/PDF import says it
  needs a connection.
- Works offline: your words, adding words from the built-in dictionary or typed in yourself,
  editing and deleting, reviews and drills, grammar lessons and cards, backup and restore.
  Needs internet: AI lookups and explanations, stories, LanguageTool, sync, importing
  Word/PDF files, links to other dictionaries.

## Learn today, flashcards, translate

- Content: `content/tips.json`, `sits.json`, `fixes.json`, `reads.json`, merged into `extras.json` (original
  texts, written with AI help and checked by a second AI pass, not by a human teacher). What you have
  seen is kept in the profile (`seenT`) and syncs; the running session is in localStorage (`wb.td`).
- Spoken German is in `content/everyday.txt` (one phrase a line: level, who, spoken, English, neutral, example,
  English, tip), the tips on how to learn in `content/learn.txt`, and the list of the most useful Redemittel in
  `content/core.json`. They become `talk`, `learn` and the mark `core` in `extras.json`.
- A session picks items closest to your level that you have not seen, words that are due, then new ones.
  Answers count as reviews for due and new words; other words keep their date.
- The floating card uses the browser's Document Picture-in-Picture (Chrome and Edge on a computer).
- Translate tries your AI, then the browser's built-in translator (Chrome and Edge on a computer; it
  downloads a language package once), and always lists the words from the built-in dictionary.
- `docs/daily.json` is a small copy of the tricks and situations for the iPhone widget (Scriptable).
- `docs/cards-t.txt`, `-p`, `-i`, `-g` are the spoken phrases, useful Redemittel, tips and grammar questions for the
  widget in the Claude app, packed by `tools/widget_cards.py` (a Cyrillic letter stands for a frequent piece of text).

## AI without a key: the chatbot buttons

When no AI key is set, or the AI cannot answer, the app prepares the request and offers
**Ask ChatGPT / Claude / Gemini / Copilot**. ChatGPT takes the request in its web address
(`https://chatgpt.com/?q=…`) and answers at once, with or without an account; this was tested
with requests of 6,100 and 12,700 characters (longer requests open ChatGPT empty and are
copied to the clipboard). For the other sites the request is copied and pasted by you. You copy
the answer, tap **Paste the answer**, and the app reads it from the clipboard and uses it like
an answer from its own AI.

The app never opens, reads or controls those chat websites by itself. Doing that would break
their terms: OpenAI's Terms of Use forbid "automatically or programmatically extracting data or
Output", and Anthropic's Consumer Terms forbid accessing the service "through automated or
non-human means" except with an API key. Those sites also block such access, so it would keep
breaking, and an account used that way can be suspended. The keys in Settings use the official
APIs instead.

GitHub's free AI service (GitHub Models) was shut down on 30 July 2026, and GitHub Copilot has
no API that other apps may call, so neither is offered.

## Limits, costs and quotas

Nothing in the app costs money unless you choose a paid AI key.

| Service | Cost | Limits (checked December 2026) |
|---|---|---|
| GitHub Pages (hosting) | Free for public repositories | 1 GB site, 100 GB transfer a month (soft limits) |
| Gemini API (optional) | Free tier | Daily limits per Google Cloud project, shown at https://aistudio.google.com/rate-limit. Google uses free-tier data to improve its products. |
| OpenAI API, Anthropic API (optional) | Paid per use from prepaid credit; separate from ChatGPT/Claude subscriptions | Your account's limits |
| LanguageTool public API | Free, no key | About 20 checks a minute, 20,000 characters a check, 75 KB a minute per IP address |
| GitHub API (sync) | Free | 5,000 requests an hour per token; about 80 changes a minute and 500 an hour |
| Scriptable (widgets) | Free | iOS decides how often widgets refresh |

If a provider changes its terms: the app works without any AI key, the backup file moves your
data anywhere, and the site runs on any static host (Cloudflare Pages, Netlify).

## Platform limits

- **iOS keeps the Home Screen app and Safari apart.** Each has its own storage, so words added
  in a Safari tab are not in the Home Screen app (use sync or backup and restore). The Home
  Screen app must be opened once while online before it works offline.
- **Widgets** cannot be part of a web app on iOS. They are separate Scriptable scripts that read
  the sync file or a snapshot file; iOS decides when they refresh; tapping them may open Safari.
- **One address for all your Pages sites.** Every project you publish on `ssinghm16.github.io`
  shares one browser origin, so those sites could read this app's storage (keys, token, words).
  Do not publish code you do not trust there, or use a host that gives the app its own address.
- **Old browsers:** full colours need iOS/iPadOS 17.5+ or a current Chrome, Edge or Firefox;
  older browsers get a simpler colour scheme.
- **Voices:** read-aloud uses the device's German voice (download a better one in the system settings).

## Maintenance

| When | Do |
|---|---|
| You change `index.html` | `python tools/build_site.py`, commit `index.html` and `docs/`, push |
| You change lessons in `grammar/` or `content/` | `python tools/merge_content.py --write`, raise `DATA_V` in `index.html`, build, commit, push |
| You change `dict.json` | raise `DATA_V`, build, commit, push |
| An AI provider retires a model | update the model names in `PROV` in `index.html` (Settings also lets each user pick another model) |
| Your GitHub token expires | make a new one and paste it in Settings on each device |
| A device does not show an update | close the app completely and open it again while online |
