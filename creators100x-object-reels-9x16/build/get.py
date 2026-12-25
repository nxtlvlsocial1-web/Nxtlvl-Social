import json,os,urllib.request,concurrent.futures as cf,subprocess
import os; S=os.path.dirname(os.path.abspath(__file__))+'/dl/'
def cu(u,o):
    os.makedirs(os.path.dirname(o),exist_ok=True)
    if not os.path.exists(o): subprocess.run(['curl','-sfL','-o',o,u],check=True)
def files(i): return json.loads(subprocess.run(['curl','-sf','https://api.polyhaven.com/files/'+i],capture_output=True,check=True).stdout)
jobs=[]
def model(i,r='2k'):
    f=files(i); b=f['blend'].get(r) or f['blend']['1k']; b=b['blend']; jobs.append((b['url'],f'{S}{i}/{i}.blend')); [jobs.append((v['url'],f'{S}{i}/{k}')) for k,v in b['include'].items()]
def tex(i,r='2k'):
    f=files(i)
    for k in ('Diffuse','diff','nor_gl','Rough','rough','Displacement'):
        if k in f and r in f[k]: x=f[k][r].get('jpg') or f[k][r].get('png'); jobs.append((x['url'],f'{S}tex/{i}_{k.lower()}.'+x['url'].rsplit('.',1)[1]))
def hdri(i,r='2k'): jobs.append((files(i)['hdri'][r]['hdr']['url'],f'{S}hdri/{i}.hdr'))
with cf.ThreadPoolExecutor(8) as ex:
    list(ex.map(lambda a:a[0](*a[1:]),[(model,'strawberry_chocolate_cake'),(model,'cardboard_box_01'),(model,'potted_plant_04','1k'),(model,'wooden_cutting_board','1k'),(model,'namaqualand_boulder_02','1k'),(model,'croissant','1k'),(model,'ceramic_vase_03','1k'),(model,'food_lime_01','1k'),(tex,'wood_table_001'),(tex,'kitchen_wood'),(tex,'oak_wood_planks'),(tex,'coast_sand_01'),(tex,'sandy_gravel'),(tex,'long_white_tiles'),(tex,'square_tiled_wall'),(tex,'wood_floor_deck'),(tex,'laminate_floor_02'),(hdri,'goegap'),(hdri,'klippad_sunrise_2'),(hdri,'kiara_interior'),(hdri,'lythwood_room'),(hdri,'small_empty_room_4')]))
    list(ex.map(lambda j:cu(*j),jobs))
