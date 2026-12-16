# 🎁 GFQuest

**Turn a gift into a little adventure.** GFQuest is a tiny, mobile‑first web game you make for someone you love.
They unlock it with a date only the two of you know, then play through chapters built from *your* memories –
guess dates from photos, pin places on a map, sort moments on a timeline, play a memory game and a match‑3 garden.
Every chapter reveals a piece of a secret code and a letter; at the end the letters spell out what the gift is.

Use it to hand over a **voucher code**, reveal a **message or surprise**, or skip the reward and just enjoy
**a fun series of games about the two of you**. Everything is configured in one JSON file and built into
**one self‑contained HTML file** you can host anywhere.

> 🤖 **Using an AI coding agent?** Jump to [**For AI agents**](#-for-ai-agents) – the agent gets a full playbook
> for interviewing you and tailoring the quest.

**Demo unlock date:** `1.3.2020` · demo page: [`docs/index.html`](docs/index.html) (enable GitHub Pages → *Deploy from branch* → `/docs` to play it online)

<p align="center">
  <img src="docs/screenshots/1-lock.jpg" width="19%" alt="Lock screen">
  <img src="docs/screenshots/2-home.jpg" width="19%" alt="Chapters">
  <img src="docs/screenshots/3-dates.jpg" width="19%" alt="Guess the date">
  <img src="docs/screenshots/4-garden.jpg" width="19%" alt="Match-3 garden">
  <img src="docs/screenshots/7-reward.jpg" width="19%" alt="Reward">
</p>

---

## ✨ Features

| Chapter type | What the player does |
|---|---|
| `dates` | Swipes through photos and types the date it happened. Smart feedback (*"the year is right, the month isn't"*), hints after a few misses. |
| `map` | Taps the map where a photo was taken. Gets *"cold / warmer / 12 km – try further north"* until it's within the radius. |
| `timeline` | Drags photos into chronological order (drag & drop or arrows). Correct positions turn green. |
| `pexeso` | A memory card game with your photos, followed by number riddles (*"how many days between…"*) with higher/lower hints. |
| `match3` | A garden match‑3 game with levels, goals, rockets 🚀, bombs 💣, soil to water 🌱 and sound effects. Tiles can be emoji **or your own pictures** (your dog, your favourite drink…). |

Plus:

- 🔐 **Locked by a date** – everything except the lock screen is AES‑GCM encrypted in the page.
- 🧩 **Secret code + letters** – each chapter reveals part of a code and a letter; the finale is an anagram that reveals the gift.
- 🎁 **Flexible reward** – a voucher code, a message, or both, or nothing at all (just the games).
- 📱 **Built for phones** – swipe carousels, big touch targets, haptics, confetti, sound effects.
- 💾 **Progress is saved** in the browser; chapters unlock one by one (locked ones are blurred).
- 🌍 **English & Czech UI built in**, every single string can be overridden.
- 📦 **One HTML file**, no backend, no build tooling beyond a small Python script.

## 🚀 Quick start

```bash
git clone https://github.com/<you>/GFQuest.git && cd GFQuest
pip install -r requirements.txt

cp config/quest.example.json config/quest.json   # your private quest (git-ignored)
mkdir photos                                     # your private photos (git-ignored)
# … edit config/quest.json, drop photos into photos/, set "photosDir": "photos" …

python build.py                                  # → dist/index.html
python -m http.server 8000 -d dist               # open http://localhost:8000
```

> The page uses the browser's WebCrypto API, which only works on **https://** or **localhost** – opening the file
> directly from disk (`file://`) won't unlock.

Run `python build.py --config config/quest.example.json --out docs/index.html` to rebuild the demo.

## 🛠️ Configuration

Everything lives in `config/quest.json`. Start from [`config/quest.example.json`](config/quest.example.json) – it uses every feature.

### Top level

| Key | Description |
|---|---|
| `lang` | UI language: `"en"` or `"cs"`. |
| `password` | Unlock date, `D.M.YYYY` (e.g. `"1.3.2020"`). |
| `photosDir` | Folder with photos, relative to the repo (default `photos`). |
| `public` | Lock screen (the only unencrypted part): `pageTitle`, `lockIcon`, `lockTitle`, `lockText`, `lockHints` (shown after wrong tries), `storageKey` (change it to reset everyone's progress). |
| `greeting`, `intro`, `introNote` | Text on the chapter list screen (HTML allowed). |
| `code` | Secret code split into parts, e.g. `["1234","5678"]`. Use `[]` for no code. |
| `word` | Word revealed in the finale anagram. The chapters' `letters` must be exactly its letters. Use `""` to skip the anagram. |
| `reward` | Final screen: `icon`, `label`, `title`, `message` (HTML), `showCode`, `separator`, `finaleIcon`. |
| `texts` | Override any UI string from [`src/i18n.js`](src/i18n.js), e.g. `{"check": "Try it!"}`. |
| `chapters` | The list of chapters (played in this order, each unlocks the next). |

### Every chapter

`type`, `icon` (emoji), `title`, `sub` (subtitle), optional `code` (index into `code`), optional `letters` (e.g. `["R"]`), optional `doneText` (shown when the chapter has no code part).

Photos are referenced **by file name without extension** – `"first-date"` → `photos/first-date.jpg` (`.jpg .jpeg .png .webp .svg`). They're resized and embedded automatically.

<details>
<summary><b>Chapter type reference</b></summary>

```jsonc
// dates – guess when it happened
{ "type": "dates", "items": [
  { "imgs": ["photo-a", "photo-b"], "q": "When was our first date?", "a": "14.2.2020",
    "hint": "Shown after 2 misses", "ok": "Shown when correct" } ] }

// map – tap where it was ([lat, lng], radius r in km)
{ "type": "map", "center": [48.5, 8], "zoom": 4, "items": [
  { "imgs": ["paris"], "q": "Where was this?", "ll": [48.8584, 2.2945], "r": 10, "hint": "…", "ok": "Paris!" } ] }

// timeline – sort oldest → newest
{ "type": "timeline", "q": "Order these moments", "hint": "…",
  "items": [ { "id": "a", "img": "photo-a", "label": "Title", "sub": "small text" } ],
  "order": ["a", "b", "c"],          // correct order
  "start": ["c", "a", "b"] }         // shuffled order shown first (optional)

// pexeso – memory game (8 pairs) + number riddles
{ "type": "pexeso", "pairs": ["p1","p2","p3","p4","p5","p6","p7","p8"],
  "riddles": [ { "q": "How many days…?", "a": 40, "placeholder": "days", "hint": "…", "ok": "…" } ] }

// match3 – garden game; 5 tiles (emoji or "img:photo-name"), goals per tile index or "soil"
{ "type": "match3", "tiles": ["🍓","🍋","img:my-dog","🌸","🍀"], "levels": [
  { "rows": 7, "cols": 7, "moves": 20, "goals": { "0": 18, "3": 18 } },
  { "rows": 8, "cols": 7, "moves": 24, "goals": { "soil": true, "1": 25 },
    "soil": [".......",".......",".......",".......",".......","xxxxxxx","xxxxxxx","xxxxxxx"] } ] }
```
For `img:` tiles use a PNG with a transparent background for the best look.
</details>

`python build.py` validates the config and tells you exactly what's wrong (missing photo, letters that don't match the word, bad dates…).

## 🌐 Deploying

The result is a single static file – put `dist/index.html` on anything that serves **HTTPS**: your own server,
Netlify Drop, Cloudflare Pages, Vercel, a private GitHub Pages repo… The map needs internet (Leaflet + map tiles from Esri/CARTO/OSM).

## 🔒 Privacy & security – please read

- `config/quest.json`, `photos/` and `dist/` are **git‑ignored**. Keep your personal quest out of public repos.
- The page content is encrypted, but the key is **a date** – there are only ~36 500 dates per century, so a
  determined person *can* brute‑force it. Think of it as *"hidden from casual visitors"*, not as real security.
  Don't put anything truly sensitive in it and share the URL only with the recipient.
- The page loads fonts (Google Fonts), Leaflet (cdnjs) and map tiles from third parties.

## 🤖 For AI agents

The full playbook is in **[AGENTS.md](AGENTS.md)**: what to ask the user, how to turn the answers into
`config/quest.json`, how to handle photos, how to build, test and deploy – and the privacy rules to follow.

Point your agent (Claude Code, Codex, Cursor, …) at this repo and say e.g. *"Make me a GFQuest for my girlfriend's birthday."*

## 🇨🇿 Česky

GFQuest je malá mobilní webová hra, kterou vyrobíš pro někoho blízkého: odemyká se datem, které znáte jen vy dva,
a skrz kapitoly z vašich vzpomínek (hádání dat z fotek, mapa, časová osa, pexeso, zahradní match‑3) postupně
odkrývá tajný kód a písmena. Na konci může být poukaz, zpráva, nebo jen zábava. UI umí česky – stačí `"lang": "cs"`.

## License

[MIT](LICENSE) – make someone smile. 💛
