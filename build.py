#!/usr/bin/env python3
"""
GFQuest builder – turns a quest config + photos into ONE self-contained, encrypted index.html.

    python build.py                                  # config/quest.json  (falls back to the example)
    python build.py --config config/quest.example.json --out docs/index.html

Everything except the lock screen texts is AES-GCM encrypted with a key derived (PBKDF2)
from the unlock date, so the page source doesn't reveal answers, photos or the reward.
"""
import argparse, base64, io, json, os, re, sys
from collections import Counter

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from cryptography.hazmat.primitives import hashes
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Missing dependencies – run:  pip install -r requirements.txt")

ROOT = os.path.dirname(os.path.abspath(__file__))
ITER = 150_000
TYPES = {"dates", "map", "timeline", "pexeso", "match3", "puzzle"}
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp", ".svg")


def fail(msg):
    sys.exit(f"\n✖ Config error: {msg}\n")


def norm_date(s, where):
    m = re.fullmatch(r"\s*(\d{1,2})\s*\.\s*(\d{1,2})\s*\.\s*(\d{2,4})\s*", str(s))
    if not m:
        fail(f'{where}: "{s}" is not a date in D.M.YYYY format')
    d, mo, y = (int(x) for x in m.groups())
    if y < 100:
        y += 2000
    if not (1 <= d <= 31 and 1 <= mo <= 12):
        fail(f'{where}: "{s}" is not a valid date')
    return f"{d}.{mo}.{y}"


def find_photo(photos_dir, key):
    for ext in IMG_EXT:
        p = os.path.join(photos_dir, key + ext)
        if os.path.exists(p):
            return p
    fail(f'photo "{key}" not found in {os.path.relpath(photos_dir, ROOT)}/ (looked for {", ".join(IMG_EXT)})')


def encode_photo(path, small=False):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".svg":
        svg = open(path, "rb").read()
        if small == "square":  # puzzle: fill a square, cropping the edges
            svg = re.sub(rb'<svg([^>]*?)\swidth="[^"]*"', rb'<svg\1', svg, count=1)
            svg = re.sub(rb'<svg([^>]*?)\sheight="[^"]*"', rb'<svg\1', svg, count=1)
            svg = svg.replace(b"<svg", b'<svg width="800" height="800" preserveAspectRatio="xMidYMid slice"', 1)
        return "data:image/svg+xml;base64," + base64.b64encode(svg).decode()
    im = ImageOps.exif_transpose(Image.open(path))
    has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
    if small == "square":  # puzzle photo: centre crop to a square
        w, h = im.size; m = min(w, h)
        im = im.crop(((w - m) // 2, (h - m) // 2, (w - m) // 2 + m, (h - m) // 2 + m))
    im.thumbnail((240, 240) if small is True else (800, 800) if small == "square" else (1000, 1000))
    buf = io.BytesIO()
    if has_alpha:
        im.convert("RGBA").save(buf, "PNG", optimize=True)
        mime = "image/png"
    else:
        im.convert("RGB").save(buf, "JPEG", quality=76)
        mime = "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode()


def validate_and_collect(cfg):
    """Checks the config and returns {photo_key: is_small_tile}."""
    used = {}
    word = cfg.get("word", "")
    codes = cfg.get("code", [])
    chapters = cfg.get("chapters")
    if not chapters:
        fail('"chapters" is empty')
    all_letters = []
    for n, c in enumerate(chapters, 1):
        w = f'chapter {n} ("{c.get("title", "?")}")'
        t = c.get("type")
        if t not in TYPES:
            fail(f'{w}: unknown type "{t}" – use one of {sorted(TYPES)}')
        for k in ("icon", "title"):
            if not c.get(k):
                fail(f'{w}: missing "{k}"')
        if c.get("code") is not None and not (0 <= c["code"] < len(codes)):
            fail(f'{w}: "code": {c["code"]} but "code" list has {len(codes)} parts')
        all_letters += c.get("letters", [])
        if t == "dates":
            for i, q in enumerate(c.get("items", []), 1):
                q["a"] = norm_date(q.get("a"), f"{w}, question {i}")
                for k in q.get("imgs", []):
                    used[k] = False
            if not c.get("items"):
                fail(f'{w}: "items" is empty')
        elif t == "map":
            for i, q in enumerate(c.get("items", []), 1):
                if not (isinstance(q.get("ll"), list) and len(q["ll"]) == 2):
                    fail(f'{w}, place {i}: "ll" must be [latitude, longitude]')
                q.setdefault("r", 10)
                for k in q.get("imgs", []):
                    used[k] = False
            c.setdefault("center", [48.5, 10.0])
            c.setdefault("zoom", 4)
        elif t == "timeline":
            ids = [it["id"] for it in c.get("items", [])]
            if sorted(ids) != sorted(c.get("order", [])):
                fail(f'{w}: "order" must list every item id exactly once')
            c.setdefault("start", list(reversed(c["order"])))
            if sorted(c["start"]) != sorted(ids):
                fail(f'{w}: "start" must list every item id exactly once')
            for it in c["items"]:
                used[it["img"]] = False
        elif t == "pexeso":
            for k in c.get("pairs", []):
                used[k] = False
            for r in c.get("riddles", []):
                if not isinstance(r.get("a"), int):
                    fail(f'{w}: riddle answers must be whole numbers')
        elif t == "puzzle":
            if not c.get("photos"):
                fail(f'{w}: "photos" is empty')
            if len(c["photos"]) > 30:
                fail(f'{w}: at most 30 photos')
            for k in c["photos"]:
                used["sq:" + k] = "square"   # square crop just for the puzzle
            c.setdefault("rows", 3); c.setdefault("cols", 3)
        elif t == "match3":
            if len(c.get("tiles", [])) != 5:
                fail(f'{w}: "tiles" must have exactly 5 entries (emoji or "img:photo-name")')
            for tile in c["tiles"]:
                if tile.startswith("img:"):
                    used[tile[4:]] = True
            for i, L in enumerate(c.get("levels", []), 1):
                soil = L.get("soil")
                if soil and (len(soil) != L["rows"] or any(len(r) != L["cols"] for r in soil)):
                    fail(f'{w}, level {i}: "soil" must be {L["rows"]} strings of {L["cols"]} characters')
    reveal = cfg.get("codeReveal")
    if reveal is not None:
        if len(reveal) != len(chapters) or sum(reveal) != len("".join(codes)):
            fail(f'"codeReveal" needs one number per chapter ({len(chapters)}) adding up to the code length ({len("".join(codes))})')
    final = cfg.get("finalGame", "anagram")
    if final not in ("anagram", "wordle"):
        fail('"finalGame" must be "anagram" or "wordle"')
    if final == "wordle":
        if not word:
            fail('"finalGame": "wordle" needs a "word"')
    elif word:
        if Counter(all_letters) != Counter(word):
            fail(f'the chapters\' "letters" ({"".join(all_letters)}) must be exactly the letters of "word" ({word})')
    return used


def main():
    ap = argparse.ArgumentParser(description="Build a GFQuest page")
    ap.add_argument("--config", help="path to quest config (default: config/quest.json, else the example)")
    ap.add_argument("--out", default="dist/index.html", help="output file (default: dist/index.html)")
    a = ap.parse_args()

    cfg_path = a.config or os.path.join(ROOT, "config", "quest.json")
    if not a.config and not os.path.exists(cfg_path):
        cfg_path = os.path.join(ROOT, "config", "quest.example.json")
        print("ℹ config/quest.json not found – building the DEMO from config/quest.example.json")
    with open(cfg_path, encoding="utf-8") as f:
        cfg = json.load(f)

    password = norm_date(cfg.get("password"), '"password"')
    photos_dir = os.path.join(ROOT, cfg.get("photosDir", "photos"))
    used = validate_and_collect(cfg)

    public = dict(cfg.get("public", {}))
    public["lang"] = cfg.get("lang", "en")
    secret = {k: v for k, v in cfg.items() if k not in ("password", "public", "photosDir", "lang", "$schema", "_comment")}
    secret["img"] = {k: encode_photo(find_photo(photos_dir, k.removeprefix("sq:")), small) for k, small in used.items()}

    salt, iv = os.urandom(16), os.urandom(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(password.encode())
    ct = AESGCM(key).encrypt(iv, json.dumps(secret, ensure_ascii=False).encode(), None)
    b64 = lambda x: base64.b64encode(x).decode()

    html = open(os.path.join(ROOT, "src", "engine.html"), encoding="utf-8").read()
    i18n = open(os.path.join(ROOT, "src", "i18n.js"), encoding="utf-8").read()
    html = (html.replace("__I18N__", i18n)
                .replace("__PUBLIC__", json.dumps(public, ensure_ascii=False))
                .replace("__SALT__", b64(salt)).replace("__IV__", b64(iv)).replace("__DATA__", b64(ct)))
    out = os.path.join(ROOT, a.out) if not os.path.isabs(a.out) else a.out
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✔ Built {os.path.relpath(out, ROOT)}  ({len(html)//1024} KB, {len(used)} photos, "
          f"{len(cfg['chapters'])} chapters, unlock date {password})")


if __name__ == "__main__":
    main()
