# NXTLVLSOCIAL.AI: same prompt, same Claude, five skills (Instagram Reels, 9:16, 34.4 s), v1

Owner: "create full video ... starting out of Claude ... voiceover, effects, animation ... under 40 seconds."
A real before/after, not a mock-up. One identical prompt was run twice:

> Build a landing page for Kettlewick, a small-batch coffee subscription. One HTML file, no external images.

- demo/plain: no skills (an agent told not to use any). It invented a "4.9 / 5 from 2,300+ subscribers" rating, a
  testimonial from "Maya R., subscriber since 2023", prices and a "50% off your first bag" offer.
- demo/skills: Hallmark (Vellum theme, its rules and anti-slop gates applied by hand; its bundled scripts are blocked in
  this environment) and Animate (press 0.97 / 120 ms, hover 120 ms, a 300 ms staggered entrance, one ease-out curve
  cubic-bezier(0.16, 1, 0.3, 1)). It invented nothing: the price reads "price to come", and there are no fake reviews.
- demo/poster: the Canvas Design skill ("Slow Bloom" poster, 1080x1350 PNG + PDF).
- demo/dna/design-dna.json: the Design DNA skill run on the skills page (colours, fonts, style, motion).
- This video: HyperFrames (index.html, rendered with `npx hyperframes render`).

Build: build/vo_kok.py + vo_pick.py + relabel.py (Kokoro af_heart), build/capture_targets.cjs (the framed spots on the two
pages), assets/js/scene.js (3D), build/generate.py, build/sfx_mix.py.

## Script and arc

| Voiceover | Beat |
|---|---|
| Same prompt. Same Claude. Only one has five free skills. | hook 70 (before/after formula); the terminal types the prompt, two windows slide out |
| Without them, Claude made up a 4.9 star rating, and a fake review. | first peak (the contrast, framed in red on the real page) |
| With Hallmark, it put the order form first, and faked nothing. | peak |
| Animate tuned every press and hover, using Emil Kowalski's rules. | release |
| Design DNA turned the page into a style file Claude can reuse. | peak |
| Canvas Design, from Anthropic, made the poster. | release |
| And HyperFrames made this whole video. | twist |
| Send this to the friend whose AI sites all look the same. | share trigger |
| Comment DESIGN, and I'll send you all five. | CTA |

Hook variants to test:
- A (built): "Same prompt. Same Claude. Only one has five free skills."
- B: "Without skills, Claude made up a 4.9 star rating for my site. With them, it faked nothing."
- C: "Claude isn't bad at design. It's just missing these five free skills."

## Post description (ready to paste)

```
Comment "DESIGN" and I'll send you all five skills.

Same prompt. Same Claude. Only one had five free skills installed.

The prompt: build a landing page for a small coffee subscription.

Without skills, Claude made up a 4.9 star rating, a customer review and a discount, none of it real.

With skills:
1. Hallmark designed the page, put the order form first and faked nothing
2. Animate tuned every press and hover, using Emil Kowalski's animation rules
3. Design DNA turned the finished page into a style file Claude can reuse
4. Canvas Design, from Anthropic, made the poster
5. HyperFrames made this whole video

Send this to the friend whose AI sites all look the same.

Music: "Funky Nurykabe (Spinningmerkaba Mix)" by ccMixter, CC BY 3.0
Sounds: "Bubble Pop - High Pitched Short" by elmasmalo1, CC BY 3.0; "Upgrade" by mokasza, CC BY 4.0

#claudecode #claude #aidesign #webdesign #aitools
claude code skills, claude design skills, ai website design, hallmark skill, emil kowalski animation, design dna, canvas design anthropic, hyperframes, ai landing page, claude code tips
```

## Auto-DM for DESIGN (links and setup only)

```
Install each in a terminal (Claude Code):

1. Hallmark: https://github.com/nutlope/hallmark
   npx skills add nutlope/hallmark --skill hallmark --agent claude-code -y

2. Animate: https://github.com/emilkowalski/skills
   npx skills add emilkowalski/skills --skill animate --agent claude-code -y

3. Design DNA: https://github.com/zanwei/design-dna
   npx skills add zanwei/design-dna --skill design-dna --agent claude-code -y

4. Canvas Design: https://github.com/anthropics/skills
   npx skills add anthropics/skills --skill canvas-design --agent claude-code -y

5. HyperFrames: https://github.com/heygen-com/hyperframes
   npx skills add heygen-com/hyperframes --agent claude-code -y
```

Notes:
- When posting: turn on the "AI label" (Advanced settings); the voiceover is synthetic.
- Kettlewick is a fictional brand made up for the test.
- The Animate skill is built on Emil Kowalski's animation philosophy (its own words); it is not by him personally, so the
  script says "using Emil Kowalski's rules".
- Star counts (2026-11-29): anthropics/skills 202k, heygen-com/hyperframes 93k, nutlope/hallmark 63k,
  emilkowalski/skills 61k, zanwei/design-dna 2.2k (not used in the video).
- Credits: music CC BY 3.0 (Jamendo 1468789); sound effects from Openverse (plan/sfx_credits.txt), CC0 except the two CC BY
  sounds credited above.
