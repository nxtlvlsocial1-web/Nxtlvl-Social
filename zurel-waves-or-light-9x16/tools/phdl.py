import json,sys,os,urllib.request as u,concurrent.futures as cf
D=sys.argv[1];H={'User-Agent':'blender-asset-fetch/1.0'}
def j(n):return json.load(u.urlopen(u.Request('https://api.polyhaven.com/files/'+n,headers=H),timeout=40))
def g(url,p):
    if os.path.exists(p):return
    os.makedirs(os.path.dirname(p),exist_ok=True);d=u.urlopen(u.Request(url,headers=H),timeout=170).read();open(p,'wb').write(d)
jobs=[]
for n,r in [('dirty_concrete','4k'),('concrete_layers_02','4k'),('wet_mossy_concrete_wall','4k'),('concrete_wall_004','4k'),('concrete_floor_worn_001','4k')]:
    f=j(n)
    for k,s in [('Diffuse','col'),('Rough','rough'),('nor_gl','nor'),('Displacement','disp')]:
        if k in f: jobs.append((f[k][r]['jpg']['url'],f'{D}/tex/{n}_{s}.jpg'))
        else: print(n,'no',k)
f=j('overcast_soil_puresky');jobs.append((f['hdri']['8k']['hdr']['url'],f'{D}/sky/overcast.hdr'))
for n,r in [('industrial_wall_lamp','2k'),]:
    f=j(n)['blend'][r]['blend'];jobs.append((f['url'],f'{D}/models/{n}/{n}.blend'))
    for k,v in f['include'].items(): jobs.append((v['url'],f'{D}/models/{n}/{k}'))
with cf.ThreadPoolExecutor(8) as ex:
    for t in [ex.submit(g,*a) for a in jobs]:
        try:t.result()
        except Exception as e:print('ERR',e)
