# AFTERDARK FILES: true-story reels (9:16)

Real cases told as 3D reels for @nxtlvlafterdark: each one sets the documented facts against the myths that grew
around them. The scenes are a small Three.js engine rendered frame by frame in headless Chromium; narration is
local Kokoro TTS; the score and weather are synthesized; overlays are ASS subtitles burned in with libass.

| Step | Command (from this folder) |
| --- | --- |
| Voice + timeline | `python3 build/narrate.py <story>` (reads `stories/<story>.json`, writes `out/<story>/voice.wav`, `timeline.json`) |
| Test stills | `node build/frames.mjs still <story> out/test shot@seconds,...` |
| Frames (detached) | `build/render.sh <story> 2` (skips frames already on disk, so delete a range to redo it) |
| Mix, overlays, MP4 | `python3 build/assemble.py <story>` -> `renders/afterdark_true-<story>_reels_9x16.mp4` |

`build/join.sh <story>` bundles `engine/core.js`, `engine/sea.js`, `engine/stories/<story>.js` and `engine/run.js`
into `engine/assets/<story>.js` (generated, not committed). `engine/assets/vendor/` holds three.js (not committed:
copy it from `afterdark-longform/engine/assets/vendor/`). Sound hits come from the HyperFrames SFX library
(Pixabay Content License). Every claim in a script is checked against sources before voicing.
