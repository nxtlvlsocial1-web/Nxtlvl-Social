from al import *
import json
T={int(l.split('|')[0]):l.rstrip('\n').split('|')[1].split() for l in open('script.txt') if '|' in l}
W=[];bad=[]
C=[]                                  # join 42+43 so the retake aligns as one line
for i,(a,b) in enumerate(ch):
    ws=T[i]+(T[43] if i==42 else []); C.append((i,a,b,ws))
for i,a,b,ws in C:
    # a word can sit a hair over the chunk edge, so listen a little wider on neither side: chunks end in cut pauses
    e,sp=emis(a,b); r=align(e,[norm(w) for w in ws]); s=np.mean([q[2] for q in r])
    for w,(p,q,c) in zip(ws,r):
        k=w.startswith('*'); w=w.lstrip('*')
        W.append(dict(w=w,key=k,t0=round(float(a+p*sp-.1),3),t1=round(float(a+q*sp-.1),3),c=round(float(c),2),ch=i))
    low=[(ws[j],round(float(r[j][2]),2)) for j in range(len(ws)) if r[j][2]<.35]
    print(i,f'{a:.1f}-{b:.1f}',round(float(s),2),low)
json.dump(W,open('words.json','w'),ensure_ascii=False,indent=0); print(len(W),'words')
