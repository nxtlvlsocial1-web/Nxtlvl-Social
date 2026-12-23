import json,requests,sys
from concurrent.futures import ThreadPoolExecutor
W={'hum':[34,9],'paphi':[5,20,29,22,28,4],'monstera':[4,12,32,34,35],'treefern':[20,34,5],'palm':[27,21],'bfly2':[9,22,37,11],'lotus':[14,21,24,1,20],'feather':[13,25],'pea':[0,16,15],'pea2':[7,5]}
J=[]
for s,L in W.items():
    d=json.load(open(f's_{s}.json'))
    for k in L: J.append((f'{s}_{k}',d[k]))
def g(j):
    n,p=j; u=p[1].replace('square','original'); r=requests.get(u,headers={'User-Agent':'collage-asset-fetch/1.0'},timeout=60); open(f'raw/{n}.jpg','wb').write(r.content)
    return dict(name=n,photo=p[0],observation=f'https://www.inaturalist.org/observations/{p[2]}',by=p[3],species=p[4],licence='CC0',size=p[5])
with ThreadPoolExecutor(5) as x: R=list(x.map(g,J))
json.dump(R,open('credits.json','w'),indent=1); [print(r['name'],r['size'],r['species'],r['by']) for r in R]
