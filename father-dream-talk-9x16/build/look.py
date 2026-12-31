"""Quick look without a render: python look.py OUT.jpg COLS t t t ...  Base frame + page state at each time, contact sheet."""
import sys, os, subprocess, json, cv2, numpy as np
sys.argv0 = sys.argv[:]; out, cols, ts = sys.argv[1], int(sys.argv[2]), [float(v) for v in sys.argv[3:]]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import base
d = f"{base.ROOT}/cache/look" + os.environ.get("LK", ""); os.makedirs(d, exist_ok=True); fr = sorted(set(int(round(v * 30)) for v in ts))
base.render(fr, lambda n, im: cv2.imwrite(f"{d}/b{n}.jpg", im, [1, 95]))
js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://%s/index.html');await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>{const v=document.getElementById('base');const i=document.createElement('img');i.id='bi';i.style.cssText='position:absolute;left:0;top:0;width:1080px;height:1920px';v.replaceWith(i)});
const over=[];for(const n of %s){await p.evaluate(async n=>{const i=document.getElementById('bi');i.src='cache/look%s/b'+n+'.jpg';await i.decode();window.__timelines.main.seek(n/30,false)},n);
const r=await p.evaluate(()=>[...document.querySelectorAll('.m,.k,.src,.cp div')].filter(e=>{let q=e,o=1;while(q&&q.id!=='root'){o*=+getComputedStyle(q).opacity;q=q.parentElement}return o>.5}).map(e=>{const s=document.createRange();s.selectNodeContents(e);const b=e.classList.contains('m')?e.getBoundingClientRect():s.getBoundingClientRect();return [e.id||'cap',Math.round(b.left),Math.round(b.top),Math.round(b.right),Math.round(b.bottom)]}).filter(b=>b[1]<50||b[3]>1030||b[2]<230||b[4]>1670));if(r.length)over.push([n/30,r]);
await p.screenshot({path:'%s/s'+n+'.jpg',type:'jpeg',quality:88})}console.log('outside safe area:',JSON.stringify(over));await b.close()})()""" % (base.ROOT, json.dumps(fr), os.environ.get("LK", ""), d)
open(f"{d}/l.cjs", "w").write(js); r = subprocess.run(["node", f"{d}/l.cjs"], capture_output=True, text=True); print(r.stdout.strip(), r.stderr[-600:])
im = [cv2.resize(cv2.imread(f"{d}/s{n}.jpg"), (360, 640), interpolation=cv2.INTER_AREA) for n in fr]
while len(im) % cols: im.append(np.zeros_like(im[0]))
cv2.imwrite(out, np.vstack([np.hstack(im[i:i + cols]) for i in range(0, len(im), cols)]), [1, 88])
