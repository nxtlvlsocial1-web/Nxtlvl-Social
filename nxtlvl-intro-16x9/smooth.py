"""smooth.py FOLDER : how much the picture changes from frame to frame; a smooth film has hills, not spikes."""
import sys,subprocess,numpy as np
d=sys.argv[1]
p=subprocess.run(['ffmpeg','-v','error','-framerate','60',*(['-start_number',sys.argv[2]] if len(sys.argv)>2 else []),'-i',d+'/%04d.jpg','-vf','scale=240:136,format=gray','-f','rawvideo','-'],capture_output=True).stdout
a=np.frombuffer(p,np.uint8).reshape(-1,136,240).astype(np.float32); m=np.abs(np.diff(a,axis=0)).mean((1,2))
print('frames',len(a),'median',round(float(np.median(m)),2),'max',round(float(m.max()),2))
# a spike: far above both neighbours' neighbourhood
loc=np.array([np.median(m[max(0,i-5):i+6]) for i in range(len(m))]); sp=[(i+1,round(float(m[i]),2),round(float(loc[i]),2)) for i in range(len(m)) if m[i]>loc[i]*2.2+1.0]
print('spikes (frame, change, usual there):',sp[:40])
st=[];i=0
while i<len(m):
    j=i
    while j<len(m) and m[j]<.02: j+=1
    if j-i>=9: st.append((i,j))
    i=max(j,i+1)
print('still stretches',st); b=a.mean((1,2)); print('darkest mean',round(float(b.min()),1),'at',int(b.argmin())); dk=(a>40).mean((1,2)); lo=[i for i in range(len(a)) if dk[i]<.012]
g=[];
for i in lo:
    if g and i-g[-1][1]<=1: g[-1][1]=i
    else: g.append([i,i])
print('nearly empty',g)
