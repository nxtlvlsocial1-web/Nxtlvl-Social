# "Freeze": Google Flow prompt sheet (Sucsess Maperrs b-boy reel)

> **Now using the lean version:** only 3 Flow clips are needed (see `LEAN_PLAN.md`). The 13 shots below are kept for
> reference and as spares.

Made in Google Flow (Veo). Every prompt below is self-contained: Flow does not remember the last shot, so each one
repeats the character and the look. Copy them as they are.

## How to set up Flow

1. **Aspect ratio:** portrait 9:16 in the settings before you generate. If your Flow plan only offers 16:9, generate
   16:9 and keep the dancer in the centre third; we crop to 9:16 in the edit.
2. **Make the characters first** (Flow's image generation, or any image tool), then add them to each shot as
   **Ingredients** so the face stays the same in every clip:
   - `arjun_16.png`, `arjun_18.png`, `arjun_25_office.png`, `arjun_25_battle.png`, `father.png`, `mother.png`
   - Character prompts are at the bottom of this sheet.
3. **For the hook and ending (S1 and S13)** use **Frames to Video** with the same start frame, so the two match.
4. **Models** (as listed in Flow's help page, Dec 2026; check the credit cost in the prompt box before each run):
   - **Images** (`rooftop_start.png`, any character re-do): **Nano Banana 3**. It takes up to 14 reference images and
     makes native 2K. Not Nano Banana Pro, which is retired on 22 Dec 2026.
   - **Video, every shot: Omni Flash 1.2.** It has the best quality and face consistency and supports Ingredients,
     Frames to Video and portrait. Its length is set per clip, so ask for 6 s (S3, S10, S11) or 8 s (the rest).
     - **Test each dance shot at 360p first** (a third of the 720p credit cost) to check the moves, hands and feet.
       Then generate the keeper at 720p.
   - **Fallback: Veo 3.1 Lite** (720p, 8 s), if Omni Flash runs out of credits or won't hold a face. It does
     Ingredients only on 8 s clips.
5. **Generate 2-4 takes per shot** and keep the one with clean hands and feet. We trim the clips in the edit.
6. **Sound:** we lay our own music, voice and effects, so Flow's audio is muted in the edit. Every prompt still asks
   for no music and no speech, so nothing odd gets baked in.
7. **Download** each kept clip at the highest quality and name it by shot (`S01.mp4`, `S02.mp4` ...). Send them to me
   and I'll build the edit.

## The dance moves (kept simple so Flow can do them)

Everything here is upright or close to the floor, slow enough to read, with no flips, spins on the head or hand-spins:

| Move | What it looks like | Used in |
|---|---|---|
| **Toprock** | standing dance: cross-step, step back, arms swinging, bouncing on the beat | S5, S9, S12 |
| **Freestyle groove** | loose bounce, shoulder rolls, head nods, one arm reaching out | S6, S8 |
| **Body wave** | a smooth wave from the chest down through the hips | S6 |
| **Arm wave (popping)** | a wave rolling from one hand, through the shoulders, out the other hand | S8 |
| **Simple footwork** | drops to a crouch, hands on the floor, quick small steps around in a circle, stands up | S5 |
| **Jump freeze** | a jump with knees tucked; the freeze is done in the edit (we stop the frame mid-air) | S1, S13 |
| **Pose freeze** | lands and holds a sharp pose: one knee down, arms crossed, chin up | S8, S13 |
| **Point at the crowd** | ends a move and points straight at the camera / crowd | S8 |

## Which images go into each shot (Flow allows up to 3 Ingredients)

The six approved character images are in `refs/`.

| Shot | Ingredients |
|---|---|
| S1, S13 | Frames to Video with `rooftop_start.png` (below) |
| S2 | `father.png` |
| S3 | `arjun_16.png` |
| S4, S5, S6 | `arjun_18.png` |
| S7 | `arjun_25_office.png` |
| S8, S9 | `arjun_25_battle.png` |
| S10, S11 | `mother.png` |
| S12 | `arjun_16.png`, `mother.png`, `father.png` |

**Make `rooftop_start.png` first** (Flow image generation, with `arjun_16.png` as the reference):
```
The same 16-year-old Indian boy from the reference, same face, hair and clothes (oversized faded grey t-shirt, black
track pants with a thin side stripe, worn white sneakers), standing on a flattened brown cardboard sheet on a night
rooftop of an Indian apartment building, water tanks and warm city lights behind him, knees slightly bent, ready to
dance. Low camera angle, full body in frame with space above his head, vertical 9:16, cinematic, warm sodium light,
soft film grain, realistic photo.
```

## Shot prompts

### S1: the hook (jump, freeze-frame in the edit)
Frames to Video, start frame `rooftop_start.png`.
```
Night rooftop of an Indian apartment building, water tanks and warm city lights behind, a flattened brown cardboard
sheet on the floor. A lean 16-year-old Indian boy with short messy black hair, an oversized faded grey t-shirt, black
track pants and worn white sneakers does two quick toprock steps on the cardboard, then jumps straight up with his
knees tucked to his chest, arms out. Low camera angle looking up at him, slight slow motion, cinematic, soft film
grain, warm sodium light. No text, no subtitles. Audio: wind and distant traffic only, no music, no speech.
```

### S2: the father throws it out
```
A narrow Indian apartment corridor at night lit by a white tube light. A strict Indian father in his late 40s, wearing
a checked shirt and reading glasses, folds a brown cardboard sheet and pushes it into a dustbin by the front door,
then drops a small black bluetooth speaker in after it. Seen from behind and the side, slow push in, cinematic, muted
cool colours, soft film grain. No text, no subtitles. Audio: room tone, the bin lid, no music, no speech.
```

### S3: Arjun's face
```
Close-up of a 16-year-old Indian boy with short messy black hair and an oversized faded grey t-shirt, standing in his
bedroom doorway at night, sweat on his forehead, jaw tight, eyes lowered, breathing hard. Shallow depth of field, warm
lamp light from the side, very slow push in, cinematic, soft film grain. No text, no subtitles. Audio: room tone only,
no music, no speech.
```

### S4: left life, coaching class
```
An Indian coaching classroom with rows of students under white tube lights, a whiteboard full of physics equations.
An 18-year-old Indian boy with short black hair sits mid-row in a plain shirt; under the desk his sneakers quietly tap
a small dance step, and his fingers drum a rhythm on the desk. Slow tilt from his tapping feet up to his blank, tired
face. Cool flat colours, cinematic, soft film grain. No text, no subtitles. Audio: a teacher's voice far away, fans,
no music.
```

### S5: right life, practice with the crew (simple footwork)
```
An underground parking lot at night, fluorescent tube lights, concrete pillars, a circle of young Indian dancers in
hoodies watching. An 18-year-old Indian boy in a black beanie, a sleeveless t-shirt and knee pads does toprock steps,
then drops into a crouch with his hands on the floor and does quick small steps around in a circle, then stands back
up. The crew nods along. Handheld camera, energetic, cinematic, warm light, soft film grain. No text, no subtitles.
Audio: sneakers on concrete and the crew cheering, no music, no speech.
```

### S6: right life, he gets it (body wave and groove)
```
The same underground parking lot at night with fluorescent lights. An 18-year-old Indian boy in a black beanie and a
sleeveless t-shirt does a smooth body wave from his chest down through his hips, then a loose bouncing freestyle
groove with shoulder rolls, and finishes with arms wide; his crew of young Indian dancers jumps up and cheers around
him. Handheld, quick pan to the crew's faces, cinematic, warm, soft film grain. No text, no subtitles. Audio: crowd
cheering, no music, no speech.
```

### S7: left life, the office at night
```
An open-plan office at night, empty desks, blue monitor light. A 25-year-old Indian man with a fade haircut and a
short beard, in a formal shirt with an ID lanyard, watches a dance video on his phone, smiles faintly, then locks the
phone, puts it face down and turns back to his spreadsheet. Static camera, slow push in, cool colours, cinematic, soft
film grain. No text, no subtitles, the phone screen shows only a blurred dancer. Audio: office hum, no music, no
speech.
```

### S8: right life, the dance battle (arm wave, pose freeze, point)
```
A crowded street dance battle at night under warm string lights, a tight circle of young people filming on their
phones. A 25-year-old Indian man with a fade haircut and a short beard, wearing a black bucket hat, loose cargo pants
and a red-and-gold jacket, does a popping arm wave from one hand through his shoulders to the other, a bouncing
freestyle groove, then drops into a sharp pose with one knee down and arms crossed, and points straight at the crowd,
who explode. Handheld, low angle, cinematic, warm and vivid, soft film grain. No text, no subtitles. Audio: crowd
roaring, no music, no speech.
```

### S9: right life, teaching kids (toprock)
```
A bright dance studio with a mirror wall and wooden floor in daylight. A 25-year-old Indian man with a fade haircut and
a short beard, in a red-and-gold jacket, leads a row of 8 to 10-year-old Indian kids through a simple toprock step:
cross-step, step back, arms swinging. The kids copy him and laugh. Wide shot from the mirror side, gentle camera move,
warm natural light, cinematic. No text, no subtitles. Audio: kids laughing, no music, no speech.
```

### S10: the mother takes the cardboard back
```
A narrow Indian apartment corridor late at night under a dim white tube light. A warm Indian mother in her mid-40s,
wearing a simple cotton saree, quietly pulls a folded brown cardboard sheet out of a dustbin by the front door, holds
it, and looks toward a closed bedroom door with soft lamp light under it. Slow push in, cinematic, muted colours, soft
film grain. No text, no subtitles. Audio: room tone only, no music, no speech.
```

### S11: the phone (the real app goes on the screen in the edit)
```
Over-the-shoulder close-up of an Indian mother in a simple cotton saree sitting on a sofa at night, holding a
smartphone with a plain dark screen; her thumb taps the screen and she reads it carefully. A bedroom door is softly out
of focus in the background. Warm lamp light, steady camera, cinematic. The phone screen stays plain and dark, no text,
no subtitles. Audio: room tone only, no music, no speech.
```

### S12: the rooftop, the parents watch
```
Night rooftop of an Indian apartment building, warm city lights, a brown cardboard sheet on the floor. A 16-year-old
Indian boy in an oversized faded grey t-shirt, black track pants and white sneakers dances toprock on the cardboard
with a big smile, while his mother in a cotton saree and his father in a checked shirt stand in the terrace doorway
watching; the father's arms are crossed, then he slowly uncrosses them. Wide shot, cinematic, warm, soft film grain.
No text, no subtitles. Audio: wind and city, no music, no speech.
```

### S13: the ending (same jump, he lands it)
Frames to Video, the same start frame as S1 (`rooftop_start.png`).
```
Night rooftop of an Indian apartment building, water tanks and warm city lights behind, a flattened brown cardboard
sheet on the floor. A lean 16-year-old Indian boy with short messy black hair, an oversized faded grey t-shirt, black
track pants and worn white sneakers does two quick toprock steps, jumps up with his knees tucked, lands cleanly in a
sharp pose with one knee down and arms crossed, then looks up at the camera and grins. Low camera angle, slight slow
motion, cinematic, soft film grain, warm sodium light. No text, no subtitles. Audio: wind and distant traffic only, no
music, no speech.
```

## Character images (done: approved versions saved in `refs/`)

- **arjun_16.png:** Full-body photo of a lean 16-year-old Indian boy, short messy black hair, slight moustache fuzz,
  oversized faded grey t-shirt, black track pants, worn white sneakers, standing relaxed, plain dark background, soft
  studio light, realistic photo.
- **arjun_18.png:** The same boy at 18, a little taller, black beanie, sleeveless black t-shirt, knee pads, cargo
  shorts, white sneakers, plain dark background, realistic photo.
- **arjun_25_office.png:** The same young man at 25, fade haircut, short beard, light blue formal shirt, ID lanyard,
  plain background, realistic photo.
- **arjun_25_battle.png:** The same young man at 25, fade haircut, short beard, black bucket hat, red-and-gold jacket,
  loose cargo pants, white sneakers, plain dark background, realistic photo.
- **father.png:** A strict Indian father in his late 40s, checked shirt, reading glasses, greying hair, plain
  background, realistic photo.
- **mother.png:** A warm Indian mother in her mid-40s, simple cotton saree, hair in a low bun, plain background,
  realistic photo.

Fictional people only: don't use a real person's photo or a celebrity's name in any prompt.
