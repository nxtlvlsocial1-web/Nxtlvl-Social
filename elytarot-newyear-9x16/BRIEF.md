---
workflow: general-video
flow: automation
storyboard: no
destination: instagram-reels
aspect: 9:16
language: en
voice: Kokoro bf_emma (local; ElevenLabs out of credits)
brand: Ely Tarot (brands/elytarot/brand.md)
cta: "elytarot.com / Link in bio"
---

# elytarot-newyear-9x16

Part of the Ely Tarot batch (New Year pick-a-card 3D; 3 signs the Universe is guiding you; POV 3 a.m. story).
Script: plan/vo_lines.tsv. Credits: plan/credits.md. Post caption: plan/post_caption.txt.
Build: Kokoro lines -> `python3 build/voice.py` -> `python3 build/mix_audio.py` -> `npx hyperframes check` -> `setsid nohup bash build/render_draft.sh > /dev/null 2>&1 < /dev/null &`.
Real-footage reels are generated from plan/reel_spec.json with `python3 build/mkreel.py plan/reel_spec.json index.html`; footage ids in plan/credits.md (download with tools/pexels_fetch.py).
