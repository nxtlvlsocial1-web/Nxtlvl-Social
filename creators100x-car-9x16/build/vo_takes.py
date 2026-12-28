"""Records the script as ONE continuous read, so it flows like a person talking (about 2 min per take on 2 threads).
Chatterbox (Resemble AI, MIT) with the emotion turned up. The voice sample is synthetic too: Kokoro af_heart, the Creators 100X house voice.
  python build/vo_takes.py <out.wav> <exaggeration> <cfg> <temperature> <seed>
  take_1: .6 .4 .8 3    take_2: .7 .4 .85 13    take_3: .85 .35 .75 14       build/vo.py then picks the best delivery of each line"""
import pathlib, sys, torch, soundfile as sf
from chatterbox.tts import ChatterboxTTS
P = pathlib.Path(__file__).resolve().parent.parent; torch.set_num_threads(2); ex, cfg, te = map(float, sys.argv[2:5]); torch.manual_seed(int(sys.argv[5]))
T = "Make two clips look like one. No, not like this! Film clip one until the mug covers the camera. Then start clip two behind that same mug. Now put them together... and it looks like one shot! Do it again, and you're on the moon! Even your hand works. Comment car, and I'll send you the full list!"
m = ChatterboxTTS.from_pretrained(device="cpu")
sf.write(sys.argv[1], m.generate(T, audio_prompt_path=str(P / "assets/vo/voice_ref.wav"), exaggeration=ex, cfg_weight=cfg, temperature=te).squeeze().numpy(), m.sr)
