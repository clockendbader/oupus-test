"""Download the CC0 Poly Haven assets (and the CC-BY Khronos car) the scene uses.
usage: fetch_assets.py            everything the build needs (about 1 GB)
       fetch_assets.py kind res id...   selected assets"""
import sys, json, os, urllib.request, concurrent.futures as cf
ROOT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'library')
UA={'User-Agent':'generic-asset-client/1.0'}
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
def save(u,p):
    if os.path.exists(p) and os.path.getsize(p)>0: return
    os.makedirs(os.path.dirname(p),exist_ok=True); d=get(u); open(p,'wb').write(d)
def job(kind,res,i):
    try:
        f=json.loads(get('https://api.polyhaven.com/files/'+i))
        if kind=='models':
            r=res if res in f['blend'] else sorted(f['blend'])[0]
            b=f['blend'][r]['blend']; base=f'{ROOT}/models/{i}/'
            jobs=[(b['url'],base+i+'.blend')]+[(v['url'],base+k) for k,v in b.get('include',{}).items()]
        elif kind=='hdri':
            jobs=[(f['hdri'][res]['hdr']['url'],f'{ROOT}/hdri/{i}_{res}.hdr')]
        else:
            m={'Diffuse':'diff','nor_gl':'nor','Rough':'rough','Displacement':'disp'}
            jobs=[(f[k][res]['jpg']['url'],f'{ROOT}/textures/{i}_{v}.jpg') for k,v in m.items() if k in f]
        for u,p in jobs: save(u,p)
        return i+' ok'
    except Exception as e: return f'{i} FAIL {e!r}'
MODELS='''CashRegister_01 Ottoman_01 bar_chair_round_01 brass_vase_01 brass_vase_03 carrot_cake ceramic_vase_01
ceramic_vase_02 coffee_table_round_01 croissant dining_chair_02 fern_02 island_tree_01
mid_century_lounge_chair modern_arm_chair_01 modern_ceiling_lamp_01 outdoor_table_chair_set_01
pachira_aquatica_01 potted_plant_01 potted_plant_02 round_wooden_table_01 shrub_02 shrub_04 side_table_01
standing_chalkboard_01 strawberry_chocolate_cake tea_set_01 tree_small_02 wooden_bowl_01'''.split()
TEXTURES='''aerial_sand asphalt_02 coast_sand_01 concrete_floor_02 granite_tile herringbone_parquet large_floor_tiles_02
leafy_grass marble_01 oak_veneer_01 plastered_wall_04 poly_wool_herringbone terrazzo_tiles walnut_veneer
white_sandstone_blocks_02'''.split()
HDRIS='''belfast_sunset_puresky kloofendal_48d_partly_cloudy_puresky kloppenheim_06_puresky qwantani_dusk_2_puresky
table_mountain_2_puresky'''.split()
CAR='https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/CarConcept/'
if __name__=='__main__':
    if len(sys.argv)>1: k,r,*ids=sys.argv[1:];todo=[(k,r,i) for i in ids]
    else:
        todo=[('models','1k',i) for i in MODELS]+[('textures','2k',i) for i in TEXTURES]+[('hdri','8k',i) for i in HDRIS]
        for u,f in (('glTF-Binary/CarConcept.glb','CarConcept.glb'),('LICENSE.md','LICENSE.md')): save(CAR+u,f'{ROOT}/models/CarConcept/{f}')
    with cf.ThreadPoolExecutor(8) as ex: out=list(ex.map(lambda a:job(*a),todo))
    print(sum(o.endswith('ok') for o in out),'ok;',[o for o in out if 'FAIL' in o])
