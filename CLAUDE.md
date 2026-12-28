# Nxtlvl Social

Nxtlvl Social makes social media content for clients. This repo holds the Claude Code skills used to
produce that content, mainly short videos built with [HyperFrames](https://github.com/heygen-com/hyperframes)
(videos authored as HTML and rendered to MP4).

## Skills

All skills live in `.claude/skills/`.

**Start here for any video request:** `/nxtlvl-social-video`. It sets our formats, brand and delivery
rules, then hands off to `/hyperframes`, which picks the right workflow.

| Need                                                    | Skill                                         |
| ------------------------------------------------------- | --------------------------------------------- |
| Our rules: formats, safe zones, captions, naming        | `nxtlvl-social-video`                         |
| Routing any video request                               | `hyperframes`                                 |
| Short motion graphic, kinetic text, stat, logo sting    | `motion-graphics`                             |
| Captions on talking-head footage                        | `embedded-captions`                           |
| Graphic overlays on interview / podcast footage         | `talking-head-recut`                          |
| Beat-synced video from a music track                    | `music-to-video`                              |
| Product or brand promo from a URL or brief              | `product-launch-video`                        |
| Explainer / listicle / how-to with no footage           | `faceless-explainer`                          |
| Longer, multi-scene or freeform video                   | `general-video`                               |
| Presentation or pitch deck                              | `slideshow`                                   |
| Bringing in a Figma design                              | `figma`                                       |
| Music, SFX, voiceover, images, logos, colour grade      | `media-use`                                   |
| Building blocks, effects, transitions                   | `hyperframes-registry`                        |
| Composition HTML, animation, audio mix, camera moves    | `hyperframes-core`, `-animation`, `-audio`, `-keyframes` |
| Design direction: palette, type, pacing                 | `hyperframes-creative`                        |
| Working with a person in Studio, storyboards            | `hyperframes-studio`                          |
| CLI: init, check, preview, render, troubleshooting      | `hyperframes-cli`                             |
| SEO audit or fixes for a site we build                  | `seo` (routes to `seo-audit`, `seo-page`, …)  |
| Titles, cover text and video openings (Chinese)         | `dbs-title-cover-intro`                       |
| Polish/tune existing UI motion: durations, easing, stagger | `transitions-polish`                 |
| Visual style for music videos and moody edits (angelcore / hyperpop) | `taste`                    |
| iOS apps: control motorized camera docks / subject tracking (Swift) | `dockkit`                 |
| Talking-head / lip-sync videos via fal.ai (stub, see note) | `fal-lip-sync`                       |
| Remotion (React) video, only when explicitly asked     | `remotion-best-practices` (router to `remotion-create`, `-markup`, `-captions`, `-render`, …); `remotion` is the old stub |
| Animation-principles guidance for After Effects / Premiere motion | `video-motion-graphics`      |
| Ad / product / e-commerce video production via fal.ai   | `commercial`                                  |
| UGC-style creator ads, testimonials, founder clips      | `ugc`                                         |
| Campaign kits and paid-social variants                  | `marketing`                                   |
| Multi-shot stories, storyboards, shot lists             | `storytelling`                                |
| Shot language, camera, lighting, colour grade prompts   | `cinematography`                              |
| Prompting a specific fal model / choosing a default one | `fal-prompting`, `model-routing`              |
| Title and outro frames: glitch, light-leak, logo outro  | `frame-glitch-title`, `frame-light-leak-cinema`, `frame-logo-outro` |
| Frame-sequence video (HyperFrames / Remotion style)     | `video-hyperframes`                           |
| Old opening-hook diagnosis, only when asked by name (Chinese) | `dbs-hook` (deprecated)                 |

**Marketing, SEO and AI search (added December 2026):**

| Need                                                    | Skill                                         |
| ------------------------------------------------------- | --------------------------------------------- |
| Marketing judgement calls: ads, pricing, offers, launch, CRO, emails, cold email, PR, referrals (52 skills) | `ads`, `pricing`, `offers`, `launch`, `cro`, `emails`, `cold-email`, `public-relations`, `marketing-plan`, `marketing-ideas`, … (`coreyhaines31/marketingskills`) |
| Paid-media analysis from exports: CPA diagnostics, fatigue, budget split, pacing, audits, client reports (45) | `cpa-diagnostics`, `creative-fatigue-detection`, `ad-spend-allocator`, `meta-ads-audit`, `client-report-narratives`, … (`Ryze-AI-Adgent/marketing-engineering-skills`) |
| Search Console and GA4 based SEO: audit, keyword research, rank tracking, content briefs, backlinks | `seo-audit-gsc`, `keyword-research`, `rank-tracking`, `content-brief`, `competitor-gap`, `backlink-check`, `seo-vs-ads`, `ai-visibility` |
| GEO / AEO audits and reports (AI search visibility)     | `geo`, `geo-audit`, `geo-citability`, `geo-llmstxt`, `geo-report`, `geo-schema`, … (`zubair-trabzada/geo-seo-claude`); `geo-optimizer` (needs `pip install geo-optimizer-skill`) |
| GTM content pipeline: brand research, keywords, prompts people ask AI, content plan, SEO/GEO pages, backlinks | `research-brand`, `research-keywords`, `geo-content-research`, `geo-content-planning`, `write-seo-geo-content`, `audit-website-aeo`, `improve-aeo-geo`, `build-backlinks` |

**3D and motion websites:**

| Need                                                    | Skill                                         |
| ------------------------------------------------------- | --------------------------------------------- |
| Any Three.js job: scene, materials, lighting, shaders, R3F, performance, debugging (24) | `threejs-web` (router), `threejs-scene`, `threejs-materials`, `threejs-r3f`, `threejs-performance`, … |
| Awwwards-style scroll-driven 3D site (Three.js + GSAP + Lenis) | `awwwards-3d`                              |
| Brief to animated website, measured in a real browser   | `brief2motion`                                |
| R3F scaffold, scroll-linked 3D, post-processing, asset compression | `scaffold-3d-site`, `scroll-3d-scene`, `add-postprocessing`, `optimize-3d-assets` |
| Procedural 3D scenes, product reels, scroll films, cursor-following mascot, transparent video, frame-exact capture | `threejs-scene`, `render-reel`, `scroll-film`, `cursor-rig`, `alpha-cutout`, `frame-capture`, `motion-assets`, `site-check` |

**Anti-slop design and UI taste:**

| Need                                                    | Skill                                         |
| ------------------------------------------------------- | --------------------------------------------- |
| Catalogue of AI-design tells and fixes; anti-slop writing | `deslop-ui`, `deslop-writing`              |
| Strict anti-slop UI gate, premium design and UX judging  | `no-slop`, `perfect-design`, `perfect-ux`, `reality-skill`, `truth-serum`, `anti-slop-design` |
| UI taste from real product screens (Linear, Stripe, Vercel style) | `ui-taste` (its 460 MB screen library is gitignored; fetch with `npx skills add rob1-alt/ui-taste`) |
| Design on the Superdesign canvas; Figma variables from tokens | `superdesign`, `ux-skill-foundations`     |
| Branded diagrams and charts as HTML/SVG/PNG             | `diagram-design`                              |
| Colour palettes with WCAG checks; brand identity sets   | `color-palette-designer`, `brand-identity`    |
| Design skills and accessibility (small)                 | `design-skill-os`                             |
| Dashboards, forms and tables without the AI look: plain defaults and a pass / revise checklist | `no-slop-ui` |
| UI motion (Emil Kowalski): build, review, audit, remove, sequence, frame rate, gestures, naming an effect | `emil-design-eng`, `animate`, `review-animations`, `improve-animations`, `remove-animations`, `choreograph`, `animation-performance`, `gestures`, `interrupt-ui`, `animation-vocabulary` (with `apple-design`, `find-animation-opportunities`) |
| Premium motion on our website: decide what should move with exact values, and find AI-slop motion | `better-motion`, `design-motion-principles` (start with its audit) |
| Surfaces, type and layout detail; one ranked report; review of a change | `better-ui`, `better-typography`, `better-layout`, `better-interface`, `interface-review` |
| Scroll storytelling and scoring a page's scroll; words that light up with the scroll | `cinematic-scroll`, `scroll-audit`, `scroll-scrubbed-word-reveal` |
| Text effects and page transitions with GSAP on plain HTML | `animaxxing`, `gsap-vanilla` |
| Browser-native page transitions and scroll animations, no library | `frontend-impl-view-transitions-scroll-animations`, `page-transition-animation` |
| Buttons, toggles, toasts; line drawings; reduced motion; slow animations; 152 review rules | `micro-interaction`, `svg-animation`, `accessible-animation`, `optimize-web-animations`, `userinterface-wiki` |
| Hardening a web UI: phone feel, worst-case data, layout shift, how good products solve it, turning corrections into rules | `mobile-native`, `break-ui`, `fix-layout-shift`, `ui-research`, `learn-taste` |
| Redline pass on an AI-looking screen: a direction from the product itself, then spacing, colour, icons, copy, type, layout, details, visuals and motion in order | `unslop` |

**Carousels and static graphics:**

| Need                                                    | Skill                                         |
| ------------------------------------------------------- | --------------------------------------------- |
| Carousel structure, slide-by-slide copy, post captions  | `social`                                      |
| Website and landing-page copy, headlines, CTAs         | `copywriting`                                 |
| Remove AI slop from captions, scripts, emails, site copy | `zero-slop`                                 |
| Content pillars, calendars, what to post and where      | `content-strategy`                            |
| Designing posters, slides and graphics as PNG / PDF     | `canvas-design`                               |
| Still images: social graphics, banners, mockups, OG     | `image`                                       |
| Paid-social ad statics, hooks, ad copy variations       | `ad-creative`                                 |
| AI product photos, lifestyle shots, ad packs (Higgsfield) | `higgsfield-product-photoshoot`             |
| General AI image / video generation (Higgsfield)        | `higgsfield-generate`                         |
| Client brand systems: palette, logo, social templates   | `higgsfield-brandkit`                         |
| YouTube thumbnails, Reel / Shorts covers                | `higgsfield-youtube-thumbnail`                |

**Product engineering (added 26 December 2026), for product code such as `backend/` and the SaaS, not for video projects:**

| Need                                                    | Skill                                         |
| ------------------------------------------------------- | --------------------------------------------- |
| Spec before code, task breakdown, building in thin slices | `spec-driven-development`, `planning-and-task-breakdown`, `incremental-implementation` |
| Test first, find the root cause of a bug, prove it works before saying so | `test-driven-development`, `systematic-debugging`, `verification-before-completion` |
| Least-code mode; plain-English review of a change or a whole repo; ledger of `shortcut:` comments | `ponytail`, `ponytail-review`, `ponytail-audit`, `ponytail-debt` |
| Acting on review comments without blind agreement       | `receiving-code-review`                       |
| API and module boundaries; checking an approach against official docs | `api-and-interface-design`, `source-driven-development` |
| Writing code that is safe: input, auth, secrets, uploads, dependencies | `security-and-hardening`               |
| Security audit of a codebase or review of one change (Cloudflare) | `security-audit` (a full audit starts many agents and can cost tens of dollars: show its estimate first) |
| Speed: profiling, slow queries, Core Web Vitals (LCP, INP, CLS) | `performance-optimization`, `core-web-vitals` |
| WCAG 2.2 accessibility audit and fixes                  | `accessibility`                               |
| Testing a local web app in a real browser (Playwright)  | `webapp-testing`                              |
| CI pipelines, logging / metrics / alerts, launch checklist and rollback, ADRs and docs | `ci-cd-and-automation`, `observability-and-instrumentation`, `shipping-and-launch`, `documentation-and-adrs` |

All skills except our own are third-party, and their versions are pinned in `skills-lock.json`:

- HyperFrames skills: `heygen-com/hyperframes`
- `image`, `social`, `ad-creative`, `copywriting`, `content-strategy`: `coreyhaines31/marketingskills`
- `higgsfield-*`: `higgsfield-ai/skills`
- `canvas-design`: `anthropics/skills`
- `dbs-*`: `dontbesilent2025/dbskill`
- `transitions-polish`: `jakubantalik/transitions.dev`
- `taste`: `affaan-m/ecc`
- `dockkit`: `dpearson2699/swift-ios-skills`
- `fal-lip-sync`, `remotion`, `frame-*`, `video-hyperframes`: `nexu-io/open-design`
- `remotion-*` (14 skills, the official set): `remotion-dev/skills`. Remotion is free for companies of up to three people;
  above that it needs a paid Company Licence (`remotion-license`)
- `video-motion-graphics`: `dylantarre/animation-principles`
- `zero-slop`: `manavmishra/ZeroSlop`, the portable skill only. Install or update it with
  `npx skills add https://github.com/manavmishra/ZeroSlop/tree/main/skills/zero-slop --agent claude-code -y`; the repo root brings
  the author's development files (including their own CLAUDE.md). Its scripts are local; never run its remote `deslop` service unasked.
- fal skills (`commercial`, `ugc`, `marketing`, `storytelling`, `cinematography`, `fal-prompting`,
  `model-routing`): `fal-ai-community/skills`
- December 2026 additions, all pinned in `skills-lock.json`: `coreyhaines31/marketingskills` (full set), `Ryze-AI-Adgent/marketing-engineering-skills`,
  `Ryze-AI-Adgent/open-seo-mcp-claude-skills` (its `seo-audit` is installed as `seo-audit-gsc` so it does not replace claude-seo's),
  `zubair-trabzada/geo-seo-claude`, `Auriti-Labs/geo-optimizer-skill` (skill files only; the Python package is installed with pip),
  `onvoyage-ai/gtm-engineer-skills`, `Moh4696/open-3d-skills`, `cesartevisual/threejs-skills`, `skinnye/3d-web-pack`,
  `tsogjavklann/awwwards-3d` and `qualixar/brief2motion` (copied in by hand because their SKILL.md front matter does not parse;
  only the description line is quoted), `superdesigndev/superdesign-skill`, `Laith0003/ux-skill`, `rob1-alt/ui-taste`,
  `Ferousco-dev/anti-slop-design`, `kmaida/deslop-skills`, `lcsxu/zero-slop`, `cathrynlavery/diagram-design`,
  `frhscopex/design-skill-os`, `visualife/color-palette-designer-skill`, `darbycommunal344/brand-identity-skill`.
  `nicohodt/claude-code-ui-ux-skill` was tried and dropped: it is a copy of `ui-ux-pro-max` that overwrites the original with
  a smaller database.
- 26 December 2026 additions, all pinned in `skills-lock.json`: `obra/superpowers` (4 of its 15 skills), `addyosmani/agent-skills`
  (11 of 26), `addyosmani/web-quality-skills` (2 of 6; its `seo` and `performance` would overwrite ours), `DietrichGebert/ponytail`
  (4 of 7), `cloudflare/security-audit-skill`, `anthropics/skills` (`webapp-testing`). Skills only: these projects' plugins also
  carry session hooks and bootstrap skills (`using-superpowers`, `brainstorming`) that take over every request; do not add them.
- Design post of 26 December 2026, pinned in `skills-lock.json`: `LeoStehlik/no-slop-ui` and `emilkowalski/skills` (17 of 23;
  its `prototype` would overwrite ours; the rest are a router, React and React Native guides and Swift). Checked and left out:
  `flohoeller/affectui` (React 19 only, and most of its components need a paid key), `prathameshagrawal/design-anti-slop`
  (MIT is stated in its README but it has no licence file) and `agshinrajabov/no-slop-design` (its `shoot.py` fetches pages
  posing as a browser and runs their scripts in Chrome with the sandbox off; do not add it). `impeccable`, `hallmark` and the
  `ui-ux-pro-max` set are behind their sources; read the changes before updating them. `Leonxlnx/taste-skill` is now 122 MB
  upstream, so keep the copy we have.
- `unslop`: `heydamir/unslop` (CC BY 4.0: keep the author's credit line in the skill). It asks before generating any image; its
  `snapshot.mjs` and `story.mjs` open pages in a local browser only when a person asks for them. `Leonxlnx/taste-skill` 2.6 was
  asked for on 26 December 2026 and not updated: it is 122 MB and now declares a Stop hook (`scripts/gate.mjs`), so it needs the
  owner's yes first.
- Motion set of 28 December 2026, pinned in `skills-lock.json`, all MIT, no hooks and no scripts: `jakubkrehel/skills` (6 of 17),
  `kylezantos/design-motion-principles`, `iart-ai/web-animation-skills` (4 of 9), `OpenAEC-Foundation/Frontend-Design-Claude-Skill-Package`
  (1 of 36), `MustBeSimo/cinematic-scroll-skill` (2 of 3), `raphaelsalaja/userinterface-wiki`, `johnpolacek/animaxxing-skills` (2 of 10),
  `MengTo/Skills` (2). Left out: MengTo's `animation-systems` (its default entrance is the fade and rise that makes sites look
  generated) and `masked-reveal` (demo photos with unclear rights), `rshvr/elite-web-design` and `stolinski/motion-skills` (no licence
  file). For our site the rule is less motion with a reason; `better-motion` wins where two of these disagree.

Don't edit them by hand. Update one with:

```bash
npx skills add <source-repo> --skill <name> --agent claude-code -y
```

The `seo*` skills and `.claude/agents/seo-*.md` (except `seo-audit-gsc`, `seo-bing`, `seo-posthog`, `seo-shopify` and `seo-vs-ads`, which come from the Ryze pack) are third-party too ([claude-seo](https://github.com/AgriciDaniel/claude-seo)
v2.5.0, copied in with `${CLAUDE_PLUGIN_ROOT}` paths rewritten to `.claude/skills/...`). Do not reinstall it with `npx skills add`: that replaces the rewritten paths and deletes the runtime files. Build its Python runtime once per
machine with `.claude/skills/seo/scripts/claude-seo setup`; run its scripts with `.claude/skills/seo/scripts/claude-seo run <script>.py`.

The design and UI skills (`ui-ux-pro-max`, `frontend-design`, `design-taste-frontend`, `web-design-guidelines`, `impeccable`,
the `plugin87/ux-ui-agent-skills` set such as `critique`, `a11y-audit`, `design-review`, and others listed in `skills-lock.json`)
are third-party as well. Don't edit them by hand; update them with `npx skills update -p -y`.

The `plugin87/ux-ui-agent-skills` set expects its shared kit (tokens/, workflows/) at the repo root, which `npx skills add` does
not install; without it those skills only apply their SKILL.md rules.

Our own skills (currently `nxtlvl-social-video`) are ours to edit.

## Setup

- Node.js 22 or newer and FFmpeg.
- Run the CLI as `npx hyperframes ...`.
- The fal skills call the `genmedia` CLI and need a fal.ai account and API key; they spend credits, so confirm the cost before generating.
- Voiceover and generated music need a HeyGen account (`npx hyperframes auth`) or a Gemini API key.
- The `higgsfield-*` skills need the `higgsfield` CLI and a Higgsfield account (`higgsfield auth login`);
  each generation spends Higgsfield credits.
- Telemetry: set `HYPERFRAMES_NO_TELEMETRY=1` to turn it off.
- Seeing a reel from its link: `python3 tools/see_link.py URL --ears` (yt-dlp; frames, transcript, sound timeline).
  Never use the owner's cookies or pose as a browser; for a refused link, ask for the file and run `--file VIDEO.mp4`.
  Downloaded reels are references only, never reused.
- Pexels stock clips by id without an API key: `python3 tools/pexels_fetch.py` (prefer UHD sources).

## Repo layout

```
.claude/skills/       Claude Code skills
brands/<client>/      Brand kits: brand.md, logo.svg, fonts/ (see nxtlvl-social-video § 4); brands/nxtlvl/ is our own logo kit
                      (company.md = company facts and positioning, linkedin/ = LinkedIn page kit, banner and logo),
                      brands/nxtlvl-edits/ the editing account's logo kit (the N Disc, brand.md) and concepts
website/              Our site (generated: don't hand-edit the .html, site.css, site.js, sitemap.xml or llms.txt): home,
                      service pages (ai-marketing, ai-automation, creative-studio, website-development,
                      software-development), industries/ (clinics, real-estate, restaurants-cafes,
                      coaching-study-abroad), guides/, technology, about, contact, policies, 404, fonts/, icons, img/,
                      og-image.png, manifest. Kept by hand: robots.txt, _headers, _redirects (old URLs) and the
                      IndexNow key file (<key>.txt, its name must equal its content).
                      Deployed by the Worker in backend/, step by step in DEPLOY.md
website-src/          Source of the site: build.py holds the page builders, service-page copy and schema; guides.py the
                      guides; industries.py the industry pages; site.css and site.js the styles and scripts. Edit
                      there, then `python3 website-src/build.py`. covers.py draws guide covers and share images
                      (one line in COVERS, then `python3 website-src/covers.py`). SEO-GROWTH-PLAN.md is the
                      first-page plan. We present Nxtlvl Social as an AI startup, never as an agency
backend/              Cloudflare Worker: serves website/ and the Book-a-call API (POST /api/book -> connect@nxtlvlsocial.ai
                      via Resend); npm test runs it locally, npm run deploy ships it. scripts/indexnow.mjs tells the
                      IndexNow search engines which pages changed after a deploy. See backend/README.md
nxtlvl-social-audit/  SEO audit of website/index.html: FULL-AUDIT-REPORT.md, ACTION-PLAN.md, PDF, findings/
knowledge/            Client context exported from earlier sessions (briefs, scripts, brand rules, open items); index in
                      knowledge/README.md. Read the client's files before starting work for them
motion-canvas/        Motion Canvas project (code-driven animation in TypeScript): npm install, npm start
motion-lab/           Pinned motion, 3D and sound libraries (Anime.js, Motion, Lottie, Lenis, Theatre.js, Rapier, Three.js,
                      Tone.js, Remotion, Manim, CadQuery, …): npm ci, npm run check; what each is for is in its README.md
tools/               see_link.py (see a reel from its link), pexels_fetch.py (stock clips by id)
<project>/            One HyperFrames project per video and aspect ratio, e.g. spring-drop-9x16/
```

## Repeat clients

Before any video for these clients, read their kit in `brands/<client>/` (`brand.md` = look, `workflow.md` = process,
settings, past mistakes and the checklist for the next video) and reuse their project code as the template.
Their brief, verbatim feedback, scripts, footage list, hooks / CTAs and open items are private and live in the
`nxtlvl-client-memory` account skill, not in this public repo; load it too when it is available.

| Client | Kit | Template project |
| --- | --- | --- |
| Dr S Kokila (English talking-head reels with reference footage) | `brands/dr-kokila/` | `kokila-peace-9x16/` |
| Kanav Kesar / The Conscious Millionaire (Hinglish talking-head ads) | `brands/kanav-kesar/` | `surrender-ad-9x16/` |

Media (footage, music, renders) is not in git; ask for the raw camera files again.

## Rules

- Never render a final until the person has approved the preview.
- Never use music or images we don't have the rights to; source them through `media-use`.
- Keep rendered MP4s out of git; deliver them, don't commit them.
- Run every render detached (`setsid nohup bash <script> > /dev/null 2>&1 < /dev/null &`), never as a time-limited
  background job; render scripts stop when the picture render fails, and check every final's frames before sending.
- Sound effects: Openverse first (CC0 or CC BY only, never NC, ND or SA; record title, creator, licence and link; credit
  CC BY in the post), mixed with the `real-sfx` skill. Freesound preview files (`cdn.freesound.org/previews/...`)
  download from cloud sessions; never fake a browser. Only when downloads are refused, use the CC0 OpenGameArt packs
  (`spin-bout-u-drake/build/oga_sfx.py`) and say so.
- No emojis in post descriptions, captions or hashtag blocks we write for clients. Plain text, lists numbered "1.".

## Motion agency

This folder is also the owner's motion agency. The owner is the client-facing boss; Claude is the lead: it talks
to the owner, hands the work to the team and puts the film together.

```
NAME: Nxtlvlsocial.ai
WHAT WE MAKE: [not answered yet: product films / app launch films / explainers / social ads]
FOR WHOM: [not answered yet]
MY RATE: [not answered yet; this repository is public, so the rate is kept out of it unless the owner says otherwise]
MY FREE DAYS: [not answered yet]
MY COMPUTER: Windows laptop, NVIDIA GeForce RTX 3050 Laptop GPU (4 GB), Blender 4.5 (found on the machine; the owner has not confirmed this line)
```

new client: ... starts a job at the brief

The team is in `.claude/agents/` (producer, director, designer, animator, artist, light, camera, effects, shots,
sound, editor). The lead calls people as subagents, only the ones a job needs. A person gets only what the job
needs: the path of the brief, the files to read, what to hand back and where to save it. People work side by side
only when they do not touch the same files. Jobs live in `clients/<client>/` (see `clients/README.md`), things we
use again in `library/`, and the film tools in `tools/`: `render.py` (skips finished frames, goes on after a
stop), `sheet.py` (15 frames on one picture), `jumps.py` (jumps between neighbouring frames), `encode.py` (frames
and sound into MP4, H.264, yuv420p).

House rules:

1. Nothing goes to a client without my OK. You write the text, I send it.
2. Prices, dates and promises come from me.
3. The order is fixed: brief, idea, style frame, rough cut, final. The next step starts after a yes.
4. Every picture, font, sound, model and repo that goes into a paid film is in sources.md with a license that allows paid work.
5. Client files stay in the client's folder and never go into the library or online.
6. After the style frame, the rough cut and the final a fresh subagent that has not worked on this looks at the result and lists the three worst things.
7. Before a render of more than 10 minutes, tell me the hours and the cost.
