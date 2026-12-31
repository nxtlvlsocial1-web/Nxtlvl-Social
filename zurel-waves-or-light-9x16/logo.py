"""python logo.py: the end logo as a full-frame transparent picture -> assets/tex/end.png"""
import os; from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); l = Image.open(f'{H}/assets/tex/zurel_white.png').convert('RGBA'); l = l.crop(l.getbbox()); w = 640; l = l.resize((w, round(l.height * w / l.width)), 1); im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); im.alpha_composite(l, ((1080 - w) // 2, 1290 - l.height // 2)); im.save(f'{H}/assets/tex/end.png'); print(l.size)
