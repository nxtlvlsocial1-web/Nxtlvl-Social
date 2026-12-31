"""python cover.py FRAME.png OUT.png: the cover, a graded film frame with the Monument headline (cap/cover.html), inside the 3:4 profile crop"""
import os, subprocess, sys, tempfile; from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp()
subprocess.run(['node', '-e', "const{chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+process.argv[1]);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:process.argv[2],omitBackground:true});await b.close()})()", f'{H}/cap/cover.html', f'{T}/t.png'], check=True)
im = Image.open(sys.argv[1]).convert('RGBA').resize((1080, 1920), 1); im.alpha_composite(Image.open(f'{T}/t.png').convert('RGBA')); im.convert('RGB').save(sys.argv[2])
