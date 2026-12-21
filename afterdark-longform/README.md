# AFTERDARK FILES: long-form episodes (YouTube, 16:9)

Narrated horror stories from Maple Street, the town of the reel `afterdark-shadow-9x16` (FILE 01). Each episode is
7.5 to 9.6 minutes, 1920x1080, 24 fps. Account: nxtlvlafterdark (YouTube, posted through Motion Reel).

| File | Story                   | Published (UTC, 21 Dec 2026) |
| ---- | ----------------------- | ---------------------------- |
| 02   | The One Light Rule      | 01:09                        |
| 03   | 13 Maple Street         | 02:10                        |
| 04   | The October Truck       | 03:10                        |
| 05   | The 3 AM Wave           | 04:10                        |
| 06   | The Snowman Rule        | 05:10                        |
| 07   | The Thirteenth Caroler  | 06:10                        |

## How an episode is made (from this folder)

1. `stories/fileNN-*.txt`: the story, with `[scene id]`, `[card TEXT]`, `[title]` and `[outro]` directives.
2. `python3 build/narrate.py stories/fileNN-*.txt`: Kokoro narration (local, Apache-2.0), `out/fileNN/voice.wav` and
   `timeline.json` (scene cuts, cards, word times).
3. Stills: `engine/` is the 3D town of FILE 01 turned into a stills renderer (`town_core.js` + `town_scenes.js`, joined
   into `engine/assets/town.js`; copy `assets/vendor/three` from the reel project). `node build/stills.mjs out/stills
   id:a,id:b,...` renders each scene's two framings at 2400x1350; `node build/cards.mjs` renders the 2D cards (phone,
   newspaper, notebook, album, hospital, laptop) and the title and end cards.
4. `python3 build/assemble.py fileNN`: slow camera moves and crossfades over the stills (OpenCV), captions, chapter
   cards and the REC overlay (ASS), an original score and ambience composed in code, mixed under the voice at
   -14 LUFS; H.264/AAC, well under Motion Reel's 300 MB limit. `build/qa.sh fileNN` makes a 16-frame contact sheet.
5. `python3 build/meta.py fileNN`: the YouTube title and description, with chapters from the timeline.
6. `build/upload.sh FILE URL PART_SIZE` sends the parts Motion Reel's `start_upload` asks for.

`out/` (narration, stills, MP4s) is not committed.
