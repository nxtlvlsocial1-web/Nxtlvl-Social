from playwright.sync_api import sync_playwright
import numpy as np,scipy.io.wavfile as wf,subprocess as sp,os
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium');g=b.new_page(viewport={'width':920,'height':1040});s=open('cut/logo.svg').read()
    g.set_content('<style>body{margin:0;background:transparent}svg{width:920px;height:1040px;display:block}</style>'+s);g.screenshot(path='cut/logo.png',omit_background=True);b.close()
F='/tmp/claude-0/s/811315024845/scratchpad/wide/sound/fx/';SR=44100
def rd(n):return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',F+n+'.wav','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'float32').copy()
def win(n,pre,post):
    a=rd(n);k=int(.04*SR);e=np.convolve(np.abs(a),np.ones(k)/k,'same');c=int(e.argmax());i=max(0,c-int(pre*SR));x=a[i:c+int(post*SR)].copy();f=int(min(pre,.3)*SR);f=min(f,len(x)//2);x[:f]*=np.linspace(0,1,f)**1.5;g=int(post*.8*SR);g=min(g,len(x)//2);x[-g:]*=np.linspace(1,0,g)**1.3;return x/np.abs(x).max()
def add(a,b,g,at=0):
    i=int(at*SR);n=max(len(a),i+len(b));o=np.zeros(n,'float32');o[:len(a)]+=a;o[i:i+len(b)]+=g*b;return o/np.abs(o).max()
os.makedirs('fx',exist_ok=True)
K={'hit':add(win('bloom-22',.02,1.1),win('glide-paper',.05,.35),.35),'boom':win('bloom-40',.02,1.3),'drop':win('bloom-small',.02,.8),
 'rumble':add(win('whoosh-soft-low',.35,.5),win('glide-paper',.25,.45),.45,.1),'scroll':add(win('glide-paper',.3,.45),win('bloom-small',.02,.5),.7,.3),
 'zoom':win('whoosh-windy',.35,.45),'swap':win('whoosh-breath',.35,.45),'shimmer':add(win('whoosh-grains',.4,.6),win('swell-chime',.5,.4),.4),'tick':win('bubble-1',.02,.15)}
for n,x in K.items():wf.write(f'fx/{n}.wav',SR,(x*.9*32767).astype('int16'));print(n,round(len(x)/SR,2),end='  ')
