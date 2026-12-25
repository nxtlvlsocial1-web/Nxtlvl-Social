# Object reels (8-12 s), photoreal 3D, no people

Five creator-funnel reels, each one trick shown by an object. Creedom is never mentioned in them. No keyword.
The Creedom funnel reuses the same scene: Creedom checks the bad version (its real answer on the phone), keyword FIX.
Status: sample stills only, waiting for the owner to pick. No renders before the preview is approved.

| Object | Trick (say it in plain words at the end) | Shots in build/shots.py |
| --- | --- | --- |
| Toast | Start your reel on the action | toast_a, toast_b |
| Toy car | Hide your cut behind an object | car_a, car_a2 + car_b (split) |
| Toy truck | Get your camera low | truck_a, truck_b |
| Cake | Light from the side, not from behind | cake_a, cake_b |
| Box | Sound changes what people think they see | box_a, box_b |
| Creedom toast | The slow version, checked by Creedom | phone (needs build/screen.png, a frame of the app recording) |

Run: `python3 build/get.py` (Poly Haven models, textures and light, all CC0), then `PY=<python with bpy 4.5> build/draft.sh .3 16 toast_b`, then `node build/compose.cjs`.
The phone sample shows Creedom's real answer to an older reel (Instagram Wrapped, 4.4/5). Replace it with its answer to the slow toast version before the reel is made.
