# inat.py NAME TAXON [PAGE]: contact sheet of CC0 iNaturalist photos
import sys,io,json,requests
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
H={'User-Agent':'collage-asset-fetch/1.0'}; A='https://api.inaturalist.org/v1/'
def run(name,taxon,page=1,extra=''):
    t=requests.get(A+'taxa',params={'q':taxon,'per_page':1},headers=H,timeout=20).json()['results'][0]
    r=requests.get(A+'observations?photo_license=cc0&photos=true&order_by=votes&per_page=40&page=%s&taxon_id=%d%s'%(page,t['id'],extra),headers=H,timeout=30).json()
    P=[]
    for o in r['results']:
        for p in o['photos'][:2]:
            if p.get('license_code')=='cc0': P.append((p['id'],p['url'],o['id'],o['user']['login'],o['taxon']['name'],p.get('original_dimensions')))
    P=P[:40]
    def g(p):
        try: return Image.open(io.BytesIO(requests.get(p[1].replace('square','small'),headers=H,timeout=20).content)).convert('RGB')
        except Exception: return Image.new('RGB',(200,200))
    with ThreadPoolExecutor(6) as x: I=list(x.map(g,P))
    S=Image.new('RGB',(10*200,4*200)); d=ImageDraw.Draw(S)
    for k,i in enumerate(I):
        i.thumbnail((198,198)); S.paste(i,(k%10*200,k//10*200)); d.text((k%10*200+4,k//10*200+4),str(k),fill='yellow',stroke_width=2,stroke_fill='black')
    S.save(f's_{name}.jpg',quality=85); json.dump(P,open(f's_{name}.json','w')); print(name,t['name'],r['total_results'],len(P))
if __name__=='__main__': run(*sys.argv[1:])
