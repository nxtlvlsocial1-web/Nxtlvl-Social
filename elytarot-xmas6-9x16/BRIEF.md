# Ely Tarot: six Christmas reels (30 s, 9:16)

Ask: six new Christmas videos, 30 s each, all 3D, built on curiosity and connection. Brand: Ely Tarot (brands/elytarot/brand.md).
Made as code-rendered 3D (HyperFrames + three.js) with an ElevenLabs voiceover, so no generative-AI footage is involved.
Drafts go to the agency first; finals only after approval; nothing is uploaded or scheduled from here.

| Reel | Hook | 3D | Card(s) | Engagement ask |
| --- | --- | --- | --- | --- |
| ep1 Pick a gift | "Three gifts. One of them is meant for you." | three wrapped boxes, lids pop, cards rise | Sun, Empress, Magician | comment which gift |
| ep2 Snow globe | "If this snow globe found you..." | globe, snow swirls then settles, two lights meet | Lovers | send the message |
| ep3 Door 24 | "There's one door left on the calendar." | advent wall, camera pushes to door 24 | World | save for New Year |
| ep4 The letter | "This letter arrived for you on Christmas Eve." | envelope, wax seal cracks, card slides out | Strength | save this |
| ep5 Pause on a card | "Pause the video on a card." | wreath, card face flickers through four | Star, Sun, Moon, Wheel | comment your card |
| ep6 A candle | "If there's an empty chair at your table..." | window, candle lights, Star rises from the flame | Star | share it |

How it is built
- build/scripts.py: the six scripts; each chunk is one caption. build/voice.py: ElevenLabs "Sarah" + whisper word timings.
- build/make.py: writes build/out/ep1..ep6.html (and the cue times the 3D uses) and copies one to index.html.
- xmas6.js: the 3D layer, one scene per episode. build/mix_audio.py: voice + music + effects per episode.
- build/snap.sh ep3 "0.3,8" for snapshots; build/render_draft.sh renders all six (run detached).
