import json, subprocess, numpy as np, random
SR = 48000; d = json.load(open('cues.json')); T = d['T']; L = T['END']; O = 'snd/oga/'; random.seed(4)
buf = np.zeros((int(L * SR) + SR, 2), np.float32); cache = {}; log = []
def load(f):
    if f not in cache:
        a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',O+f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout, np.float32).copy()
        pk = np.abs(a).max(); on = np.argmax(np.abs(a) > pk * .06); a = a[max(0, on - 48):] / pk; n = min(len(a), 480); a[-n:] *= np.linspace(1, 0, n); cache[f] = a
    return cache[f]
def put(t, f, g, pan=0., rate=1., fade=None):
    a = load(f)
    if rate != 1: a = np.interp(np.arange(0, len(a) - 1, rate), np.arange(len(a)), a).astype(np.float32)
    if fade: n = min(len(a), int(fade * SR)); a = a[:n] * np.linspace(1, 0, n) ** 1.5
    i = max(0, int(t * SR)); th = (pan + 1) * np.pi / 4; e = min(len(buf), i + len(a)); buf[i:e, 0] += a[:e-i] * g * np.cos(th) * 1.2; buf[i:e, 1] += a[:e-i] * g * np.sin(th) * 1.2; log.append((round(t, 2), f, g))
pan = lambda x: float(np.clip((x - 540) / 540, -1, 1) * .55)
for i, (t, x) in enumerate(d['steps']): put(t, f'footsteps-0/0{i % 6 + 1}-footstep{"_0" if i % 6 == 0 else ""}.ogg', .17 * random.uniform(.8, 1.1), pan(x), random.uniform(.94, 1.07))
plop = ['100-cc0-sfx/plop_01.ogg', '100-cc0-sfx/plop_02.ogg']; at, FIX, LIT = T['at'], T['FIX'], T['LIT']
put(.75, plop[0], .3, -.1); put(at[0] + .62, plop[0], .3, -.1); put(at[1] + .5, plop[1], .34, -.2); put(FIX[1], plop[0], .5, .2, 1.18); put(FIX[3], plop[1], .42, -.3, 1.1); put(FIX[3] + .22, plop[0], .42, .05, 1.25)
for k in range(5):
    put(at[k] + .01, '100-cc0-sfx/paper_01.ogg', .2, 0, 1.05)                                       # the page of words changes
    put(FIX[k], 'interface-sounds/scratch_001.ogg', .2, -.1); put(FIX[k] + .13, 'interface-sounds/scratch_003.ogg', .2, .1)   # struck out by hand
    put(LIT[k], '100-cc0-sfx/switch_01.ogg', .62, -.4 + k * .2)                                          # a light goes on upstairs
    if k < 4: put(at[k] + 2.74, '100-cc0-sfx/door_open.ogg', .34, .35); put(at[k] + 2.86, f'bell-dingschimes/bell_ding{[2,1,2,1][k]}.wav', .15, .35, 1.0, 1.3); put(at[k] + 3.6, '100-cc0-sfx/door_close_03.ogg', .3, .35)
put(FIX[0], '100-cc0-sfx/switch_01.ogg', .6, -.2); put(FIX[0] + .16, '80-cc0-rpg-sfx/wood_04.ogg', .6); put(FIX[0] + .38, '80-cc0-rpg-sfx/wood_02.ogg', .42)      # the sign turns and lands
u = at[1] + .55; gap = .2
while u < at[1] + 1.72: put(u, 'interface-sounds/tick_001.ogg', .3, .55); u += gap; gap = max(.05, gap * .88)         # the clock runs away
put(FIX[2] + .1, '100-cc0-sfx/paper_03.ogg', .5, -.15); put(FIX[2] + .42, '80-cc0-rpg-sfx/item_coins_01.ogg', .3, -.15)
put(FIX[4] - .06, '80-cc0-rpg-sfx/wood_01.ogg', .55, .2); put(FIX[4] + .14, '100-cc0-sfx/door_open.ogg', .4, .3); put(FIX[4] + .3, 'bell-dingschimes/bell_ding2.wav', .2, .3, 1., 1.6)
put(T['OUT'] + .05, '100-cc0-sfx/paper_01.ogg', .22); put(T['OUT'] + 2.25, 'bell-dingschimes/bell_ding1.wav', .15, .3, 1., 1.4)
buf = buf[:int(L * SR)]; buf[-int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))[:, None]
buf = np.tanh(buf * 1.35) / 1.05; buf *= .84 / np.abs(buf).max()
open('mix.f32', 'wb').write(buf.astype(np.float32).tobytes()); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','mix.f32','-c:a','pcm_s16le','mix.wav'], check=True)
w = buf.mean(1); r = [float(np.sqrt((w[i:i+SR] ** 2).mean())) for i in range(0, len(w) - SR, SR)]; print('loudest second', round(20*np.log10(max(r)),1), 'quietest', round(20*np.log10(min(r)+1e-9),1), len(log), 'sounds'); print([round(20*np.log10(x+1e-9)) for x in r])
