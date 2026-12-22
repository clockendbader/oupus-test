"""Write a self-contained copy with every texture and the three skies inside.  blender -b ../jeddah_tower.blend --python pack.py -- out.blend"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,rig
for k in ('day','blue','golden'): rig.sky(k,205,1.0,11000).use_fake_user=True
bpy.context.scene.render.filepath='//render';bpy.ops.file.pack_all();o=os.path.abspath(sys.argv[-1]);bpy.ops.wm.save_as_mainfile(filepath=o,compress=True,copy=True);print('R PACKED',round(os.path.getsize(o)/1e6),'MB',flush=True)
