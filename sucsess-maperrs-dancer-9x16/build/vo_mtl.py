"""Freeze (Sucsess Maperrs): Hindi/Hinglish voiceover with Chatterbox Multilingual (Resemble AI, MIT), conditioned on a
synthetic Kokoro-82M Hindi voice (nobody real is cloned). Three takes per line; build/vo_pick.py picks and joins them.
HF_HOME=/root/tts/hf /root/tts/.venv/bin/python build/vo_mtl.py [ref_voice]
"""
import json
import os
import sys

import torch
import torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE = sys.argv[1] if len(sys.argv) > 1 else "hm_omega"
REF = os.path.join(ROOT, "assets", "audio", f"ref_{VOICE}.wav")
OUT = os.path.join(ROOT, "assets", "audio", "vo_takes", VOICE)


def main():
    os.makedirs(OUT, exist_ok=True)
    lines = json.load(open(os.path.join(ROOT, "plan", "script.json")))
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    for ln in lines:
        m.prepare_conditionals(REF, exaggeration=ln["ex"])
        for take, seed in enumerate((11, 29, 47)):
            p = os.path.join(OUT, f"{ln['id']}_t{take}.wav")
            if os.path.exists(p):
                continue
            torch.manual_seed(seed)
            wav = m.generate(ln["hi"], language_id="hi", exaggeration=ln["ex"], cfg_weight=ln["cfg"], temperature=.8)
            ta.save(p, wav, m.sr)
            print(ln["id"], take, round(wav.shape[-1] / m.sr, 2), flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
