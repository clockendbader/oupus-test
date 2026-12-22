"""Build the whole scene. blender -b --python build.py -- out.blend"""
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *;import tower,canopy,site_,city,nature,life,retail,interiors,layout,rig
def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name='Jeddah_Tower';s.unit_settings.system='METRIC'
    for m in (tower,canopy,site_,city,retail,interiors,layout):
        t=time.time();m.build();print('BUILD',m.__name__,round(time.time()-t,1),flush=True)
    rig.cloud_sea();rig.apply_haze();rig.light_sampling();rig.compact_images();rig.settings(1920,1080,128,.02);rig.sky('day',230);bpy.ops.wm.save_as_mainfile(filepath=out,compress=False);print('SAVED',out,round(os.path.getsize(out)/1e6),'MB')
if __name__=='__main__': main(sys.argv[-1])
