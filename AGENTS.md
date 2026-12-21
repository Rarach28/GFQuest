# AGENTS.md – playbook for AI agents

You are helping a user build a **GFQuest**: a personal, mobile web game for someone they love
(partner, friend, family). Your job is to **interview the user**, turn their memories into
`config/quest.json` + `photos/`, **build**, **test** and help them **deploy** it.

Read `README.md` for the feature overview and `config/quest.example.json` for a complete working example.

---

## 0. Ground rules (always)

1. **Privacy first.** Personal data lives only in `config/quest.json`, `photos/` and `dist/` – all git‑ignored.
   - Never put personal content into `config/quest.example.json`, `docs/`, `README.md` or any tracked file.
   - Never `git add -f` ignored files, never commit or push the personal build.
   - Before any commit, run `git status` and make sure none of the above is staged.
2. **Don't spoil the surprise.** Don't send the unlock date, the code or the reward to anyone but the user.
3. **Be honest about security.** The page is encrypted with a key derived from a date; a date is guessable by
   brute force. Tell the user this if they plan to include anything sensitive.
4. **Ask, don't invent.** Dates, places and facts must come from the user. You may *suggest* hints,
   texts and chapter structure, but confirm facts before building questions on them.
5. **Respect copyright/brands.** Don't add copyrighted artwork, logos or characters on your own; use the
   user's own photos, emoji or generic images.

## 1. Interview the user

Ask in the user's language, a few questions at a time (not all at once). Offer sensible defaults.
Skip what is already answered.

**Basics**
- Who is it for, and what do you call them? (name/nickname for the greeting and lock screen)
- Occasion? (birthday, anniversary, Christmas, "just because"…)
- Language of the game: English (`en`) or Czech (`cs`)? (others: override strings via `texts`)
- Tone: romantic, funny, nerdy, sweet? Any inside jokes to sprinkle in?

**Unlock**
- Which date unlocks the game? (anniversary, first date… must be a date they'll know) → `password`
- Three escalating hints shown after wrong attempts → `public.lockHints`

**Reward** (pick one)
- 🎟️ Voucher / code (massage, spa, concert, trip…): the full code, what it's for, how to redeem it.
  Split the code into as many parts as there are code chapters (usually 4) → `code`, `reward`.
- 💌 Message / surprise only: the final message → `code: []`, `reward.message`.
- 🎮 No reward, just the games → `code: []`, `word: ""`, short `reward` (e.g. "I love you").
- Final word (optional): e.g. `RELAX`, `SPA`, `PARIS`, `LOVE`. Ask: **Wordle** (recommended, 5 letters, nothing is
  revealed before the finale) or **anagram** (letters spread over the chapters, one or two each, **scrambled order**
  so the header doesn't spell the word early).

**Memories** – collect 10–20 items, each with as many of these as possible:
- what happened, **exact date** (D.M.YYYY), **place** (city/landmark), **photo(s)**, a hint, a fun "correct!" line.
  Good sources: first date, first trip, first camping, concerts, holidays, pets, funny fails, tattoos, food.

**Games**
- Which chapters? Default order: `dates` → `match3` → `map` → `timeline` → `pexeso`.
  Drop or repeat types freely (2–6 chapters works well).
- `match3`: does the recipient love match‑3 games? Personalise 5 tiles: emoji or their own pictures
  (pet, favourite drink, snack, hobby) – ideally PNGs with a transparent background.
- Difficulty: casual or challenging?

**Photos**
- Ask the user to put photos into `photos/` (or point you to a folder). Supported: jpg, jpeg, png, webp, svg.
  Convert HEIC first (macOS: `sips -s format jpeg in.heic --out out.jpg`, or `pip install pillow-heif`).
- Rename to short kebab‑case names (`first-date.jpg`, `camping-1.jpg`) and use those names in the config.
- Check photos for anything the user may not want online (documents, other people's faces, addresses).

**Hosting**
- Where will it live? Needs **HTTPS** (own server, Netlify Drop, Cloudflare Pages, Vercel…). Ask for the URL.

## 2. Map answers → config

1. `cp config/quest.example.json config/quest.json`, set `"photosDir": "photos"`, then edit.
2. Chapter recipes:
   - `dates`: 3–5 memories with exact dates; 1–3 photos each; hint = month/season + a nudge.
   - `map`: 3–5 places with photos; get coordinates for the place (landmark/town; ask if unsure);
     radius `r` 5–10 km for towns, 20–30 km for regions; `center`/`zoom` to frame all places (zoom 4 = Europe, 6 = country).
   - `timeline`: 5–7 dated memories; `order` = true chronological order; `start` = a shuffled order.
     Don't reveal dates in the labels. Hint = relative clues ("X was first, Y was the newest").
   - `pexeso`: exactly 8 photos for `pairs`; 1–3 `riddles` with integer answers – e.g. *days between two
     known dates*. **Compute these with code** (e.g. Python `datetime`), never by hand, and mention leap years in the hint.
   - `puzzle`: 3–6 favourite photos, recognisable even in pieces; `rows`/`cols` 3×3 (2×2 is quick, 4×4 is hard on a phone).
     Photos are centre-cropped to squares, so pick ones with the subject in the middle.
   - `match3`: 3 levels, increasing difficulty. Goals: tile index (0–4) → count, or `"soil": true`
     (water all `x` cells of `soil`). Typical: L1 20 moves / 2×18 tiles; L2 24 moves / soil + 25; L3 28 moves / heart‑shaped soil + 2 tile goals.
3. Code: either give `"code": n` to the chapters that reveal part `n` (0‑based, in order of play), or set
   `"codeReveal"` to how many characters each chapter unlocks (one number per chapter, summing to the code length –
   e.g. a 14‑character code over 6 chapters → `[2,2,2,2,3,3]`). Ask whether the code should stay blurred until tapped (`"hideCode": true`).
   Finale: `"finalGame": "wordle"` guesses `word` (5 letters work best, accents don't need typing, optional `wordleHint`
   shown only before the last try), or `"anagram"`, where letters across all chapters must be exactly the letters of `word`.
4. Write all texts in the chosen language and the user's tone. HTML (`<b>`, `<br>`) is allowed in
   `intro`, `introNote`, `lockText` and `reward.message`.

## 3. Build & test

```bash
pip install -r requirements.txt
python build.py                        # validates config/quest.json → dist/index.html
python -m http.server 8000 -d dist     # then open http://localhost:8000 (WebCrypto needs https or localhost)
```

- Fix every config error the build reports.
- Play it through (or at least unlock + open every chapter). If you can run a headless browser
  (e.g. Playwright), automate: unlock with the date, answer each question, check the finale.
- Useful in the browser console after unlocking: `D` (decrypted config), `S` (progress),
  `go('home' | 'final' | '<chapter index>')`, `complete(i)` to mark a chapter done.
- Progress is stored in `localStorage` under `public.storageKey` – change the key (or use the
  "Reset progress" button at the bottom of the chapter list) to start fresh.
- Show the user screenshots if you can, and **ask them to test it on their phone** before sending it.

## 4. Deploy

- Upload `dist/index.html` (single file) to the user's HTTPS host, e.g. `scp dist/index.html server:/var/www/quest/index.html`.
- Don't publish the personal build to a public GitHub Pages site unless the user explicitly wants that
  (remember the date is brute‑forceable).
- After deploying, open the real URL once and check the map loads (it needs the internet).

## 5. Handover checklist

- [ ] Unlock date works; wrong dates show the hints.
- [ ] Every answer was confirmed by the user; riddle numbers computed in code.
- [ ] Letters spell `word`; code parts in the right order; reward text and code are correct.
- [ ] Photos look good on a phone (no sensitive content).
- [ ] Nothing personal is tracked by git (`git status` is clean except intended changes).
- [ ] Tell the user: the unlock date, how to reset progress, and that they should try it on their phone first.

## Repo map

| Path | What |
|---|---|
| `src/engine.html` | The game engine (HTML/CSS/JS). Placeholders `__PUBLIC__`, `__I18N__`, `__SALT__`, `__IV__`, `__DATA__` are filled by the build. |
| `src/i18n.js` | Built‑in UI strings (`en`, `cs`). Add a language by adding a block. |
| `build.py` | Validates config, embeds & resizes photos, encrypts, writes one HTML file. |
| `config/quest.example.json` | Demo quest (generic, safe to commit). |
| `config/quest.json` | **Private** quest – git‑ignored. |
| `demo/photos/` | Generic illustrated demo photos (generated by `tools/make_demo_photos.py`). |
| `photos/` | **Private** photos – git‑ignored. |
| `docs/` | Demo build + README screenshots (GitHub Pages ready). |
