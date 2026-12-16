#!/usr/bin/env python3
"""Generates the generic illustrated demo 'photos' (SVG) used by config/quest.example.json."""
import os
OUT = os.path.join(os.path.dirname(__file__), "..", "demo", "photos")
os.makedirs(OUT, exist_ok=True)

# name: (emoji, caption, color top, color bottom, extra emoji)
PHOTOS = {
    "first-date":  ("☕", "Our first coffee", "#ffb6a3", "#a2577a", "🥐"),
    "concert":     ("🎸", "That concert",     "#5b2a86", "#f15bb5", "🎶"),
    "camping":     ("⛺", "First camping trip", "#2d6a4f", "#95d5b2", "🌲"),
    "campfire":    ("🔥", "Campfire night",   "#14213d", "#fca311", "✨"),
    "snowman":     ("⛄", "Snowman day",      "#a9d6e5", "#ffffff", "❄️"),
    "picnic":      ("🧺", "Picnic in the park", "#90be6d", "#f9c74f", "🌼"),
    "beach":       ("🏖️", "Beach holiday",    "#48cae4", "#ffe5b4", "🐚"),
    "mountains":   ("🏔️", "Mountain hike",    "#457b9d", "#e9f5db", "🥾"),
    "summit":      ("🚩", "We made it to the top!", "#1d3557", "#a8dadc", "⛰️"),
    "roadtrip":    ("🚗", "Road trip",        "#ff9f1c", "#ffbf69", "🗺️"),
    "eiffel":      ("🗼", "Paris",            "#cdb4db", "#ffafcc", "🥖"),
    "colosseum":   ("🏛️", "Rome",             "#e9c46a", "#f4a261", "🍝"),
    "prague":      ("🏰", "Prague",           "#6d597a", "#e56b6f", "🌉"),
    "bigben":      ("🕰️", "London",           "#577590", "#c9d6df", "☂️"),
    "breakfast":   ("🥞", "Best breakfast ever", "#ffd6a5", "#ff9b85", "🍓"),
    "movie-night": ("🍿", "Movie night",      "#22223b", "#9a8c98", "🎬"),
}

TPL = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 1000" width="800" height="1000">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="0.4" y2="1">
      <stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.5" cy="0.45" r="0.5">
      <stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="800" height="1000" fill="url(#g)"/>
  <circle cx="130" cy="160" r="90" fill="#fff" opacity=".12"/>
  <circle cx="690" cy="300" r="140" fill="#fff" opacity=".10"/>
  <circle cx="610" cy="880" r="110" fill="#000" opacity=".06"/>
  <circle cx="400" cy="440" r="300" fill="url(#glow)"/>
  <text x="400" y="520" font-size="300" text-anchor="middle" dominant-baseline="middle">{e}</text>
  <text x="640" y="190" font-size="110" text-anchor="middle" dominant-baseline="middle" transform="rotate(14 640 190)">{x}</text>
  <rect x="80" y="830" width="640" height="104" rx="52" fill="#fff" opacity=".85"/>
  <text x="400" y="884" font-size="46" font-family="Georgia, serif" font-weight="700" fill="#2a1b2e" text-anchor="middle" dominant-baseline="middle">{cap}</text>
</svg>
"""
for name, (e, cap, c1, c2, x) in PHOTOS.items():
    with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8") as f:
        f.write(TPL.format(e=e, cap=cap, c1=c1, c2=c2, x=x))
print(f"wrote {len(PHOTOS)} demo photos to demo/photos/")
