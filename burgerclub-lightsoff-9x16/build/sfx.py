"""Lays a real light-switch click on every light change. Run from the project folder: python3 build/sfx.py"""
import subprocess
import wave
import numpy as np
SR, DUR = 48000, 13.5
ON, OFF = [.3, 3.7, 7.1, 10.5], [2.3, 5.7, 9.1]
def load(p):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).copy()
    x *= 10 ** (-3 / 20) / np.abs(x).max()
    n = int(.01 * SR); x[-n:] *= np.linspace(1, 0, n)
    return x, int(np.abs(x).argmax())
mix = np.zeros(int(SR * DUR))
for path, times in (('assets/audio/light_switch_turn_on.mp3', ON), ('assets/audio/light_switch_turn_off.mp3', OFF)):
    x, peak = load(path)
    for t in times:
        a = int((t + .012) * SR) - peak            # the snap lands as the light changes
        s = max(0, -a); mix[a + s:a + len(x)] += x[s:]
w = wave.open('assets/audio/sfx.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.repeat(np.clip(mix, -1, 1)[:, None], 2, 1) * 32767).astype('<i2').tobytes()); w.close()
