# NXTLVLSOCIAL.AI: 5 GitHub repos that turn Claude Code into a video editor (Instagram Reels, 9:16, 47.7 s), v1

Owner: "Recreate this video ... visuals like this ... my colour theme ... looks better and cool ... don't use [its]
background audio ... our own motion, emotion ... lower skip rate, higher retention." Reference: refs/ref_76772.mp4 (67 s,
@princegupta.ai). Recreated in its look (paper background, big top captions with a framed accent word, a 1-5 step
tracker, GitHub repo cards, mini UIs, a pixel mascot, dark intro and outro) in NXTLVLSOCIAL.AI colours, with an original
pixel mascot (the reference's resembles Claude Code's own mascot, which is Anthropic's branding), our own motion, voice
(Kokoro af_heart), sound (Openverse CC0/CC BY) and music bed. No footage, audio or graphics from the reference. 20 s
shorter than the reference for retention; the hook and the first visual land on frame 1.

Build: build/vo_kok.py + vo_pick.py + relabel.py, build/generate.py (DOM + GSAP, CSS 3D), build/sfx_mix.py.

## Audit of the reference

- Strong: list hook with an open loop ("the last one has almost 93,000 stars"), clean light cards, framed accent words,
  a progress tracker that tells viewers how far along they are.
- Weak: 67 s (over our 60 s cap; long for a list), a talking-head-free middle with static cards, out-of-date star counts
  (four of five), three stretched claims, background music that can get the reel muted or claimed.
- Fixed here: 47.7 s; every card moves (3D flips, typing prompts, a transcript whose "ums" get cut, a pipeline that ticks
  off script / visuals / voice / edit, a link that turns into a filmstrip); today's star counts; claims as each README
  states them; our own audio.

## Facts used (each README, checked 2026-11-30)

| Repo | Stars | What the script says | Source line |
|---|---|---|---|
| cth9191/animate (MIT) | 2.6k | /animate, animates in code, styles like cut paper and pixel art | 7 built-in styles incl. cut paper, pixel, math explainer |
| nexu-io/openmotion (Apache-2.0) | 18k | rebuilds a reference video's shots, transitions, pacing with your brand | "recreate it with your own brand kit"; "rebuilds its shots and transitions" |
| browser-use/video-use (MIT) | 32k | edits footage from the transcript, cuts ums and bad takes | "Cuts out filler words (umm, uh, false starts)"; "Pick the best take" |
| OpenMontageInc/OpenMontage (AGPL-3.0) | 85k | no footage needed; topic to script, visuals, voice, edit | "researches your topic ... writes and narrates the script ... renders the final video" |
| heygen-com/hyperframes (Apache-2.0) | 93k | paste your website link, it turns it into a launch video | "launch videos ... from your website ... Paste your URL" |

The reference's counts were older (2.3k, 17k, 31k, 72k). Its stretches were toned down: OpenMotion works from "a reference
video" (not "any video"), OpenMontage "finds" visuals on its free path, HyperFrames makes "a launch video" from a site (not
"the whole site").

## Script and arc

| Voiceover | Beat |
|---|---|
| Five free GitHub repos that turn Claude Code into a full video editor. The last one has 93,000 stars. | hook 70 (number + open loop) |
| One: Animate. Type /animate with your idea, and it animates it in code, in styles like cut paper and pixel art. | first peak |
| Two: OpenMotion. Give it a reference video, and it rebuilds the shots, transitions and pacing with your own brand. | peak |
| Three: video-use. It edits your real footage from the transcript, and cuts the ums and bad takes. | release |
| Four: OpenMontage. No footage needed. Give it a topic, and it writes the script, finds visuals, voices it and edits it. | peak |
| And five: HyperFrames by HeyGen. Paste your website link, and it turns it into a launch video. | payoff (the 93k one) |
| Send this to the friend still editing by hand. | share trigger |
| Comment EDIT, and I'll send you all five. | CTA |

Hook variants to test:
- A (built): "Five free GitHub repos that turn Claude Code into a full video editor. The last one has 93,000 stars."
- B: "Stop paying for video editors. These five repos turn Claude Code into one."
- C: "This one cuts every 'um' out of your video automatically. It's number three of five."

## Post description (ready to paste)

```
Comment "EDIT" and I'll send you all five links.

Five free GitHub repos that turn Claude Code into a full video editor. The last one has 93,000 stars.

1. Animate: type /animate with your idea and it animates it in code, in styles like cut paper, pixel art and math explainers
2. OpenMotion: give it a reference video and it rebuilds the shots, transitions and pacing with your own brand
3. video-use: edits your real footage from the transcript and cuts the ums and bad takes
4. OpenMontage: no footage needed. Give it a topic and it writes the script, finds visuals, voices it and edits it
5. HyperFrames by HeyGen: paste your website link and it turns it into a launch video

Send this to the friend still editing by hand.

Music: "Funky Nurykabe (Spinningmerkaba Mix)" by ccMixter, CC BY 3.0
Sounds: "Bubble Pop - High Pitched Short" by elmasmalo1, CC BY 3.0; "Upgrade" by mokasza, CC BY 4.0

#claudecode #videoediting #aitools #opensource #aivideo
claude code video editor, ai video editing, free video editor github, animate claude skill, openmotion, video use, openmontage, hyperframes heygen, edit video with ai, claude code tools
```

## Auto-DM for EDIT (links and setup only)

```
1. Animate: https://github.com/cth9191/animate
   In Claude Code: /plugin marketplace add cth9191/animate
   then: /plugin install animate@animate

2. OpenMotion: https://github.com/nexu-io/openmotion
   npx skills add nexu-io/openmotion --skill openmotion
   then ask Claude Code to connect its Cloud MCP

3. video-use: https://github.com/browser-use/video-use
   Paste the setup prompt from the README into Claude Code (needs an ElevenLabs API key)

4. OpenMontage: https://github.com/calesthio/OpenMontage
   git clone https://github.com/calesthio/OpenMontage.git
   cd OpenMontage && make setup, then open the folder in Claude Code

5. HyperFrames: https://github.com/heygen-com/hyperframes
   npx skills add heygen-com/hyperframes
```

Notes:
- When posting: turn on the "AI label" (Advanced settings); the voiceover is synthetic.
- Paid keys, said plainly in the DM where they matter: video-use needs ElevenLabs (footage audio is uploaded there);
  OpenMotion's generated media and OpenMontage's AI images/music need provider keys (OpenMontage's free path uses stock
  footage and a local voice). OpenMontage is AGPL-3.0.
- Star counts from shields.io on 2026-11-30; recheck on posting day.
- The mascot is an original NXTLVLSOCIAL.AI pixel character. GitHub names appear as text; no GitHub or Anthropic logos.
- Credits: music CC BY 3.0 (Jamendo 1468789); sound effects from Openverse (plan/sfx_credits.txt), CC0 except the two CC BY
  sounds credited above.
