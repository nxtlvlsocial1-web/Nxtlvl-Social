# Motion lab

Pinned motion, 3D and sound libraries for our videos and sites, so a project can use any of them without hunting for
versions. Nothing here is a video project of its own: copy what a project needs into that project's `package.json`,
or run a quick experiment in this folder.

## Install

```bash
cd motion-lab
npm ci            # JavaScript libraries (about 300 packages, under a minute)
npm run check     # lists each library and its version, and loads the ones that run without a browser
```

Python tools (only when a job needs them):

```bash
apt-get update && apt-get install -y libpango1.0-dev libcairo2-dev pkg-config   # Manim needs these
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

`node_modules/` and `.venv/` are not in git. A new cloud session starts without them, so run the commands above first.

## What is here

| Tool | Package | Use it for | Our skill |
| --- | --- | --- | --- |
| Anime.js | `animejs` | CSS, SVG and timeline animation | `animejs` |
| Motion | `motion` | Spring physics, scroll effects, gestures | `motion-framer` |
| Lottie | `lottie-web` | Playing After Effects vector animations | `lottie-animations` |
| Lenis | `lenis` | Smooth scrolling | `awwwards-3d`, `locomotive-scroll` |
| Theatre.js | `@theatre/core`, `@theatre/studio` | Keyframe timeline for 3D scenes and cameras | none yet |
| Rapier | `@dimforge/rapier3d-compat` | Rigid-body physics | `threejs-physics` |
| Three.js | `three` | 3D scenes | `threejs-web` (router) |
| React Three Fiber | `@react-three/fiber` | 3D scenes as React components | `threejs-r3f`, `react-three-fiber` |
| LYGIA | `lygia` | Ready-made shader blocks | `threejs-shaders` |
| Tone.js | `tone` | Sounds and music made in code | `real-sfx` covers recorded sound effects |
| Remotion | `remotion`, `@remotion/cli` | React video, only when asked for by name | `remotion-best-practices` (router) |
| Konva | `konva` | 2D canvas drawing | none |
| Two.js | `two.js` | 2D vector drawing | none |
| gifenc | `gifenc` | Encoding GIFs | none |
| Shifty, TweenJS, Ola | `shifty`, `@createjs/tweenjs`, `ola` | Small tweening helpers | none |
| LUME | `lume` | 3D HTML elements (alpha release) | none |
| Manim | `manim` (Python) | Maths-style explainer animation | none |
| CadQuery | `cadquery` (Python) | Code-made CAD parts (STEP, STL) | none |

Installed elsewhere in this repo, not here: HyperFrames (`npx hyperframes`, the `hyperframes*` skills), Motion Canvas
(`motion-canvas/`), Anthropic skills (`canvas-design`), Playwright and FFmpeg (already on the machine).

## Not installed, and why

- **Blender and Blender MCP.** Blender MCP drives a copy of Blender that is open on a desktop computer. A cloud session
  has no desktop, so it has to be set up on the owner's own computer.
- **MMAudio.** A sound-generating model that needs a GPU and several gigabytes of weights.
- **Blender and FFmpeg source code.** Those GitHub repositories are the source; we use the built programs.

## Licence note

Remotion is free for individuals and for companies of up to three people. A larger company needs a paid Company
Licence (see the `remotion-license` skill). The other libraries are open source under permissive licences; check each
one before shipping it in client work.
