"""Save the organised scene with one named camera per view, then render the final stills.
blender -b scene.blend --python final.py -- out.blend renders_dir scale spp"""
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *;import shots,rig
blend,out,scale,spp=sys.argv[sys.argv.index('--')+1:][:4]
for n in shots.SH: shots.pose(n,rig.cam('CAM_'+n,(0,0,0),(0,1,0)))
c,wh,sk,sr,ex,x=shots.pose('hero_water');rig.settings(int(wh[0]*float(scale))//2*2,int(wh[1]*float(scale))//2*2,int(spp),.04);rig.sky(sk,sr);s=bpy.context.scene;s.view_settings.exposure=ex;s.camera=bpy.data.objects['CAM_hero_water']
for k,v in shots.BASE.items(): set_value(k,v)
bpy.ops.wm.save_as_mainfile(filepath=blend,compress=True);bpy.ops.file.make_paths_relative();bpy.ops.wm.save_mainfile(compress=True);print('R SAVED',round(os.path.getsize(blend)/1e6),'MB',flush=True)
ALL=(['hero_water','waterfront','arrival','coffee','coffee_in','lobby','residence2'],['dusk','dusk_aerial'],['business','precinct','promenade','terrace','aerial_day','facade','lookup','residence','district'],['clouds'])
only=sys.argv[sys.argv.index('--')+5:]
for g in ALL:
    g=[n for n in g if not only or n in only]
    shots.go(out,float(scale),int(spp),g,.04)
