import sys,json,urllib.request,urllib.parse,io,os
from concurrent.futures import ThreadPoolExecutor as T
from PIL import Image,ImageDraw
UA={'User-Agent':'poster-reel-sample/1.0'}
def get(u,t=12):
    for _ in range(2):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t).read()
        except Exception as e:err=e
    return None
def met(q,n):
    d=get('https://collectionapi.metmuseum.org/public/collection/v1.1/search?'+urllib.parse.urlencode({'q':q,'hasImages':'true','isPublicDomain':'true','limit':30,'offset':0}))
    if not d:return []
    j=json.loads(d);ids=j.get('objectIDs') or [x.get('objectID') if isinstance(x,dict) else x for x in j.get('data',[])]
    def o(i):
        r=get(f'https://collectionapi.metmuseum.org/public/collection/v1/objects/{i}')
        if not r:return None
        r=json.loads(r)
        return (f"met:{i}",r['title'][:34],r['primaryImageSmall'],r['primaryImage'],r['objectURL']) if r.get('isPublicDomain') and r.get('primaryImage') else None
    with T(6) as p:return [x for x in p.map(o,(ids or [])[:24]) if x][:n]
def cma(q,n):
    d=get('https://openaccess-api.clevelandart.org/api/artworks/?'+urllib.parse.urlencode({'q':q,'cc0':1,'has_image':1,'limit':n}))
    if not d:return []
    return [(f"cma:{x['id']}",x['title'][:34],x['images']['web']['url'],x['images'].get('print',x['images']['web'])['url'],x['url']) for x in json.loads(d)['data'] if x.get('images') and x['images'].get('web')]
rows=[];qs=sys.argv[2:]
def one(q):return q,(met(q,7)+cma(q,5))
with T(4) as p:rows=list(p.map(one,qs))
idx={}
def th(x):
    b=get(x[2])
    try:
        i=Image.open(io.BytesIO(b)).convert('RGB');i.thumbnail((200,200));return i
    except Exception:return None
sh=Image.new('RGB',(12*206,len(rows)*240),'#ddd');dr=ImageDraw.Draw(sh)
for r,(q,l) in enumerate(rows):
    with T(8) as p:im=list(p.map(th,l))
    dr.text((4,r*240+2),q,fill='red')
    for c,(x,i) in enumerate(zip(l,im)):
        idx[x[0]]=dict(title=x[1],full=x[3],page=x[4])
        if i:sh.paste(i,(c*206,r*240+14))
        dr.text((c*206,r*240+216),x[0]+' '+x[1][:16],fill='black')
sh.save(f'/dev/shm/pr/x/{sys.argv[1]}.png')
f='/dev/shm/pr/x/index.json';o=json.load(open(f)) if os.path.exists(f) else {};o.update(idx);json.dump(o,open(f,'w'));print({q:len(l) for q,l in rows})
