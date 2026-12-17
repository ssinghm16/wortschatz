# iPhone and iPad widgets (Scriptable)

`Wortschatz-Widget.js` is a home-screen and lock-screen widget for the free
[Scriptable](https://apps.apple.com/app/scriptable/id1405459188) app.

**This is a separate Scriptable widget, not a widget belonging to the web app.** Web apps on iOS
cannot have widgets of their own: that needs a native app with a WidgetKit extension, which
needs a paid Apple developer membership. Scriptable is free and runs this script for you.

## What it shows

A flashcard: one of your words with its meaning and its sentence. It changes about every half
hour; words that are due come first, then new ones.

| Size | Shows |
|---|---|
| Small | Word, meaning, sentence |
| Medium | Word, meaning, sentence in German and English, and buttons: Look up, Check, Translate, Learn |
| Large | The same, plus a trick or a "when this happens, say that" phrase |
| Lock screen | Word with meaning (one line), or word, meaning and sentence |

Tap the word to open it in the app; the buttons open that page directly.

**Word reminders:** run the script and choose *Word reminders*: your phone then shows a few of your
words a day as notifications (for example 6 between 9:00 and 20:00), each with its sentence. They
are planned for the next days and renew themselves while the widget is on your Home Screen.

**Widget parameter** (long-press the widget, *Edit Widget*, *Parameter*), optional: `quiz` hides the
meaning, `tip` shows a trick or phrase instead of a word, `stats` shows the numbers (due, new,
streak, next words). You can add several widgets with different parameters.

## Install (about 3 minutes)

1. Install **Scriptable** from the App Store (free).
2. In the app: *Settings → A word on your iPhone or iPad Home Screen → Copy the widget script* (or copy the whole content of `Wortschatz-Widget.js`). In Scriptable tap **+** (at the bottom; in older versions at the top right), paste, tap the title and name it `Wortschatz`.
   - If your app is not at `https://ssinghm16.github.io/wortschatz/`, change `APP_URL` near the top.
3. Tap ▶ (run). Choose where the numbers come from:
   - **Use GitHub sync**: works if you turned on *Settings → Sync between your devices* in the app.
     Paste a GitHub token: the same kind the app uses (classic token with **gist** ticked), or a
     fine-grained token with the **Gists** permission. Leave the sync code empty to find the file
     automatically. With a fine-grained token, paste the sync code from the app instead
     (*Settings → Sync → Show the code*). The token is kept in this device's Keychain only.
   - **Use a snapshot file**: in the app, *Settings → Your data → Widget snapshot (.json)*, then
     **Save to Files → iCloud Drive → Scriptable** (keep the name `wortschatz-widget.json`), or
     choose *Pick the file now* in the script. This works without GitHub and without internet.
     Make a new snapshot whenever you want fresher words.
4. Choose *Word reminders* if you want a few words a day as notifications (choose *Allow* when iOS asks), and *Preview small / medium / large* to check the widget.
5. Add it: long-press the Home Screen → **+** (or **Edit → Add Widget**) → **Scriptable** → pick a size →
   **Add Widget**. Long-press the new widget → **Edit Widget** → **Script: Wortschatz**.
   For the lock screen: long-press the lock screen → **Customize → Lock Screen → widgets → Scriptable**.

## Limits (iOS, not this script)

- **iOS decides when widgets refresh**, often every 15 to 60 minutes and sometimes less often.
  The numbers can be behind. When the data is older than 6 hours the widget says *As of …*;
  when the last refresh failed it shows *Offline copy · …* with the time of the last good data.
- **Scriptable cannot read the app's own storage** (its IndexedDB). It reads the GitHub sync
  file or the snapshot file instead.
- **A snapshot does not change by itself.** Due counts move on with the clock, but reviews you
  do in the app only show after a new snapshot (or with GitHub sync).
- **Taps may open Safari** instead of the Home Screen app. Safari has its own, separate storage,
  so you may see an empty list there unless sync is on. Open the app from its icon in that case.
- With GitHub sync the widget needs internet to refresh; it keeps showing the last good numbers
  when it cannot connect.

## Privacy

The widget only talks to `api.github.com` (and `gist.githubusercontent.com` for very large
files), with your own token. Nothing is sent anywhere else. The snapshot file contains your
words, meanings, review dates and daily counts, but never your AI keys or GitHub token.
