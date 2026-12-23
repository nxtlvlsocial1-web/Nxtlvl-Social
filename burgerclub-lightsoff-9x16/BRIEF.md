# Brief
workflow: general-video
flow: still image, lights off and on

- Client: The Burger Club, Janakpuri (Club Cafe drinks)
- Format: Instagram Reel, 9:16, 1080x1920, 30 fps, 8.93 s
- Reference: instagram.com/reel/DbeWuKLPybz (cafe.kray, "Lights off. Flavor on."). Reference only, nothing reused.
- Idea: the room is dim. Each drink snaps to full light for one second with its name under it,
  then all three light up together. Hard cuts only, on the reference's timings, so its audio fits.
- Base image: client's Seedream 5.5 image of the three drinks (source/base.webp). Cup logos untouched, no text on cups.
- Sound: none in the file. The trending audio is added inside Instagram.
- Rebuild stills: `python3 build/stills.py` (masks in source/ come from `hyperframes remove-background`).
