"""Transparent overlays, 1080x1920: the logo lifted off its white background, and the piece names."""
import base64, os, sys
from PIL import Image, ImageOps
H = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(H, "../brands/nish-jewels"); O = os.path.join(H, "assets/overlays"); os.makedirs(O, exist_ok=True)
g = ImageOps.invert(Image.open(os.path.join(K, "logo-source.jpg")).convert("L")).point(lambda v: 0 if v < 14 else min(255, int((v - 14) * 1.12))); g = g.crop(g.getbbox())
for n, c in (("logo-light", (248, 229, 233)), ("logo-dark", (36, 36, 36))):
    m = Image.new("RGBA", g.size, c + (0,)); m.putalpha(g); m.save(os.path.join(K, n + ".png"))
f = base64.b64encode(open(os.path.join(H, "assets/fonts/cormorant-garamond-latin-600-normal.woff2"), "rb").read()).decode()
l = base64.b64encode(open(os.path.join(K, "logo-light.png"), "rb").read()).decode()
css = f"@font-face{{font-family:C;src:url(data:font/woff2;base64,{f})}}*{{margin:0}}body{{width:1080px;height:1920px;position:relative;color:#F8E5E9;font:600 54px C;text-align:center}}p{{position:absolute;left:60px;right:60px;letter-spacing:.06em;text-shadow:0 0 26px rgba(8,12,16,.75)}}"
for n, b in dict(muse='<p style="top:330px">Sculpt Muse Ring</p>', duo='<p style="top:330px">Duo Doré Ring</p>',
                 logo=f'<img style="position:absolute;left:150px;top:300px;width:780px;filter:drop-shadow(0 0 22px rgba(8,12,16,.7))" src="data:image/png;base64,{l}"><p style="top:660px;font-size:44px">nishjewels.com</p>').items():
    open(os.path.join(O, n + ".html"), "w").write(f"<meta charset=utf-8><style>{css}</style>{b}")
