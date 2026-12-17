# Put Mein Wortschatz online and on your devices

Everything here is free. You need a free GitHub account for hosting (and, optionally, for sync).

## 1. Put it online (once, about 10 minutes): GitHub Pages

1. Sign in at https://github.com.
2. Create a repository: **+** (top right) → **New repository**.
   - Name: `wortschatz`. Visibility: **Public** (free GitHub Pages needs that).
     The repository holds only the app and its lessons, never your words, keys or token.
   - Do not add a README (the project has one). Press **Create repository**.
3. Upload the project, either way:
   - **With git** (what Claude does for you): from the `German-Wordbook` folder,
     `git push` to `https://github.com/<your-name>/wortschatz.git`. GitHub asks you to sign in
     in its own window the first time.
   - **In the browser:** on the new repository page, *uploading an existing file* → drag in
     everything inside `German-Wordbook` (folders included, but not `site/` or `site.zip`) →
     **Commit changes**.
4. Repository **Settings → Pages** → Source **Deploy from a branch** → Branch **main**,
   folder **/docs** → **Save**.
5. After 1 to 2 minutes the app is at **https://<your-name>.github.io/wortschatz/**.

Other free hosts work the same way with the `docs/` folder: Cloudflare Pages or Netlify (drag
the `docs` folder onto https://app.netlify.com/drop). They give the app its own web address,
which keeps its storage apart from any other sites you publish (see section 6).

## 2. Install it on each device

- **iPhone / iPad**
  1. Open the link in **Safari** → Share → **Add to Home Screen** → Add.
  2. Open the new icon once **while online** and wait for *Ready to use offline*.
  3. Use the icon from then on. It has its own storage, separate from Safari: add your keys
     and turn on sync *inside* the Home Screen app.
- **Android**
  1. Open the link in **Chrome** → ⋮ menu → **Install app** (or *Add to Home screen*).
     Samsung Internet: menu → *Add page to* → *Home screen*.
  2. Open it once while online and wait for *Ready to use offline*.
- **Windows / Mac**
  1. Open the link in **Chrome** or **Edge** → install icon in the address bar (or menu →
     *Install Mein Wortschatz*). Safari on Mac: File → *Add to Dock*.

## 3. Bring your words over from the version inside Claude

The two versions keep their words apart: the one inside Claude in your Claude account, the new app on
the device (and in your sync file).

1. In the version inside Claude: Settings → **Copy all my words**.
2. In the new app: the start page shows **Paste my words** (also in Settings → Your data). Check the
   summary → **Restore**.
3. Added more words in the old version later? Do the same again: only new and newer words are taken.

Or with a file: *Download a backup (.json)* there, *Restore a backup* here. With sync on (section 5) you
do this on one device only.

## 4. Connect an AI (optional; Settings → AI connections)

| AI | Cost | Where to get the key |
|---|---|---|
| Gemini | Free up to daily limits (see https://aistudio.google.com/rate-limit). On the free tier Google may use what you send to improve its products. | https://aistudio.google.com/apikey |
| ChatGPT (OpenAI) | Paid per use from prepaid credit, separate from ChatGPT Plus | https://platform.openai.com/api-keys |
| Claude (Anthropic) | Paid per use from prepaid credit, separate from a Claude subscription | https://platform.claude.com/settings/keys |

- **Gemini, step by step:** open https://aistudio.google.com/apikey and sign in with your Google account →
  *Create API key* → copy the key (it starts with `AQ.`; older ones with `AIza`) → in the app: Settings → AI connections →
  Gemini → paste → **Save**. A brand-new key can need up to a minute before it works; the
  app tries again by itself. This is the free developer access, separate from a Gemini app subscription.
- Never send a key to anyone or paste it into a chat. If one gets out, delete it on the same page and make a new one.
- Paste the key and press Save; it tests itself. *Use first* sets the order the AIs are tried in.
- *Use my AI in the background* (finishing dictionary words, explaining example sentences
  automatically) is on for Gemini and off for the paid ones; change it in the same place.
- Without any key the app still works: built-in dictionary, your words, reviews, grammar, the
  free LanguageTool check (about 20 checks a minute), and **Ask ChatGPT**: ChatGPT opens with
  the request already sent (no account needed), you copy its answer and tap **Paste the
  answer**. Claude, Gemini and Copilot work the same way, with one paste.

## 5. Sync between devices

1. Make a token: https://github.com/settings/tokens/new?scopes=gist&description=Mein%20Wortschatz%20sync
   - Keep only **gist** ticked, choose an expiry, press **Generate token**, copy it.
2. In the app on each device: Settings → *Sync between your devices* → paste → **Connect**.
   The first device creates the sync file; the others find it. If one does not, copy the sync
   code from the first device (*Show the code*) and paste it there.

The sync file is a **secret Gist**: unlisted, but anyone with its link can read it. It holds your
words and settings, never your keys or the token. Deleted words are remembered for 180 days so
they do not come back from another device.

## 6. Good to know

- Keys and token are stored in the browser on each device, for the web address of the app.
  Every site you publish on `<your-name>.github.io` shares that address, so do not publish code
  you do not trust there (or use Cloudflare Pages / Netlify for this app).
- Browsers can clear website data. Download a backup now and then, or keep sync on.
- iPhone and iPad widgets: see `widgets/README.md`.

## Updating the app later

1. Change `index.html` (or the lessons, then `python tools/merge_content.py --write` and raise
   `DATA_V` in `index.html`).
2. `python tools/build_site.py`
3. Commit and push (or upload the changed files, including `docs/`).
4. Each device picks up the new version the next time it starts while online (close the app
   completely and open it again).
