# Third-party material

| What | Where it is used | Source | Licence |
|---|---|---|---|
| Built-in dictionary (`dict.json`) | Offline lookups, verb and noun forms | English Wiktionary, extracted by Wiktextract / [kaikki.org](https://kaikki.org/dictionary/German/) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). `dict.json` is an adaptation and is shared under the same licence. |
| Example sentences with translations (in `dict.json`) | Word cards, flashcards, Learn today | Contributors of [Tatoeba](https://tatoeba.org), weekly export of December 2026. The number stored after a sentence is its page: `https://tatoeba.org/en/sentences/show/<number>` (authors are named there). Chosen automatically, not changed. | [CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/) |
| Word frequency order used to build `dict.json` | Which words are included and their order | [hermitdave/FrequencyWords](https://github.com/hermitdave/FrequencyWords), 2018 German list built from OpenSubtitles 2018 | Content: CC BY-SA 4.0 (code: MIT) |
| Barlow and Barlow Condensed fonts | Interface text | [Google Fonts](https://fonts.google.com/specimen/Barlow), loaded at run time (falls back to system fonts offline) | [SIL Open Font License 1.1](https://openfontlicense.org/) |
| JSZip 3.10.1 | Reading `.docx` files you import | cdnjs, loaded only when you import a Word file | MIT (dual-licensed MIT / GPLv3; used under MIT) |
| PDF.js 3.11.174 | Reading `.pdf` files you import | cdnjs, loaded only when you import a PDF | Apache-2.0 |
| Anthropic TypeScript SDK 1.20.0 (`@anthropic-ai/sdk`) | Only if you add a Claude API key | jsDelivr, loaded only for Claude requests | MIT |

Online services the app can talk to (all optional, all chosen by you in Settings):
Google Gemini API, OpenAI API, Anthropic API, LanguageTool public API, GitHub API (Gists).
Links on word cards open dict.cc, LEO, PONS, Linguee, DWDS, Duden, Wiktionary, verbformen.com,
Reverso, Forvo, YouGlish, Tatoeba, DeepL and Google Translate in a new tab; the app does not copy
their content.
