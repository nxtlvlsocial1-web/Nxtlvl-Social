import json,wave,numpy as np
SR=24000;out=[np.zeros(int(.12*SR),np.float32)];t=.12;words=[];gap=[.42,.50,.50,.50,.46,.34,.50,.50,.60,.50,0]
for i in range(11):
    w=wave.open(f'vo/{i}.wav');a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768
    W=json.load(open(f'vo/{i}.json'));W=W.get('words',W) if isinstance(W,dict) else W
    idx=np.where(np.abs(a)>.012)[0];s=max(0,idx[0]-int(.02*SR));e=min(len(a),idx[-1]+int(.06*SR));a=a[s:e].copy();a[-240:]*=np.linspace(1,0,240)
    for x in W:words.append([i,round(float(max(t,t+x['start']-s/SR)),2),x['text']])
    out+=[a,np.zeros(int(gap[i]*SR),np.float32)];t+=len(a)/SR+gap[i]
y=np.concatenate(out);w=wave.open('voice.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype('<i2').tobytes());w.close();json.dump(words,open('words.json','w'));print(round(len(y)/SR,2))
