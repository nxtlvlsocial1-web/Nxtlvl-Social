"""LISTEN reel takes: Chatterbox (Resemble AI, MIT) with a Kokoro af_heart reference clip (a synthetic voice: nobody real is cloned).
  HF_HOME=/root/tts/hf /root/tts/cb/bin/python build/vo_takes.py <take 0..n>      -> assets/vo/takes/cb<take>_<id>.wav
Moderate exaggeration and no time-stretch: high settings plus atempo are what sounded odd on earlier reels."""
import json, pathlib, sys, torch, soundfile as sf
torch.set_num_threads(2)
from chatterbox.tts import ChatterboxTTS
P = pathlib.Path(__file__).resolve().parent.parent
k = int(sys.argv[1]); seed, dex, cfg, temp = [(7, 0, .45, .75), (23, .1, .4, .8), (61, .2, .35, .8), (88, 0, .3, .7)][k]
m = ChatterboxTTS.from_pretrained(device="cpu")
for ln in json.loads((P / "plan/vo_lines.json").read_text()):
    torch.manual_seed(seed)
    w = m.generate(ln["text"].replace("Creedom", "Cree-dum").replace("LISTEN", "listen"), audio_prompt_path=str(P / "assets/vo/takes/ref.wav"),
                   exaggeration=ln["ex"] + dex, cfg_weight=cfg, temperature=temp)
    sf.write(P / f"assets/vo/takes/cb{k}_{ln['id']}.wav", w.squeeze().numpy(), m.sr); print(k, ln["id"], round(w.shape[-1] / m.sr, 2), flush=True)
