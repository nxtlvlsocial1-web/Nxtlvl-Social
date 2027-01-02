"""Faceless ad voiceover, open-source models only. A Kokoro-82M (Apache-2.0) blend reads a calm line as the reference voice;
Chatterbox (MIT) performs every line five times; check_takes.py then checks the words and gives word timings.
Run on the laptop:  .venv-voice\\Scripts\\python.exe build\\voice_takes.py OUTDIR
Chatterbox output carries Resemble's inaudible Perth watermark."""
import json
import os
import sys

import numpy as np
import soundfile as sf
import torch

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
REF = os.path.join(OUT, "ref.wav")
if not os.path.exists(REF):
    from huggingface_hub import hf_hub_download
    from kokoro import KPipeline
    p = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    v = [torch.load(hf_hub_download("hexgrad/Kokoro-82M", f"voices/{n}.pt"), weights_only=True) for n in ("am_michael", "am_onyx")]
    voice = .65 * v[0] + .35 * v[1]
    txt = "Here is the honest answer. Good work deserves to be seen, and we know exactly how to get it there. Let's take it one step at a time."
    sf.write(REF, np.concatenate([np.asarray(r.audio) for r in p(txt, voice=voice, speed=1.0)]), 24000)

LINES = [
    ("f1", "This chai isn't real.", .5, .5),
    ("f2", "These joomkas aren't real.", .5, .5),  # spelled the way it is said
    ("f3", "Even this auto isn't real.", .5, .5),
    ("f4", "But you're still watching.", .5, .5),
    ("f5", "Now imagine your product here.", .5, .5),
    ("f6", "We're Next Level. We make video ads for Indian brands.", .5, .5),
    ("c2", "These are real. We made them for our clients.", .5, .5),
    ("d1", "Script. Design. Editing. Animation.", .5, .5),
    ("d2", "All done by one team.", .5, .5),
    ("e1", "Send us your idea. And we'll make it next.", .55, .5),
]
from chatterbox.tts import ChatterboxTTS  # noqa: E402

dev = "cuda" if torch.cuda.is_available() else "cpu"
print("device", dev, flush=True)
try:
    m = ChatterboxTTS.from_pretrained(device=dev)
except RuntimeError as e:
    print("gpu load failed, cpu:", e, flush=True)
    m = ChatterboxTTS.from_pretrained(device="cpu")
for lid, text, ex, cfg in LINES:
    for k, seed in enumerate((7, 21, 53, 88, 131)):
        f = os.path.join(OUT, f"{lid}_{k}.wav")
        if os.path.exists(f):
            continue
        torch.manual_seed(seed)
        w = m.generate(text, audio_prompt_path=REF, exaggeration=ex + (.08 if k % 2 else 0), cfg_weight=cfg)
        sf.write(f, w.squeeze(0).cpu().numpy(), m.sr)
        print(lid, k, round(w.shape[-1] / m.sr, 2), flush=True)
print("VOICE DONE", flush=True)
