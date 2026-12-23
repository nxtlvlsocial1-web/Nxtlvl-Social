# Brief
workflow: general-video
flow: still image, lights off and on

- Client: The Burger Club, Janakpuri (Club Cafe drinks)
- Format: Instagram Reel, 9:16, 1080x1920, 30 fps, 13.5 s (v4)
- Reference: instagram.com/reel/DbeWuKLPybz (cafe.kray, "Lights off. Flavor on."). Reference only, nothing reused.
- Idea: the room is dim. Each drink snaps to full light for two seconds with its name under it,
  then all three light up together. Hard cuts only, slower than the reference (client: v1 was too fast). 1.4 s dark between drinks.
- Base image: client's Seedream 5.5 image of the three drinks (source/base.webp). Cup logos untouched, no text on cups.
- Sound: a light-switch click on every light change (build/sfx.py). "Light switch turn on and off" by FunnyDude, CC0,
  opengameart.org/content/light-switch-turn-on-and-off-sfx-0. Trending audio can still be added inside Instagram.
- Rebuild stills: `python3 build/stills.py` (masks in source/ come from `hyperframes remove-background`).
- v3: no brand text at the start. Logo with the name under it appears only on the final all-lit shot (client request).
- v4: Young Serif + Figtree, no text shadows, switch clicks (client request).
