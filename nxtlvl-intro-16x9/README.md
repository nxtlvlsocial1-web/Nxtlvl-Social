# Introduction film, 16:9

60 seconds, 1920 x 1080, 60 frames a second, on a grid of 120 beats a minute. For YouTube, LinkedIn and X. It introduces Nxtlvlsocial.ai with flowing motion and no hard cuts.

Status: third version. The owner liked the first (44 seconds) and asked for the AI tools and more edits; after the second (52 seconds) they asked for real logos of the AI tools and the channels, no "soon", and a livelier opening. A fresh pair of eyes then found two bent logos, loose letter spacing and a restless logo wall; all fixed. Not posted anywhere.

## The idea

One rounded shape, the pink step of the logo, glides through the whole film and becomes a part of the real app each time: the box you type in, the radar, a finding, the cursor in the script, the reel, a day in the calendar, a reply, a lead, a creator. So there are no hard cuts, no flashes and no shakes.

## How it is made

- `film/engine.js` draws one frame: a 3D scene, drawn type on top, the travelling shape between two scenes, and motion blur from in-between pictures.
- `film/scenes.js` holds the scenes, `film/film.js` the list of changes: when the shape leaves one scene and arrives in the next.
- `film/open.js` is the opening (0 to 6 s): the climber runs up the work, one job on every beat, leaps and lands as the logo.
- `film/logos.js` is the wall of logos (6 to 15.75 s): Claude, then ten AI marks, then five channels. Its files go into `film/logos/` and are not in this repository; the list is below.
- `film/more.js` holds the four edit looks at full size (28.4 to 34.35 s). Times inside the older scenes stay as they were; `film.js` moves them.
- `longer60.py` makes the 60 second music from whole bars of the 44 second one. `draw60.sh` draws only the new frames, `join60.sh` joins them with the second version, keeps the "Example brand and numbers" line on screen as long as the finding card, and adds the sound. `set.kern` in the engine puts letters where the whole word puts them; the scenes kept from the second version were drawn without it.
- `shoot.mjs OUT FROM TO 6` writes frames as JPG, `render.sh OUT 6` writes all 3,600 in three processes (about 20 minutes on 4 cores, no cost); that needs the recordings of the app again. Frames that exist are kept.
- `smooth.py FOLDER` measures the change from frame to frame and names jumps, still stretches and empty stretches.
- `cues.py` lists every sound and its moment, `finish.sh NAME` joins frames and sound. `heard.py` measures how far each sound stands over the music.

The pictures of the app are not in this repository. They are recordings of the real app, run locally with made-up data.

## What is real and what is not

- Every app screen is the real app. "Tembu Hill Tea", its people, its numbers and the other brands are made up. The film says "Example brand and numbers" where numbers are shown.
- The reply in the replies scene is the app's own "Reply rules" screen: a rule a person approved writes a draft, and a person presses Send.
- "Works with your AI." The product connects to Claude over MCP (tried with Claude Code on 28 December 2026). Claude, OpenAI, Gemini and open models through an own endpoint (Llama, Mistral, DeepSeek, Qwen, OpenRouter, Ollama) are built in with the customer's own key, tested against stand-ins only, not with a real paid key. Cursor is in the connection guide and has not been tried.
- "Your channels. One plan." The planner holds posts for Instagram, Facebook, YouTube, TikTok and LinkedIn. Instagram and Facebook are connected; the other three wait for their platform's approval.
- The logos belong to their owners; we are not affiliated with them. The owner decided on 24 and 26 December 2026 and again on 1 January 2027 to show them. Anthropic, OpenAI, Google, TikTok and LinkedIn ask for permission first; the request text is in the product repository (`docs/LOGO-PERMISSIONS.md`) and has not been sent.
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
| Logos of Gemini, Llama (Meta), Mistral, DeepSeek, Qwen, Ollama, Instagram, Facebook, TikTok | simple-icons 16.41.0, https://github.com/simple-icons/simple-icons | drawings CC0 1.0; the marks are trademarks of their owners |
| Logos of OpenAI and LinkedIn | simple-icons 13.21.0 (later versions no longer carry them) | the same |
| Claude spark | Anthropic press kit, unaltered | trademark of Anthropic |
| Cursor cube | https://cursor.com/brand | trademark of its owner |
| OpenRouter glyph | https://openrouter.ai/brand | trademark of its owner |
| YouTube icon, white | https://developers.google.com/youtube/terms/branding-guidelines | trademark of Google |
| three.js 0.188 | https://github.com/mrdoob/three.js | MIT |

Credit line: Music: "Introducing the Pre-roll" by Lee Rosevere, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Edited and sped up. https://archive.org/details/leerosevere_musicforpodcasts_5
