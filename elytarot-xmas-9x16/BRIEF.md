---
workflow: general-video
flow: automation
storyboard: no
message: "Your Christmas tarot message: pick a card. Full reading at elytarot.com"
destination: instagram-reels
aspect: 9:16
language: en
length: 27s
voice: Kokoro bf_emma (local; ElevenLabs had 9 credits left, library voices need a paid plan)
brand: Ely Tarot (brands/elytarot/brand.md)
cta: "elytarot.com / Link in bio"
---

# Ely Tarot Christmas pick-a-card reel

3D (three.js, elyscene.js): a velvet reading table on a snowy Christmas night with a tree, candles, gifts, bokeh and gold
dust. Three face-down Ely Tarot cards, "pick a card 1, 2 or 3" (numbers follow the cards), then each card flips: The Star,
The Sun, Wheel of Fortune (original gold line art). CTA: logo on a cream disc, ELY TAROT, the three cards fanned,
elytarot.com button. Script: plan/vo_lines.tsv. Post caption: plan/post_caption.txt.

## Build
1. Voice lines: Kokoro bf_emma, speed 0.95 (see plan/vo_lines.tsv), then `python3 build/voice.py`, `python3 build/mix_audio.py`
2. `npx hyperframes check`, then `setsid nohup bash build/render_draft.sh > /dev/null 2>&1 < /dev/null &`
