# Introduction film, 16:9

52 seconds, 1920 x 1080, 60 frames a second, on a grid of 120 beats a minute. For YouTube, LinkedIn and X. It introduces Nxtlvlsocial.ai with calm, flowing motion and loops: the last frame is the first one.

Status: second version. The first (44 seconds) was liked by the owner, who asked for the AI tools it connects with and for more of the edits. Not posted anywhere.

## The idea

One rounded shape, the pink step of the logo, glides through the whole film and becomes a part of the real app each time: the box you type in, the radar, a finding, the cursor in the script, the reel, a day in the calendar, a reply, a lead, a creator. So there are no hard cuts, no flashes and no shakes.

## How it is made

- `film/engine.js` draws one frame: a 3D scene, drawn type on top, the travelling shape between two scenes, and motion blur from in-between pictures.
- `film/scenes.js` holds the scenes, `film/film.js` the list of changes: when the shape leaves one scene and arrives in the next.
- `film/more.js` holds the two added scenes: the wheel of AI tools (2.4 to 6.4 s) and the four edit looks at full size (20.4 to 26.35 s). Times inside the older scenes stay as they were; `film.js` moves them by 4 and by 8 seconds.
- `longer.py` makes the 52 second music from whole bars of the 44 second one. `longer.sh` draws only the new frames and joins them into the first version. `redraw.sh` draws a few of them again and joins once more.
- `shoot.mjs OUT FROM TO 6` writes frames as JPG, `render.sh OUT 6` writes all 2,640 in three processes (about 15 minutes on 4 cores, no cost). Frames that exist are kept.
- `smooth.py FOLDER` measures the change from frame to frame and names jumps, still stretches and empty stretches.
- `cues.py` lists every sound and its moment, `finish.sh NAME` joins frames and sound. `heard.py` measures how far each sound stands over the music.

The pictures of the app are not in this repository. They are recordings of the real app, run locally with made-up data.

## What is real and what is not

- Every app screen is the real app. "Tembu Hill Tea", its people, its numbers and the other brands are made up. The film says "Example brand and numbers" where numbers are shown.
- The reply in the replies scene is the app's own "Reply rules" screen: a rule a person approved writes a draft, and a person presses Send.
- The big words say "Works with" for Claude only, then "Soon with" for Gemini, ChatGPT and Cursor; under them, "Claude first. The others are coming." Claude Code was connected to the product on 28 December 2026. Gemini, ChatGPT, Cursor and the other names have not been tried with a real account. Change the line when they have. The names are typed, without logos; they belong to their owners and we are not affiliated with them.
- "27 skills" counts the four looks on the product branch `agent/stage`. Post the film only after that branch is released.

## Sources

| What | Source | Licence |
| --- | --- | --- |
| Music | "Introducing the Pre-roll" by Lee Rosevere, https://archive.org/details/leerosevere_musicforpodcasts_5 | CC BY 4.0: the credit line must be in every post |
| Soft effects | `sound-sources.md` | CC0 1.0 |
| Keys, clicks, hops, card slide | `../nxtlvl-intro-9x16/sound-sources.md` | CC0 1.0 |
| Tea pouring clip in the editing scene | Pexels clip 7613267 | Pexels licence, free for paid work |
| The product films in the wall | our own 3D and artwork, rendered by our editor | ours |
| Fonts | Archivo, Geist | SIL Open Font Licence 1.1 |
| three.js 0.188 | https://github.com/mrdoob/three.js | MIT |

Credit line: Music: "Introducing the Pre-roll" by Lee Rosevere, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Edited and sped up. https://archive.org/details/leerosevere_musicforpodcasts_5
