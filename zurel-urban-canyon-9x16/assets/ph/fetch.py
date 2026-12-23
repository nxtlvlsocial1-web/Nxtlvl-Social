import json, os, urllib.request, sys
o = urllib.request.build_opener(); o.addheaders = [("User-Agent", "nxtlvl-asset-fetch/1.0")]; urllib.request.install_opener(o)
def get(u): return json.load(urllib.request.urlopen(u))
def dl(u, p):
    if os.path.exists(p) and os.path.getsize(p) > 1000: return
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    urllib.request.urlretrieve(u, p); print('got', p, os.path.getsize(p))
for h in ['kloppenheim_06_puresky', 'belfast_sunset_puresky']:
    f = get(f'https://api.polyhaven.com/files/{h}')
    dl(f['hdri']['4k']['hdr']['url'], f'hdri/{h}_4k.hdr')
maps = {'Diffuse':'diff','nor_gl':'nor','Rough':'rough','Displacement':'disp','arm':'arm','AO':'ao','Metal':'metal'}
for t in ['asphalt_02','clean_asphalt','rectangular_facade_tiles','concrete_tile_facade','metal_plate','painted_metal_shutter','concrete_wall_008','blue_metal_plate']:
    f = get(f'https://api.polyhaven.com/files/{t}')
    for k, short in maps.items():
        if k in f and '2k' in f[k]:
            fmt = 'jpg' if 'jpg' in f[k]['2k'] else 'png'
            dl(f[k]['2k'][fmt]['url'], f'tex/{t}/{t}_{short}.{fmt}')
print('done')
