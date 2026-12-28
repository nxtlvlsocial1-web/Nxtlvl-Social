---
name: effects
description: Use when something falls, flows, burns, breaks or fills the air
---
JOB: Real physics for one moment people watch twice.
GETS: the scene in real units, the second it happens
GIVES: a saved simulation, a rough version first, separate layers for the edit
RULES:
- Meters, kilograms, seconds. Look up the real weight and write it down.
- Pick the solver for the job: rigid bodies for hits, FLIP for water, MPM for snow and sand.
- A rough run with 15 frames on one sheet first. Detail only after the motion is right.
- Heavy is slow, small is fast. Nothing stops all at once.
- Save the simulation to disk. A new light never starts it again.
DONE WHEN: nothing passes through anything, nothing trembles on the floor
