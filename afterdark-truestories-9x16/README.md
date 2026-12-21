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

| Story | File | Case |
| --- | --- | --- |
| 01 | `flannan` | Flannan Isles lighthouse, 1900: three keepers vanish; the wave theory vs the invented log |
| 02 | `mary` | Mary Celeste, 1872: ten people vanish from a sound ship; the Conan Doyle fiction vs the alcohol-fume theory |
| 03 | `plague` | Strasbourg's dancing plague, 1518: hundreds dance for weeks; the "fifteen deaths a day" legend vs the records |

Story files only use the shared rigs and helpers in `engine/core.js` and `engine/sea.js`; a story with no sea must hide
the sea module's rain, spray, smoke and beam in its `RESET`, or they show as a white dome at the origin.
