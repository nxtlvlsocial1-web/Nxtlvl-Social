"""GROW ad voiceover, open-source models only. A Kokoro-82M (Apache-2.0) blend reads a calm line as the reference voice;
Chatterbox (MIT) performs every line five times; faster-whisper checks the words and gives word timings.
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

LINES = [  # id, text for the ear, exaggeration, cfg weight
    ("h0", "Your content is good. So why isn't it growing?", .5, .5),
    ("h1", "You post every day. So why is growth stuck?", .5, .5),
    ("h2", "Your product is good. Your reels don't show it.", .5, .5),
    ("h3", "More clients than editors? We edit under your brand.", .5, .5),
    ("s2a", "It starts with the edit.", .5, .5),
    ("s2b", "Cuts, captions, motion, and three-D. Built to stop the scroll.", .5, .5),
    ("s3", "Then we turn views into growth, with automation that replies to every lead for you.", .5, .5),
    ("s4a", "For creators, businesses, and agencies.", .5, .5),
    ("s4b", "Premium quality, that stays budget-friendly.", .5, .5),
    ("s5", "DM, grow. And let's build yours.", .55, .5),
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
del m
from faster_whisper import WhisperModel  # noqa: E402

wm = WhisperModel("small.en", device="cpu", compute_type="int8")
log = {}
for lid, text, *_ in LINES:
    for k in range(5):
        seg, _ = wm.transcribe(os.path.join(OUT, f"{lid}_{k}.wav"), word_timestamps=True, beam_size=5)
        ws = [[w.word.strip(), round(w.start, 3), round(w.end, 3), round(w.probability, 2)] for s in seg for w in s.words]
        a, sr = sf.read(os.path.join(OUT, f"{lid}_{k}.wav"))
        log[f"{lid}_{k}"] = {"want": text, "words": ws, "sec": round(len(a) / sr, 2)}
        print(f"{lid}_{k}", " ".join(w[0] for w in ws), flush=True)
json.dump(log, open(os.path.join(OUT, "takes.json"), "w"), indent=1)
print("VOICE DONE", flush=True)
