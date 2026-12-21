# Ely Tarot: 2027 problem-to-solution reels (x6)

Client request (Sunil Kumar, WhatsApp): more videos on Pregnancy, Job, House, Marriage and Reunion in 2027, plus the
issues people face in India; Tamil and Telugu versions too. Agency: "3D, under 35 s, problem first, Ely Tarot as the solution".

Format: 9:16, 1080x1920, 30 fps, 30 s, English voiceover with word captions, code-rendered 3D (three.js) in HyperFrames.
Each reel: the problem (0 to about 9 s), "Ely pulled one card for you" (branded card back falls, flips to the card),
the card's message, "Ask Ely", end card with elytarot.com.

| Ep | Problem | Card |
| --- | --- | --- |
| preg | waiting for good news, family questions | The Empress |
| job | applications with no replies | Wheel of Fortune |
| house | shifting rentals, no home of your own | The Emperor |
| marry | "when is yours?" at every wedding | The Lovers |
| reunion | someone you love far away or silent | The Sun |
| pressure | "log kya kahenge": marks, job, marriage opinions | Strength |

Build: build/scripts.py (copy) -> build/voice.py (Kokoro VO + whisper words) -> build/make.py <ep> (all six pages) ->
build/mix_audio.py -> build/snap.sh <ep> "t1,t2" -> build/render_final.sh (detached; VER=v1 by default; v1 finals delivered 21 Dec 2026, Drive folder "Ely Tarot - 2027 reels").
Tamil and Telugu: same scenes and timings plan; need translated scripts checked by a native speaker and a voice that
speaks them (Kokoro has none; ElevenLabs eleven_v4 does, once credits reset or are topped up).
