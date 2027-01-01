# heard.py MIX.mp4 SFX_IN_MIX.wav RESOLVED.json : how far each sound stands above the music at its moment, in the band a phone plays (300 Hz - 8 kHz)
import sys, json, subprocess, numpy as np
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-af','highpass=f=300,lowpass=f=7800','-f','f32le','-'],capture_output=True).stdout,np.float32)
mix, sfx = rd(sys.argv[1]), rd(sys.argv[2]); n = min(len(mix), len(sfx)); mus = mix[:n] - sfx[:n]
db = lambda x: 20*np.log10(np.sqrt((x**2).mean())+1e-7); out = []
for q in json.load(open(sys.argv[3]))['cues']:
    a = int(q['t']*16000); best = max((db(sfx[i:i+800]), i) for i in range(max(0,a-800), min(n-800,a+2400), 200)); i = best[1]; out.append((round(best[0]-db(mus[i:i+800]),1), q['t'], q['label'], round(best[0],1)))
v = np.array([o[0] for o in out]); print('middle', np.median(v), 'dB; under -10 dB:', int((v<-10).sum()), 'of', len(v)); big = [o for o in out if o[2] != 'key']
print('weakest'); [print(' ', o) for o in sorted(big)[:22]]; print('strongest'); [print(' ', o) for o in sorted(big)[-10:]]
print('keys', round(float(np.median([o[0] for o in out if o[2]=='key'])),1))
w = lambda x: [round(db(x[i*16000:(i+1)*16000]),1) for i in range(52)]; print('music per second', w(mus)); print('sfx per second  ', w(sfx))
