# lemon-waitlist-9x16: how it's built

Run everything from the project root.

1. Footage: the client clip (IMG_5147.mov, not in git) re-encoded with a light grade and a keyframe every frame-second:
   `ffmpeg -i IMG_5147.mov -an -vf "eq=contrast=1.05:saturation=1.12:gamma=0.98,unsharp=5:5:0.35" -c:v libx264 -crf 17 -g 30 -keyint_min 30 -pix_fmt yuv420p -movflags +faststart -r 30 assets/video/a-roll.mp4`
2. Voice: the clip's own audio, cleaned:
   `ffmpeg -i IMG_5147.mov -vn -af "highpass=f=80,afftdn=nf=-32,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=3,alimiter=limit=0.89" -ar 48000 -ac 1 assets/audio/voice.wav`
3. Word timings: `npx hyperframes transcribe` with `small.en` for the English and `small --language hi` for the Hinglish
   stretch (9.3-21.3 s), checked against the audio's own pauses; the approved script words are typed into `WORDS` in
   `index.html` with those times.
4. Music: `build/music.py 11` (MusicGen, needs torch + transformers), then `python3 build/music_fit.py 11` cuts the
   rumble MusicGen leaves at the end and loops whole bars to 33 s -> `assets/audio/music.wav`.
5. Mix: `python3 build/mix.py` -> `assets/sfx/*.wav` and `assets/audio/mix.wav` (voice + ducked music + SFX).
6. Render, detached: `setsid nohup bash build/render.sh draft <name> > /dev/null 2>&1 < /dev/null &`
   (`delivery` for the final, only after the owner approves the draft). Output in `renders/` (not in git).
