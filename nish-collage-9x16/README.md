# Nish Jewels photo collages (9 s, 1080x1920)

Two cut-out collage films in the layered style of a client reference: `panther.py` (She's Awake, Feline Muse Ring) and
`peacock.py` (Eyes on You, Blue Aura Hoops). The jewellery is the shop's own product photo, cut out, never redrawn.

    python panther.py OUTDIR 0 3.7 5.6 7.8     # film times in seconds, one PNG each
    python peacock.py OUTDIR 0 3.8 5.9 7.8

Whole film, then sound, then MP4:

    python panther.py FRAMES frames 0 1        # 270 frames; run several with FIRST 0..n-1 and STEP n to share the work
    python sound.py AUDIO                      # panther.wav and peacock.wav, plus music and effects on their own
    ./assemble.sh FRAMES AUDIO/panther.wav out.mp4

Needs `numpy`, `scipy`, `opencv-python` and ffmpeg. `collage.py` holds the layers, camera depth, sparkle, mist and finish.

- Plants, birds, butterflies, the peacock eye: CC0 photos from iNaturalist, listed in `credits.json`.
- Clouds: Poly Haven `kloofendal_48d_partly_cloudy_puresky` (CC0). Moon: NASA SVS 4720 (public domain).
- Hills and palace: rendered in Blender with `tools/props.py`, ambientCG textures (CC0).
- `tools/` made the cut-outs once; its paths point to a temporary folder, so adjust them before running.
- Sound: real recordings and FreePD music, all CC0, listed in `assets/audio/CREDITS.md`. Music sits low by the owner's request.
- Post descriptions are in `posts/`.
- Prices are from a saved copy of the shop list; check them on the site before posting.
