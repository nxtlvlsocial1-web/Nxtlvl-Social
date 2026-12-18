---
name: watch-reel
description: Watch an Instagram reel, YouTube video or Short, or an uploaded clip from its link, break down how it was shot, and turn it into AI video prompts for YouMind (Seedance 2.0, Veo, Grok Imagine, MiniMax Hailuo). Use when someone sends a reel or YouTube link as a reference, says "watch this", "see this reel", "break this down", "how was this shot", "make me something like this", or wants AI video prompt ideas from a reference.
---

# Watch a reel, then write prompts from it

Two jobs: **see** the reference (frames, cuts, words, caption, numbers), then **write** original AI video
prompts that borrow its moves, not its content.

A watched reel is a reference only. Never reuse its footage, and never write a prompt that recreates a specific
creator's video, face, characters, logo or branded look. Take the structure (hook, shot order, camera, pacing,
lighting, sound) and put the person's own subject in it.

## 1. See it

Try the free tool first, then the paid fallback.

```bash
# Free: yt-dlp. Works for most Instagram reels; YouTube gives info and transcript but no picture from cloud machines.
python3 tools/see_link.py URL --out OUT_DIR

# Fallback: YepAPI + ElevenLabs. Use when see_link.py is refused (Instagram "rate-limit for accessing posts
# anonymously", login required) or when a YouTube video needs frames.
python3 .claude/skills/watch-reel/scripts/watch.py URL OUT_DIR [--frames 12] [--no-transcript]

# A file the person uploaded or downloaded on their phone:
python3 tools/see_link.py --file VIDEO.mp4 --out OUT_DIR
python3 .claude/skills/watch-reel/scripts/watch.py VIDEO.mp4 OUT_DIR
```

`watch.py` writes `summary.md` (creator, length, views, likes, shot count, cut times, caption, transcript),
`sheet.jpg` (evenly spaced frames), `cuts.jpg` (one frame per shot, Instagram and files only), `frames/`,
`transcript.txt`, `meta.json` and, for Instagram and files, `video.mp4`.

Costs, all small: Instagram about $0.01 per reel (YepAPI); YouTube about $0.02 plus $0.01 per frame, so the
default 12 frames is about $0.15, and `--frames 6` halves it; ElevenLabs speech-to-text by audio length. In cloud
sessions both keys are injected by the network proxy (placeholders in the script are replaced). Locally, set
`YEPAPI_KEY` and `ELEVENLABS_API_KEY`. Never pass the owner's cookies or pose as a browser. If both routes fail,
ask for the file.

Then **look** at `sheet.jpg` and `cuts.jpg` with the Read tool, and read `summary.md`. Look at single frames in
`frames/` when a moment needs detail (text on screen, a product, a transition).

## 2. Break it down

Write a short breakdown, in this order, from what you saw and heard, not guessed:

1. **Hook (first 1 to 2 s):** what grabs attention, and how (motion, text, sound, a question, a reveal).
2. **Shots:** a numbered list with start time, shot size, camera move, subject and action. Use the cut times.
3. **Look:** lighting, colour grade, lens feel, style (live action, 3D, anime, stop-motion, ...).
4. **Pacing:** shot count, average shot length, where it speeds up or holds.
5. **Sound and words:** music feel, sound effects, voiceover or dialogue, on-screen text.
6. **Why it works:** one or two lines, with the numbers (views, likes) if public.

## 3. Write the prompts

Ask which YouMind model they will use if they haven't said, then write 3 prompts by default: one close to the
reference's structure with their subject, and two variations (another setting or genre, another style).
Each prompt names subject, action, setting, time or weather, shot size, camera move, lens, lighting, style,
colour grade, mood, sound, aspect ratio and length.

Shape each prompt for the model chosen in YouMind:

| Model | Shape | Length |
| --- | --- | --- |
| Seedance 2.0 | Timed shot list: `Shot 1 (0–3s): ...`, `Shot 2 (3–7s): ...`, then Look, Sound, Format lines. Good for copying a reference's cut structure. | up to about 15 s |
| Veo | One paragraph. Spell out the audio (`Audio: ...`), put spoken lines in quotes, end with `No subtitles or on-screen text.` unless text is wanted. Turn the sound switch on in YouMind. | 8 s |
| Grok Imagine | Short and punchy: subject and action, setting, shot and move, style, light, mood, sound. Set length and ratio in YouMind. | about 6 s |
| MiniMax Hailuo | Start with a bracketed camera command: `[Push in]`, `[Pull out]`, `[Pan left]`, `[Truck right]`, `[Tilt up]`, `[Pedestal up]`, `[Zoom in]`, `[Tracking shot]`, `[Shake]`, `[Static shot]`. Leave out sound if YouMind shows no sound switch for it. | about 6 s |

A reel longer than one clip becomes a sequence: one prompt per clip, same subject description and look line in
each so the clips match, and say how to join them.

Put each prompt in its own code block so it can be copied. For endless extra ideas in the same shapes, point
them to the Video prompt forge page (https://claude.ai/artifact/7gzbFGEdRnnCPoDLAhznaB): lock the parts taken
from the reference and re-roll the rest.

## Saving to YouMind

If the `youmind` skill and CLI are set up (see CLAUDE.md), offer to save the breakdown and prompts to a YouMind
board. Ask before saving.
