"""Cinematic walkthrough: ten slow camera moves cut together.
blender -b ../jeddah_tower.blend --python film.py -- outdir w h spp fps [shot ...]   (frames resume where they stopped)"""
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *;import shots,rig,tower as T
A=lambda r,a,z:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),z)
def L(rot,z0,*p):
    R=Matrix.Translation((0,0,z0))@Matrix.Rotation(math.radians(rot),4,'Z');return [tuple(R@Vector(q)) for q in p]
Y1=float(T.L('A',481.2))-.45;Y0=Y1-15.5
lb=lambda *p:L(-120,0,*p);rs=lambda *p:L(180,481.2,*p)
# name: seconds, (from,to) position, (from,to) target, (from,to) lens, sky, sun az, exposure, extra
F={
 '01_clouds':(3.0,((-820,-1000,560),(-700,-1010,625)),((0,0,690),(0,0,700)),(40,40),'golden',200,.75,{'clouds':1}),
 '02_water':(3.0,((-250,-640,-9),(-120,-560,-3)),((0,0,250),(0,0,215)),(22,22),'golden',215,.6,{}),
 '03_facade':(2.5,((-95,-165,120),(-75,-150,215)),((-5,-20,190),(-5,-20,270)),(30,30),'day',235,.05,{}),
 '04_terrace':(3.0,((-86,-62,655),(-58,-78,646)),((-24,-14,630),(-24,-14,630)),(28,28),'day',235,.3,{}),
 '05_arrival':(2.5,((92,-73,1.6),(86,-66.5,4.2)),((36,-6,12),(32,-8,10)),(20,20),'golden',250,.75,{}),
 '06_lobby':(3.0,lb((-10.6,31.1,1.8),(-8.4,31.9,2.7)),lb((6,31.6,4.2),(9,31.4,4.0)),(18,18),'golden',228,.55,{}),
 '07_residence':(3.0,rs((8.9,Y1-3.7,1.7),(6.0,Y1-5.0,1.75)),rs((-4.0,Y0+1.5,2.6),(-6.0,Y0+3.0,2.5)),(18,18),'day',250,.85,{}),
 '08_street':(2.5,(A(166.4,186.6,-4.3),A(166.8,183.4,-3.0)),(A(172.5,158,.5),A(172.5,156,.3)),(22,22),'day',250,.4,{}),
 '09_cafe':(2.5,((-54.5,-139.0,-10.4),(-48.0,-137.4,-10.4)),((-42.0,-130.0,-9.7),(-39.4,-129.6,-9.8)),(24,24),'golden',250,1.1,{}),
 '10_dusk':(4.0,((-560,-600,250),(-690,-700,370)),((0,30,190),(0,40,250)),(22,22),'blue',195,1.9,{'sky':.075,'vals':shots.NIGHT}),
}
def run(out,w,h,spp,fps,names):
    s=bpy.context.scene;c=bpy.data.objects.get('CAM_FILM') or rig.cam('CAM_FILM',(0,0,0),(0,1,0));s.camera=c
    for n in names:
        sec,P,G,Ln,sk,sr,ex,x=F[n];N=round(sec*fps);os.makedirs(f'{out}/{n}',exist_ok=True);cl=bpy.data.collections['06_CLOUD_SEA'];on='clouds' in x
        todo=[i for i in range(N) if not os.path.exists(f'{out}/{n}/{i:04d}.jpg')]
        if not todo: continue
        if cl.hide_render==on: cl.hide_render=not on;cl.hide_viewport=not on
        rig.settings(w,h,spp,.08);rig.put(s.cycles,volume_bounces=3 if on else 0,use_animated_seed=False) if hasattr(s.cycles,'use_animated_seed') else rig.put(s.cycles,volume_bounces=3 if on else 0)
        rig.sky(sk,sr,x.get('sky',1.0),11000);rig.put(s.view_settings,exposure=float(ex));rig.put(s.render.image_settings,file_format='JPEG',quality=95)
        for k,v in {**shots.BASE,**x.get('vals',{})}.items(): set_value(k,v)
        for i in todo:
            t=time.time();u=i/(N-1);u=u*.8+.2*u*u*(3-2*u);m=lambda a,b:Vector(a).lerp(Vector(b),u);p,g=m(*P),m(*G);c.location=p;c.rotation_euler=(g-p).to_track_quat('-Z','Y').to_euler();c.data.lens=Ln[0]+(Ln[1]-Ln[0])*u
            s.render.filepath=f'{out}/{n}/{i:04d}.jpg';bpy.ops.render.render(write_still=True);print('R',n,i,round(time.time()-t,2),flush=True)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:];run(a[0],int(a[1]),int(a[2]),int(a[3]),float(a[4]),a[5:] or list(F))
