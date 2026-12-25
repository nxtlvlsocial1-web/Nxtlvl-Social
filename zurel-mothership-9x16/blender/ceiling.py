"""blender -b --python ceiling.py -- LOOK: paints the storm's underside over the finished plates (needs LOOK_mask.exr from `pano.py LOOK mask`), and puts it in the depth plate too.
Rolling cloud base in true perspective; the low sun rakes across its bulges, lightning glows through its thin parts. Originals are kept in assets/sky/raw/."""
import os, sys, shutil, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); SKYD = os.path.join(H, "..", "assets", "sky")
def smooth(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def band(seed, n=1024, wl=64):   # one octave of soft noise that tiles, with its slopes
    f = np.fft.fftfreq(n) * n; fx, fy = np.meshgrid(f, f); r = np.hypot(fx, fy); k0 = n / wl; a = np.exp(-(np.log2(np.maximum(r, .01) / k0) / .55) ** 2); F = np.fft.fft2(np.random.default_rng(seed).standard_normal((n, n))) * a; z = np.fft.ifft2(F).real; s = z.std(); g = [np.fft.ifft2(F * 2j * np.pi * q / n).real / s * wl for q in (fx, fy)]; return np.stack([z / s, *g], -1).astype(np.float32)
def look(T, x, y):   # bilinear, tiling
    n = T.shape[0]; x0 = np.floor(x); y0 = np.floor(y); fx = (x - x0)[..., None].astype(np.float32); fy = (y - y0)[..., None].astype(np.float32); i = x0.astype(np.int64) % n; j = y0.astype(np.int64) % n; i1 = (i + 1) % n; j1 = (j + 1) % n; return (T[j, i] * (1 - fx) + T[j, i1] * fx) * (1 - fy) + (T[j1, i] * (1 - fx) + T[j1, i1] * fx) * fy
def paint(az, el, sun=(-.80, .50), px=.0012):   # -> sky, sun, fl1, fl2 as RGB; el > 0
    TS = [band(s) for s in (3, 11, 23)]; ce = np.cos(el); se = np.sin(el); t = 1 / (se + .055); X = ce * np.cos(az) * t; Y = ce * np.sin(az) * t; foot = px * t * np.sqrt(1 + (ce * t) ** 2)   # what one pixel covers up there
    w = look(TS[2], X * 14, Y * 14)[..., 0] * .13; w2 = look(TS[1], X * 14 + 400, Y * 14 + 90)[..., 0] * .13; X_ = X + w; Y_ = Y + w2; h = np.zeros_like(X, np.float32); gx = np.zeros_like(h); gy = np.zeros_like(h); A = 1.0; tot = 0
    for k in range(9):
        fr = .30 * 1.93 ** k; fade = np.clip(1.5 - foot * fr * 2.6, 0, 1); q = look(TS[k % 3], X_ * fr * 64 + 137 * k, Y_ * fr * 64 + 311 * k); b = np.sqrt(q[..., 0] ** 2 + .30); r = .55 if k < 4 else .25; v = r * (b - .85) + (1 - r) * q[..., 0] * .6; s = r * q[..., 0] / b + (1 - r) * .6; h += A * fade * v; B = .52 ** k * (1 if k < 3 else .72 ** (k - 2)); gx += B * fade * s * q[..., 1] * fr; gy += B * fade * s * q[..., 2] * fr; tot += A * .5; A *= .47
    h = h / tot; dx, dy = np.array(sun) / np.hypot(*sun); ca = ce * (np.cos(az) * dx + np.sin(az) * dy); rake = (gx * dx + gy * dy); up = .5 + .5 * np.tanh(rake * .55 - .30); far = np.exp(-.055 * np.hypot(X - 14 * dx, Y - 14 * dy))
    big = look(TS[0], X * 7 + 700, Y * 7 + 60)[..., 0]; body = np.clip(.55 + .22 * h + .13 * big, .08, 1.4)
    sky = (body ** 1.5)[..., None] * np.array([.80, .92, 1.0]); lit = np.clip(.03 + .60 * up ** 1.4 * (.75 + .35 * h), 0, None) * far; low = np.exp(-el * 7.5) * np.clip(ca, 0, 1) ** 4
    S = lit[..., None] * (np.array([1.0, .46, .24]) * (.05 + .95 * np.clip(.35 + .65 * ca, 0, 1)[..., None]) + np.array([.10, .12, .16])) * 2.4 + (low * (.55 + .5 * np.clip(h, -.8, 1)))[..., None] * np.array([2.2, .92, .42]) + .05 * sky; out = [sky, S]
    for pts in (((-1.6, 1.05, 1.0, .75), (-2.9, .2, .7, .5)), ((1.1, -1.35, .9, .7), (3.2, -.5, .6, .9))):   # where the flash sits up in the cloud, how strong, how wide
        L = 0
        for x, y, p, r in pts: d2 = ((X - x) ** 2 + (Y - y) ** 2) / r ** 2; L = L + p * (1 / (1 + d2) ** 1.5 + .05 / (1 + d2 * .08))
        out.append((L * np.clip(.62 - .60 * h - .14 * big, .07, 2.0) ** 1.8)[..., None] * np.array([.72, .85, 1.0]))
    return [o.astype(np.float32) for o in out]
GAIN = dict(sky=np.array([.185, .125, .092]), sun=.30, fl1=5.0, fl2=5.0)


def main():
    import bpy
    lookn = sys.argv[sys.argv.index("--") + 1:][0]; raw = os.path.join(SKYD, "raw"); os.makedirs(raw, exist_ok=True)
    def load(p): i = bpy.data.images.load(os.path.abspath(p)); w, h = i.size; x = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(x); bpy.data.images.remove(i); return x.reshape(h, w, 4)
    def save(x, p): h, w = x.shape[:2]; i = bpy.data.images.new("o", w, h, float_buffer=True); i.colorspace_settings.name = "Linear Rec.709"; i.pixels.foreach_set(x.astype(np.float32).ravel()); i.update(); s = bpy.context.scene; f = s.render.image_settings; f.file_format = "OPEN_EXR"; f.color_depth = "16"; f.exr_codec = "DWAA"; s.view_settings.view_transform = "Raw"; i.save_render(os.path.abspath(p), scene=s); bpy.data.images.remove(i)
    def get(l): p = os.path.join(raw, f"{lookn}_{l}.exr"); q = os.path.join(SKYD, f"{lookn}_{l}.exr"); os.path.exists(p) or shutil.copy(q, p); return load(p)
    M = load(os.path.join(SKYD, f"{lookn}_mask.exr"))[..., 3]
    def grid(h, w): v = (np.arange(h) + .5) / h; u = (np.arange(w) + .5) / w; return np.meshgrid((.5 - u) * 2 * np.pi, (v - .5) * np.pi)
    def cover(h, w):
        mh, mw = M.shape; m = M if mh == h else M[np.ix_((np.arange(h) * mh // h), (np.arange(w) * mw // w))]; k = 2 * mw // 2560 if mh == h else 1
        for _ in range(k): m = (np.roll(m, 1, 0) + np.roll(m, -1, 0) + 2 * m) / 4; m = (np.roll(m, 1, 1) + np.roll(m, -1, 1) + 2 * m) / 4
        return m
    P = None
    for k, l in enumerate(("sky", "sun", "fl1", "fl2")):
        if os.environ.get("ONLY") and l not in os.environ["ONLY"].split(","): continue
        x = get(l); h, w = x.shape[:2]; az, el = grid(h, w); a = np.clip((cover(h, w) - .02) / .9, 0, 1)
        if P is None: hh = h // 2; P = paint(az[hh:], np.maximum(el[hh:], 1e-3), px=np.pi / h)
        strip = (el > .022) & (el < .050) & (a < .02); col = np.array([(x[..., c] * strip).sum(0) / np.maximum(strip.sum(0), 1) for c in range(3)]); ok = (strip.sum(0) > 4).astype(np.float32); ker = np.exp(-(np.arange(-w // 12, w // 12) / (w / 40)) ** 2); cv = lambda z: np.convolve(np.concatenate([z, z, z]), ker, "same")[w:2 * w]; col = np.stack([cv(c * ok) / np.maximum(cv(ok), 1e-4) for c in col], -1)   # the clear strip on the horizon, carried up behind the ragged edge
        p = P[k]; e = el[hh:]; ref = np.median(x[int(h * .75):int(h * .9), :, :3], axis=(0, 1)); print(l, "old ceiling", ref.round(4), "painted", np.median(p[int(hh * .5):int(hh * .8)], axis=(0, 1)).round(4), "strip", col.mean(0).round(4), "clouds", (x[hh:, :, :3] * a[hh:, :, None]).sum((0, 1)) / a[hh:].sum(), flush=True)
        b = band(5); rag = look(b, az[hh:] * 163 * 4 / 1, e * 300)[..., 0] * .5 + look(b, az[hh:] * 163 * 12, e * 1100 + 40)[..., 0] * .3; m = smooth(.045, .125, e + rag * .016)[..., None]; low = x[hh:, :, :3] * (1 - smooth(.035, .06, e))[..., None] + col[None] * smooth(.035, .06, e)[..., None]
        if l in ("fl1", "fl2"): low = low * 0
        c = p * GAIN[l] * m + low * (1 - m); k_ = a[hh:, :, None]; x[hh:, :, :3] = x[hh:, :, :3] * k_ + c * (1 - k_); save(x, os.path.join(SKYD, f"{lookn}_{l}.exr"))
    x = get("depth"); h, w = x.shape[:2]; az, el = grid(h, w); a = cover(h, w); far = np.clip(1.65 / np.maximum(np.sin(np.maximum(el, 0)) + .02, .05), 0, 4); s = (el > .02) & (a < .5); x[..., :3][s] = far[s][:, None]; save(x, os.path.join(SKYD, f"{lookn}_depth.exr")); print("DONE ceiling", flush=True)
if __name__ == "__main__": main()
