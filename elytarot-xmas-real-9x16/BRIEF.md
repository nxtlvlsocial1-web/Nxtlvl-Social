---
workflow: general-video
flow: automation
storyboard: no
message: "This Christmas, give yourself the gift of guidance. When you need divine guidance, ask Ely."
destination: instagram-reels
aspect: 9:16
language: en
length: 29.5s
voice: Kokoro bf_emma (same track as elytarot-xmas-guidance-9x16)
brand: Ely Tarot (brands/elytarot/brand.md)
cta: "elytarot.com / Link in bio"
---

# Ask Ely Tarot, Christmas: real people + 3D light

The client asked for real, relatable humans. AI generation had no credits (Higgsfield 0, Flashloop 126), so this cut uses
free Pexels footage (plan/credits.md) graded to the Ely palette, one shot per spoken line, under a three.js light layer
(realfx.js, screen-blended): snow, gold dust, the golden spiral burst on "Ask Ely Tarot", gift sparkles, and glowing
gold-line tarot cards around the spiral on the end card. Audio and text timing are the same as elytarot-xmas-guidance-9x16.

## Build
1. Footage: `python3 tools/pexels_fetch.py elytarot-xmas-real-9x16/assets/video/pexels <ids from plan/credits.md>` (from the repo root)
2. Audio: copy voice.wav + mix.wav from elytarot-xmas-guidance-9x16/assets/audio (or rebuild there)
3. `npx hyperframes check`, then `setsid nohup bash build/render_draft.sh > /dev/null 2>&1 < /dev/null &`
