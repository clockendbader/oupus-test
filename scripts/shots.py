"""Shot list. blender -b scene.blend --python shots.py -- outdir scale spp name [name...]"""
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *;import rig,tower as T
# name: (loc,target,lens,(w,h),sky,sky_rot,exposure,dict)
L=lambda a,b,rot=-120,z=0:{'local':(a,b,rot,z)}
PO=lambda r,a,z:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),z)
NIGHT={'STRENGTH':7.0,'BLADE':.22,'CITYLIGHT':.14,'ROADGLOW':.015,'LAMP':14.0,'HEADLIGHT':12.0,'TAILLIGHT':3.0}
SH={
 # level cameras with rise (shift) keep the tower's edges true, as in architectural photography
 'hero_water':((-545,-905,-9.5),(0,0,-9.5),31,(1600,2400),'golden',205,.6,{'shift':(0,.385)}),
 'aerial_day':((-840,-1010,430),(0,0,430),24.5,(2400,1500),'day',250,.35,{'shift':(0,.035)}),
 'district':((-640,-560,330),(-60,40,62),27,(2400,1500),'day',250,.35,{}),
 'waterfront':((30,-300,-9.0),(2,0,26),27,(2400,1500),'golden',222,.6,{}),
 'dropoff':((66,-74,1.75),(28,6,9.5),20,(2000,2000),'golden',228,.7,{}),
 'arrival':((94.5,-70.5,1.45),(38,-6,12.5),21,(2400,1500),'golden',250,.75,{}),
 'promenade':((-60,-136.9,-10.35),(-14,-143.5,-8.8),23,(2400,1350),'day',200,.35,{}),
 'coffee':((-49.5,-138.2,-10.4),(-40.4,-130.0,-9.7),24,(2400,1350),'golden',250,1.1,{}),
 'coffee_in':((-45.9,-126.6,-10.4),(-37.2,-124.9,-10.7),19,(2400,1350),'golden',250,.7,{}),
 'dusk':((-545,-905,-9.5),(0,0,-9.5),31,(1600,2400),'blue',205,1.9,{'shift':(0,.385),'sky':.065,'vals':NIGHT}),
 'dusk_aerial':((-640,-640,330),(0,40,170),24,(2400,1500),'blue',195,1.9,{'sky':.075,'vals':NIGHT}),
 'dusk_prom':((-60,-136.9,-10.35),(-14,-143.5,-8.6),23,(2400,1350),'blue',235,1.7,{'sky':.09,'vals':NIGHT}),
 'terrace':((-60,-52,648),(-21,-12,629.5),29,(1800,2250),'day',235,.3,{}),
 'facade':((-60,-150,150),(-5,-20,215),40,(1600,2000),'day',235,0,{}),
 'precinct':((-96,-104,48),(-232,84,9),23,(2400,1350),'day',250,.35,{}),
 'business':(PO(166.2,187.0,-4.3),PO(172.5,158,0.5),22,(2400,1350),'day',250,.4,{}),
 'lookup':((-46,-62,1.6),(-8,-10,190),14,(1600,2000),'day',235,.1,{}),
 'clouds':((-900,-1080,600),(0,0,665),48,(2000,2500),'golden',200,.75,{'clouds':1}),
 'lobby':((0,0,0),(0,0,0),17,(2400,1350),'golden',228,.55,L((-11.5,31.0,1.65),(6,31.6,4.2))),
 'lobby2':((0,0,0),(0,0,0),17,(2400,1350),'golden',228,.55,L((12.4,35.0,1.65),(-7,29.4,4.4))),
 'residence':((0,0,0),(0,0,0),19,(2400,1350),'day',250,.75,L((-8.6,'y0+4.0',1.65),(2.6,'y1-2',2.0),180,481.2)),
 'residence2':((0,0,0),(0,0,0),18,(2400,1350),'golden',228,1.0,L((8.9,'y1-3.7',1.7),(-4.0,'y0+1.5',2.6),180,481.2)),
}
def spec(n):
    l,t,ln,wh,sk,sr,ex,x=SH[n]
    if 'local' in x:
        a,b,rot,z=x['local'];y1=float(T.L('A',481.2))-.45;y0=y1-15.5;ev=lambda v:eval(v,{'y0':y0,'y1':y1}) if isinstance(v,str) else v
        R=Matrix.Translation((0,0,z))@Matrix.Rotation(math.radians(rot),4,'Z');l=R@Vector([ev(v) for v in a]);t=R@Vector([ev(v) for v in b])
    return Vector(l),Vector(t),ln,wh,sk,sr,ex,x
def pose(n,c=None):
    """aim the one render camera; no objects are added or removed, so Cycles keeps the scene on the GPU"""
    l,t,ln,wh,sk,sr,ex,x=spec(n);c=c or bpy.data.objects.get('CAM_RENDER') or rig.cam('CAM_RENDER',(0,0,0),(0,1,0))
    c.location=l;c.rotation_euler=(t-l).to_track_quat('-Z','Y').to_euler();c.data.lens=ln;c.data.shift_x,c.data.shift_y=x.get('shift',(0,0))
    c.data.dof.use_dof='fstop' in x
    if 'fstop' in x: c.data.dof.aperture_fstop=x['fstop'];c.data.dof.focus_distance=x.get('focus') or (t-l).length
    return c,wh,sk,sr,ex,x
def go(out,scale,spp,names,noise=.05):
    for n in sorted(names,key=lambda n:SH[n][4]):
        cl=bpy.data.collections.get('06_CLOUD_SEA');on='clouds' in SH[n][7]
        if cl and cl.hide_render==on: cl.hide_render=not on;cl.hide_viewport=not on
        rig.put(bpy.context.scene.cycles,volume_bounces=4 if on else 0)
        t0=time.time();c,wh,sk,sr,ex,x=pose(n);rig.settings(int(wh[0]*scale)//2*2,int(wh[1]*scale)//2*2,spp,noise);rig.sky(sk,sr,x.get('sky',1.0),x.get('haze',11000),x.get('hz',1.0));bpy.context.scene.view_settings.exposure=ex
        for k,v in {**BASE,**x.get('vals',{})}.items(): set_value(k,v)
        rig.render(c,f'{out}/{n}.png');print('R',n,round(time.time()-t0,1),flush=True)
BASE={'ROADGLOW':0.0,'BLADE':0.0,'STRENGTH':1.5,'CITYLIGHT':0.0,'LAMP':0.0,'HEADLIGHT':1.0,'TAILLIGHT':.4}
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:];go(a[0],float(a[1]),int(a[2]),a[3:])
