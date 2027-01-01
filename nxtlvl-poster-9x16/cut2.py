import json,io,os,urllib.request
from PIL import Image
os.environ['U2NET_HOME']='/dev/shm/pr/u2';os.environ['NUMBA_CACHE_DIR']='/dev/shm/pr/tmp'
from rembg import remove,new_session
I=json.load(open('x/index.json'));ses=new_session('isnet-general-use');sh=Image.new('RGB',(2100,820),'#1a8');n=0
for k,w in {'b6':'cma:141657','b7':'cma:141656','b8':'cma:117815'}.items():
    b=urllib.request.urlopen(urllib.request.Request(urllib.request.quote(I[w]['full'],safe=':/%'),headers={'User-Agent':'poster-reel-sample/1.0'}),timeout=40).read();i=Image.open(io.BytesIO(b)).convert('RGB');z=i.size;i.thumbnail((2200,2200))
    o=remove(i,session=ses);o=o.crop(o.getchannel('A').point(lambda v:255 if v>90 else 0).getbbox());o.save(f'cut/{k}.png');print(k,w,I[w]['page'],z,o.size);t=o.copy();t.thumbnail((690,800));sh.paste(t,(n*700,0),t);n+=1
sh.save('x/alt3.png')
