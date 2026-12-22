import json,wave,subprocess,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
CUTS={"reel1":("v1",[(723.91,728.97),(174.47,180.45),(136.55,143.20),(103.45,106.19),(112.37,128.31),(271.19,277.59),(774.71,781.15)]),
"reel2":("v2",[(518.52,522.06),(246.18,250.30),(216.68,230.14),(230.68,238.90),(356.62,365.82),(398.00,400.54),(409.28,412.28),(531.04,533.22),(765.50,773.32)])}
FIX={"port":"put","2138":"2,138","2000":"2,000","23039":"23,039"}
EX={723.91:(724.13,None),136.55:(None,143.26),112.37:(None,128.44),216.68:(216.85,None),356.62:(None,365.845)}
def run(n):
    v,segs=CUTS[n]; a=np.frombuffer(wave.open(f"src/{v}.wav").readframes(-1),np.int16).astype(float)/32768
    e=np.array([np.sqrt((a[i:i+320]**2).mean()) for i in range(0,len(a)-320,80)])   # 5 ms hop, 20 ms window
    def snap(t,l,r):
        i0,i1=int((t-l)*200),int((t+r)*200); k=i0+int(np.argmin(e[i0:i1])); return k/200+.01,20*np.log10(e[k]+1e-6)
    words=[w for s in json.load(open(v+".json")) for w in s["w"]]
    inp=[]; out=0; caps=[]; f=[]; info=[]
    for i,(s,t) in enumerate(segs):
        s2,ds=snap(s,.16,.10); t2,dt=snap(t,.10,.22)
        x=EX.get(s,(None,None)); s2=x[0] or s2; t2=x[1] or t2
        info.append(f"{s2:.2f}-{t2:.2f} ({ds:.0f}/{dt:.0f}dB)")
        ws=[w for w in words if w[0]>=s-.01 and w[1]<=t+.01]
        for j in range(0,len(ws),4):
            g=ws[j:j+4]; caps.append((out+max(g[0][0]-s2,0),out+g[-1][1]-s2," ".join(FIX.get(x[2].strip(),x[2].strip()) for x in g)))
        d=t2-s2; inp+=["-ss",f"{s2:.3f}","-t",f"{d:.3f}","-i",f"src/{v}.mp4"]; f.append(f"[{i}:v]setpts=PTS-STARTPTS[v{i}];[{i}:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d-.012:.3f}:d=0.012[a{i}]"); out+=d
    ts=lambda x:f"{int(x//3600)}:{int(x//60)%60:02d}:{x%60:05.2f}"
    with open(n+".ass","w") as h:
        h.write("[Script Info]\nPlayResX: 720\nPlayResY: 1280\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\nStyle: C,DejaVu Sans,46,&H00FFFFFF,&H00000000,&H00000000,1,1,0,0,8,40,40,250\nStyle: D,DejaVu Sans,19,&H00C3CEDB,&H00000000,&H00000000,0,1,0,0,2,30,30,300\n[Events]\nFormat: Layer,Start,End,Style,Text\n")
        h.write(f"Dialogue: 0,{ts(0)},{ts(out)},D,ROUGH CUT for script approval. Educational only. Not investment advice.\n")
        for a1,b1,x in caps: h.write(f"Dialogue: 0,{ts(a1)},{ts(b1)},C,{x}\n")
    m="".join(f"[v{i}][a{i}]" for i in range(len(segs)))
    fc=";".join(f)+f";{m}concat=n={len(segs)}:v=1:a=1[v][a];[v]crop=1280:660:0:60,scale=720:-2,pad=720:1280:0:470:color=0x050A18,ass={n}.ass[vo];[a]loudnorm=I=-14:TP=-1.5[ao]"
    subprocess.run(["ffmpeg","-v","error","-y",*inp,"-filter_complex",fc,"-map","[vo]","-map","[ao]","-c:v","libx264","-preset","veryfast","-crf","23","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-ar","48000",n+"_roughcut.mp4"],check=True)
    subprocess.run(["ffmpeg","-v","error","-y","-i",n+"_roughcut.mp4","-ac","1","-ar","16000",f"src/{n}.wav"],check=True)
    return n,round(out,2),info
with ThreadPoolExecutor(1) as p:
    for r in p.map(run,CUTS): print(r)
