---
workflow: general-video
flow: automation
storyboard: no
message: "When you need divine guidance, ask Ely."
destination: instagram-reels
aspect: 9:16
language: en
length: 30.5s
voice: Kokoro bf_emma (local); client script used verbatim (spoken "Ellie Tarot"; on screen "Ely Tarot"; "Devine" corrected to "Divine")
brand: Ely Tarot (brands/elytarot/brand.md)
cta: "elytarot.com / Link in bio"
---

# Ask Ely Tarot, glowing 3D reel

Client script: plan/client_script.txt. Spoken lines: plan/vo_lines.tsv.
3D (glowscene.js): a lone figure (fresnel-glow silhouette) on a floating rock in a dark void, wrapped in tangled threads;
on "Ask Ely Tarot" a spark falls, light bursts, the threads unwind into Ely's golden spiral and she glows gold; tarot cards,
an armillary sphere and a lotus appear on "Tarot / universal wisdom / spiritual practices"; a beam of divine light;
the camera pushes into a crystal ball ("closer than you think"); end card in front of the spiral with the tagline.

## Build
1. Kokoro bf_emma speed 0.95 for each line in plan/vo_lines.tsv, then `python3 build/voice.py`, `python3 build/mix_audio.py`
2. `npx hyperframes check`, then `setsid nohup bash build/render_draft.sh > /dev/null 2>&1 < /dev/null &`
