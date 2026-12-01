"""Background music for lemon-waitlist-9x16, generated locally with MusicGen (no catalog track, nothing to license).

<python with torch + transformers> build/music.py [seed ...]      (from the project root)
e.g. a venv with: pip install --index-url https://download.pytorch.org/whl/cpu torch ; pip install transformers scipy soundfile

Writes assets/audio/music_s<seed>.wav for each seed (about 33 s, a little longer than the reel); build/mix.py uses
assets/audio/music.wav (a copy of the chosen seed), ducks it under the voice and fades the ends. Prompt and seed are
fixed, so a re-run gives the same track on the same library versions.
"""
import os
import sys

import numpy as np
import soundfile as sf
import torch
from transformers import AutoProcessor, MusicgenForConditionalGeneration

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = "facebook/musicgen-small"
PROMPT = ("cheerful playful kids brand commercial music, bright ukulele strums, glockenspiel melody, soft hand claps, "
          "light bouncy percussion, warm and happy, sunny, clean mix, 112 bpm, no vocals")
SECONDS = 33
SEEDS = [int(s) for s in sys.argv[1:]] or [11]

proc = AutoProcessor.from_pretrained(MODEL)
model = MusicgenForConditionalGeneration.from_pretrained(MODEL)
inputs = proc(text=[PROMPT], padding=True, return_tensors="pt")
tokens = int(SECONDS * model.config.audio_encoder.frame_rate)
sr = model.config.audio_encoder.sampling_rate
for seed in SEEDS:
    torch.manual_seed(seed)
    with torch.no_grad():
        audio = model.generate(**inputs, do_sample=True, guidance_scale=3.0, max_new_tokens=tokens)
    x = audio[0, 0].cpu().numpy().astype(np.float32)
    x = x / (np.max(np.abs(x)) or 1) * 0.9
    out = os.path.join(ROOT, "assets", "audio", f"music_s{seed}.wav")
    sf.write(out, x, sr, subtype="PCM_16")
    print(f"wrote {out}: {len(x) / sr:.1f} s at {sr} Hz", file=sys.stderr, flush=True)
