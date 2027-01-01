import json,os,sys,urllib.request as u
from concurrent.futures import ThreadPoolExecutor as P
O=sys.argv[1]; H={"User-Agent":"asset-fetch/1.0"}
def get(url,p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    with u.urlopen(u.Request(url,headers=H),timeout=60) as r: b=r.read()
    open(p,"wb").write(b)
jobs=[]
def info(a): return json.load(u.urlopen(u.Request("https://api.polyhaven.com/files/"+a,headers=H),timeout=30))
for a,q in [("vintage_video_camera","2k"),("flood_lights","2k"),("metal_stool_02","2k"),("plastic_crate_02","2k"),("strawberry_chocolate_cake","1k"),("mid_century_lounge_chair","1k")]:
    g=info(a)["gltf"][q]["gltf"]; jobs.append((g["url"],f"{O}/{a}/{a}.gltf")); jobs+= [(v["url"],f"{O}/{a}/{k}") for k,v in g["include"].items()]
    jobs.append((f"https://cdn.polyhaven.com/asset_img/thumbs/{a}.png?height=300",f"{O}/th_{a}.png"))
for a in ["concrete_floor_worn_001","concrete_wall_006"]:
    f=info(a); 
    for m,n in(("Diffuse","diff"),("Rough","rough"),("nor_gl","nor")): jobs.append((f[m]["2k"]["jpg"]["url"],f"{O}/{a}/{n}.jpg"))
jobs.append((info("studio_small_09")["hdri"]["2k"]["hdr"]["url"],f"{O}/studio.hdr")) 
with P(8) as e: list(e.map(lambda j:get(*j),jobs))
print(len(jobs))
