---
workflow: Blender (Cycles, built from code by Claude) + HyperFrames edit
page: AI.NXTLVL
title: "Studio" (what film-studio animation from Claude actually looks like)
destination: instagram-reels
aspect: 1080x1920
length: ~40 s
voiceover: recorded by the owner (English); SFX from Openverse (CC0 / CC BY), mixed under the VO
render: look-dev on CPU here; finals on the owner's laptop (RTX 3050 4 GB, Cycles OptiX) via Remote Control
status: look-dev stills; script for approval
---

## Idea

Reels keep claiming "Claude can make film-studio animation", then prove it with flat 2D shapes. This one is the proof:
every frame is a real 3D film shot that Claude built in code (Blender, path-traced light, a real lens), and it shows the
receipts. No AI video generator anywhere in it. We never name or show anyone else's reel.

- Hero: the AI.NXTLVL four-point star as a faceted glass gem with a small hot core (the one bright spot).
- World: the "ethereal" look from the owner's reference (sampled colour by colour): a soft violet ellipse of light in the
  middle of the frame (#643db7 to #7048c4) falling off to midnight (#14102b) at every edge, coarse film grain on top.
  Ice blue (#b4cfe2) only in the brightest highlights. Rendered with the Standard view so the colours land exactly.
- Camera: 85 mm, f/2, shallow focus, one move per shot.

## Script (story arc: hook mid-story with proof on frame 1, contrast peak by ~8 s, product ~60 %, CTA)

| Time | Picture | VO (owner records) | On screen |
|---|---|---|---|
| 0-3 | Frame 1 is the finished glass star, mid-turn, in full light. It completes the turn and settles | "Every 'Claude makes studio animation' reel shows you flat shapes." | Made by Claude. No AI video. |
| 3-8 | Hard cut to a flat 2D star sliding in a straight line (the "one prompt" look), then a split wipe back to the glass star | "This is what studio actually looks like. Same idea. Directed." | one prompt / directed |
| 8-13 | The star winds up (pulls back, squashes), launches, overshoots, settles; a faint motion arc draws the easing | "It's not a longer prompt. It's four decisions a studio makes on every shot. One: movement." | 1. Movement |
| 13-18 | Lights switch on one by one: flat, then the key cuts through haze, the rim traces the facets, the core ignites | "Two: light. One key, one rim, and one bright spot." | 2. Light |
| 18-23 | Rack focus from a dust mote to the star; slow push-in on a real 85 mm lens | "Three: camera. A real lens. One move." | 3. Camera |
| 23-26 | The star taps down; every motion gets a sound (glass chime, whoosh, low thud) | "Four: sound. Without it, nothing has weight." | 4. Sound |
| 26-33 | Receipts: the Claude session writing the Blender script, the render counter, "rendered on a laptop RTX 3050" | "I packed all four into one Claude skill. It writes the scene, the light and the camera, and renders it on my laptop." | the skill, the render |
| 33-37 | Finale: the star flies up through the gradient and becomes the star over the nxtlvl wordmark | "One idea in. A directed shot out." | |
| 37-40 | CTA card | "Comment STUDIO and I'll send you the skill." | Comment STUDIO |

Product (the skill) lands at ~26 s of 40 (65 %).

## Hook variants

1. Above: "Every 'Claude makes studio animation' reel shows you flat shapes."
2. "This star was made by Claude. No AI video, no After Effects." (open on the finale shot)
3. Split screen from frame 1: "one prompt" vs "directed", no VO for 1.5 s, then "Spot the difference?"

## Share trigger

Caption line: "Send this to the friend who still thinks AI animation has to look cheap."

## Still to confirm

- CTA keyword (STUDIO assumed) and the DM resource: the "Director" skill plus a one-page PDF (Creators 100X branding).
- The receipts clip: a 10-15 s screen recording of the owner running the skill.

## Production notes

- VO: ElevenLabs v4, voice "Eryn - Informative, Neutral and Measured", 46.8 s (`assets/audio/vo.mp3`); word timings in
  `plan/vo_words.json` (faster-whisper small.en). The cut follows the VO, so the reel runs ~48 s, not 40.
- Laptop render test (LAPTOP-ECAQM8QM, RTX 3050 Laptop 4 GB, Blender 4.5.17, OptiX): 1080x1920, 256 samples + OptiX
  denoise = 9 s per frame, ~1 GB VRAM. The whole reel at 24 fps (~1,150 frames) is about 3 hours.
