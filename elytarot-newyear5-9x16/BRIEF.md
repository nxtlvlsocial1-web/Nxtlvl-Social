# Ely Tarot: five Christmas + New Year reels (30 s, 9:16, 1080x1920)

Ask: five more reels for Christmas and New Year, with a better voiceover and better visuals, in 1080p. The agency approved
going straight to finals (no draft round). Brand: Ely Tarot (brands/elytarot/brand.md).
Made as code-rendered 3D (HyperFrames + three.js) with an ElevenLabs voiceover, so no generative-AI footage is involved.
Nothing is uploaded or scheduled from here.

| Reel | Hook | 3D | Card(s) | Engagement ask |
| --- | --- | --- | --- | --- |
| ny1 Pick an ornament | "Three ornaments. One holds your new year message." | fir tree, numbered glass ornaments shatter into cards | High Priestess, Chariot, Hierophant | which one did you pick |
| ny2 Midnight | "It's almost midnight. Twelve cards." | clock face of twelve cards, 3-2-1, fireworks | Fool | save for midnight |
| ny3 Under the tree | "One gift under the tree is still unopened." | tree made of light, gift opens | Temperance | send to someone |
| ny4 Three fireworks | "Three fireworks. Three messages for 2027." | city skyline, each firework collapses into a card | Emperor, Justice, Judgement | comment your number |
| ny5 The lantern | "Before the year ends, think of one thing to let go of." | sky lantern rises, its light becomes the Hermit | Hermit | comment one word |

What is better than elytarot-xmas6-9x16
- Voice: ElevenLabs eleven_v4 (newer model) with delivery tags, voice "Lily"; timed pauses before each reveal.
- Picture: 4x multisampled anti-aliasing through the bloom chain, card art at 2x resolution, fireworks with trails,
  physical glass ornaments, word-by-word gold karaoke captions. Rendered at delivery quality.

How it is built
- build/scripts.py: the five scripts; each chunk is one caption. build/voice.py: ElevenLabs + pause trim + whisper word timings.
- build/make.py: writes build/out/ny1..ny5.html (and the cue times the 3D uses) and copies one to index.html; STRETCH adds pauses.
- ny5.js: the 3D layer, one scene per reel. build/mix_audio.py: voice (with the added pauses) + music + effects per reel.
- build/snap.sh ny3 "0.3,8" for snapshots; build/render_final.sh renders all five at delivery quality (run detached).
