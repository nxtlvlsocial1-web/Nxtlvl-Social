# The Transplant (9:16)

A smart speaker on an operating table gets a new brain. 1080x1920, 30 fps, about 34 s, voiceover by the owner.

- `tools/brain.py`, `tools/drape.py`, `tools/pcb.py`: make the brain, the surgical sheet and the circuit board in `assets/`.
- `blender/theatre.py`: the set, the speaker, the robot arms and the seven key shots (`hook scalpel lift flatline donor implant awake`).
- `tools/finish.sh IN OUT`: halo, colour, grain on one frame.

Stills: `blender -b --factory-startup --python blender/theatre.py -- stills 1080 1920 256 hook lift`

Facts: github.com/Gamer92000/echo-dot-assist (only listed Echo models; the unlock can brick the device; needs a Linux PC and Home Assistant).
No company logos: the speaker is a plain one, blue light stands for Alexa, orange for Claude.
