"""python tools/lift.py: raise the captions over the spool shot so they stay clear of the logo on the drone (run once after cap/shoot.js)"""
import json; from PIL import Image
B = [b for b in json.load(open('cap/blocks.json')) if 42.6 < b['a'] < 46]
for f in range(1280, 1388):
    dy = 84 if f / 30 < B[1]['a'] - .12 else 44; p = f'cap/frames/{f:04d}.png'; im = Image.open(p).convert('RGBA'); assert im.size[1] == 760; o = Image.new('RGBA', im.size); o.paste(im.crop((0, dy, 1080, 760)), (0, 0)); o.save(p)
print([(b['a'], b['e'], ' '.join(w['w'] for l in b['lines'] for w in l)) for b in B])
