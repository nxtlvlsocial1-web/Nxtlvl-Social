# Introduction reel, 9:16

28 seconds, 1080 x 1920, 30 frames a second, cut to 120 beats a minute. It introduces Nxtlvlsocial.ai and loops: the last frame is the first one.

Status: first version, waiting for the owner's yes. Not posted anywhere.

## How it is made

- `film/engine.js` draws one frame: a 3D scene, drawn type on top, a transition between two shots, hits (shake, colour split, shock wave, punch) and motion blur from six in-between pictures.
- `film/scenes.js` holds the shots, `film/film.js` the cut: which shot is on when, how one turns into the next, where the picture is hit.
- `shoot.mjs OUT FROM TO 6` writes frames as JPG, `render.sh OUT 6` writes all 840 in three processes (about 6 minutes on 4 cores, no cost).
- `cues.py` lists every sound and its moment, `finish.sh NAME` joins frames and sound. `heard.py` measures how far each sound stands over the music.

The pictures of the app are not in this repository. They are recordings of the real app, run locally with made-up data.

## What is real and what is not

- Every app screen is the real app. "Tembu Hill Tea", its people, its numbers, the kettlebell, robot, chai, candle and oil brands are made up. The film says "Example brand and numbers" where numbers are shown.
- "27 skills" counts the four looks on the product branch `agent/stage`. Post the film only after that branch is released.

## Sources

| What | Source | Licence |
| --- | --- | --- |
| Music and every effect | `sound-sources.md` | CC0 1.0 |
| Tea pouring clip in the editing shot | Pexels, from clips 7613267, 5929432, 16560417, 9800128, 8507747 and 5929419 | Pexels licence, free for paid work |
| The six product films | our own 3D and artwork, rendered by our editor | ours |
| Fonts | Archivo, Geist | SIL Open Font Licence 1.1 |
| three.js 0.188 | https://github.com/mrdoob/three.js | MIT |

One open point about the music: "Vengeance" in the track's title is also the name of a commercial sample pack. The author released the track as CC0; whether it holds samples from that pack could not be checked.
