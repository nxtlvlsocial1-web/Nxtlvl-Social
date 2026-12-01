---
workflow: general-video
flow: automation
storyboard: no
message: "This Christmas, give yourself the gift of guidance. When you need divine guidance, ask Ely."
destination: instagram-reels
aspect: 9:16
language: en
length: 29.5s
voice: Kokoro bf_emma (local); client script used verbatim (spoken "Ellie"; on screen "Ely"; emojis left out of on-screen text and captions)
brand: Ely Tarot (brands/elytarot/brand.md)
cta: "elytarot.com / Link in bio"
---

# Ask Ely Tarot, Christmas glowing 3D reel

Client script: plan/client_script.txt. Built from elytarot-guidance-9x16 (scene: xmasglow.js) with snowfall, a tree made of
light beside her (it lights up on "Ask Ely Tarot"), topic chips (love, relationships, career, life), a "clarity" star flare
and a glowing gift box that opens with light on "the gift of guidance". End card with the tagline.

## Build
1. Kokoro bf_emma speed 0.95 for each line in plan/vo_lines.tsv, then `python3 build/voice.py`, `python3 build/mix_audio.py`
2. `npx hyperframes check`, then `setsid nohup bash build/render_draft.sh > /dev/null 2>&1 < /dev/null &`
