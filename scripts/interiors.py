"""Grand lobby (bay A-B) and double-height sky residence (wing A, level 120)."""
from common import *
from common import _defs
import tower as T, canopy as CN, retail as R, nature, life
prop=R.prop
def rug(mb,x,y,w,d,rot,mat): mb.box((x,y,.012),(w,d,.024),mat,rot)
def floorlamp(mb,x,y,h=1.75):
    mb.cyl((x,y,0),.17,.03,'Shop_Brass',20);mb.tube([(x,y,.03),(x,y,h-.1)],.012,'Shop_Brass',6);mb.lathe([(.24,h-.32),(.17,h)],'Lamp_Shade',(x,y,0),24);mb.lathe([(.001,h-.28),(.05,h-.22),(.001,h-.12)],'Shop_Bulb',(x,y,0),10)
def sofa(mb,x,y,rot,seats=3,fab='Boucle',w=.92,back=True,arms=(1,1),pillows=True,seed=0):
    """contemporary low sofa; faces local +y"""
    rg=np.random.default_rng(seed);cs,sn=math.cos(rot),math.sin(rot);Q=lambda a,b,z:(x+a*cs-b*sn,y+a*sn+b*cs,z);L_=seats*w;aw=.24
    mb.box(Q(0,0,.07),(L_+aw*(sum(arms))-.16,.86,.10),'Car_Trim',rot)
    off=(arms[1]-arms[0])*aw/2;mb.cushion(Q(off,0,.22),(L_+aw*sum(arms),1.02,.24),fab,rot,.14)
    for k in range(seats): mb.cushion(Q(-L_/2+w*(k+.5),.07,.40),(w*.995,.86,.22),fab,rot,.26)
    if back:
        for k in range(seats): mb.cushion(Q(-L_/2+w*(k+.5),-.33,.64),(w*.985,.26,.50),fab,rot,.30,-.16)
    for s_,on in zip((-1,1),arms):
        if on: mb.cushion(Q(s_*(L_/2+aw/2),0,.40),(aw,1.02,.46),fab,rot,.26)
    if pillows:
        for k in range(seats):
            if rg.random()<.75: mb.cushion(Q(-L_/2+w*(k+.5)+rg.uniform(-.15,.15),-.14,.70),(.46,.15,.46),('Pillow_Rust','Pillow_Sand','Pillow_Teal')[rg.integers(3)],rot+rg.uniform(-.2,.2),.42,-.30)
def club(mb,x,y,rot,fab='Pillow_Rust'):
    """barrel-back club chair; faces local +y"""
    cs,sn=math.cos(rot),math.sin(rot);Q=lambda a,b,z:(x+a*cs-b*sn,y+a*sn+b*cs,z)
    mb.cyl(Q(0,0,0),.28,.05,'Shop_Brass',28);mb.cyl(Q(0,0,.05),.05,.12,'Shop_Brass',16)
    mb.cushion(Q(0,.02,.31),(.80,.80,.30),fab,rot,.55)
    a=np.linspace(-.35,math.pi+.35,30)+math.pi;G=[]
    for r0,z0 in ((.33,.24),(.43,.20),(.47,.34),(.47,.60),(.44,.72),(.38,.74),(.34,.66),(.33,.44),(.33,.24)):
        ht=np.interp(np.abs(a-1.5*math.pi),[0,1.0,1.95],[1.08,1.0,.80]);G.append([Q(r0*math.cos(t),r0*math.sin(t),.2+(z0-.2)*h) for t,h in zip(a,ht)])
    mb.grid(np.array(G),fab,True);[mb.poly(np.array([g[i] for g in G[:-1]])[::(1 if i else -1)],fab) for i in (0,-1)]
def lowtable(mb,x,y,r=.62,h=.36,top='Lobby_Floor',base='Bronze'):
    mb.lathe([(r*.50,0),(r*.36,h*.5),(r*.58,h-.04)],base,(x,y,0),40);mb.lathe([(.001,h-.04),(r*.97,h-.04),(r,h-.02),(r*.985,h),(.001,h)],top,(x,y,0),56,smooth=False)
def softlight(c,name,loc,size,watts,col=(1,.82,.62),aim=(0,0,-1),size2=None):
    d=bpy.data.lights.new(name,'AREA');d.shape='RECTANGLE';d.size=size;d.size_y=size2 or size;d.energy=watts;d.color=col;o=bpy.data.objects.new(name,d);o.location=loc;o.rotation_euler=Vector(aim).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;o.visible_glossy=False;o.visible_transmission=False;c.objects.link(o)
def suite():
    """local: x across the wing, y toward the view (glass end wall), z=0 finished floor"""
    key='Sky_Residence_Fitout'
    c=bpy.data.collections.new(key);mb=MB();gl=MB();rg=np.random.default_rng(4);zf=T.SUITE[0]+T.FO;Lw=float(T.L('A',zf));y1=Lw-.45;y0=y1-15.5;H=7.62
    poly=[(p[0]*-1,-p[1]) for p in T.outline(zf+.01,.12,'A') ]
    P=np.array(poly);P=P[P[:,1]>y0-1];P=P-[0,0]
    X=lambda y:10.1
    mb.box((0,(y0+y1)/2,.01),(20.2,y1-y0,.02),'Suite_Oak')
    mz=MB() # mezzanine library, built at floor level then lifted
    # back wall: walnut library + travertine hearth
    mb.box((0,y0-.15,H/2),(20.4,.3,H),'Suite_Plaster');mb.box((0,y0+.1,H/2),(5.2,.3,H),'Lobby_Travertine')
    mb.box((0,y0+.26,.78),(3.2,.05,.62),'Car_Trim');mb.box((0,y0+.27,.60),(3.0,.04,.10),'Fire')
    for sx in (-1,1):
        mb.box((sx*6.4,y0+.22,H/2),(7.4,.12,H),'Shop_Walnut')
        for lv,(z0,h) in enumerate(((0,3.3),(3.9,3.3))):
            tg=mb if lv==0 else mz
            for k in range(3):
                zs,Rr=R.shelf(tg,sx*6.4-2.4+k*2.4,y0+.31,2.3,h+z0*0,6,'Shop_Walnut',math.pi)
                if lv: pass
                for z in zs:
                    a=-1.0
                    while a<1.0:
                        t=rg.uniform(.02,.05)
                        if rg.random()<.62: q=Rr(a,-.16);hh=rg.uniform(.2,.3);tg.box((*q,z+hh/2),(t*.94,.2,hh),'Book_%d'%rg.integers(6))
                        elif rg.random()<.25: q=Rr(a+.1,-.16);tg.lathe([(.05,0),(.09,.08),(.05,.19),(.035,.24)],('Shop_White','Shop_Brass','Shop_Amber')[rg.integers(3)],(*q,z),16);t=.25
                        a+=t
    mb.box((0,y0+.75,3.72),(20.2,1.5,.2),'Suite_Plaster');gl.box((0,y0+1.48,4.35),(20.2,.02,1.05),'Rail_Glass');mb.box((0,y0+1.48,4.9),(20.2,.05,.05),'Shop_Brass');mb.box((0,y0+1.46,3.63),(20,.02,.03),'Suite_Cove')
    # ceiling with recessed cove and downlights
    mb.box((0,(y0+y1)/2-.2,H-.02),(20.2,y1-y0-.6,.05),'Tower_Ceiling');mb.box((0,y0+8.2,H-.16),(13,8,.18),'Suite_Plaster')
    for a,b,w,d in ((0,y0+4.16,13,.04),(0,y0+12.24,13,.04),(-6.54,y0+8.2,.04,8),(6.54,y0+8.2,.04,8)): mb.box((a,b,H-.12),(w,d,.05),'Suite_Cove')
    for x in np.linspace(-8.6,8.6,7):
        for y in (y0+2.6,y1-1.3): mb.cyl((x,y,H-.062),.05,.012,'Light_Down',12);a=np.linspace(0,-2*np.pi,12,endpoint=False);mb.poly(np.c_[x+.045*np.cos(a),y+.045*np.sin(a),np.full(12,H-.064)],'Light_Down')
    # sculptural pendant: brass rings
    for r,z,t in ((1.55,5.3,.10),(1.15,5.75,-.14),(.75,6.15,.2)):
        a=np.linspace(0,2*np.pi,64,endpoint=False);p=np.c_[-1.2+r*np.cos(a),y0+8.4+r*np.sin(a),z+t*np.cos(a)*r];mb.tube(p,.030,'Shop_Brass',8,True);mb.tube(p-[0,0,.034],.016,'Ring_Light',6,True);[mb.tube([(-1.2+r*math.cos(q),y0+8.4+r*math.sin(q),z+t*math.cos(q)*r),(-1.2+r*.2*math.cos(q),y0+8.4+r*.2*math.sin(q),H-.1)],.004,'Car_Trim',4) for q in (0,2.09,4.18)]
    # living group
    cy=y0+8.6;rug(mb,-1.2,cy,7.2,5.2,0,'Suite_Rug')
    sofa(mb,-1.2,cy-2.1,0,4,'Boucle',arms=(1,1),seed=2);sofa(mb,-4.35,cy+.1,-math.pi/2,3,'Boucle',seed=5)
    club(mb,1.75,cy+.95,math.pi/2+.25);club(mb,1.75,cy-.65,math.pi/2-.12)
    lowtable(mb,-1.45,cy+.05,.78,.36);lowtable(mb,-.35,cy+.62,.46,.46,'Shop_Brass','Shop_Brass')
    prop(c,'ceramic_vase_02',(-1.2,cy+.25,.36),0,.8);prop(c,'wooden_bowl_01',(-1.7,cy-.1,.36),0,1);lowtable(mb,-3.85,cy-2.25,.30,.50);floorlamp(mb,-4.45,cy-2.35)
    club(mb,5.2,y1-2.6,-.25,'Boucle');club(mb,7.3,y1-2.5,.35,'Boucle');lowtable(mb,6.25,y1-2.3,.32,.50);prop(c,'pachira_aquatica_01',(8.9,y1-1.5,.02),0,1.55,('pachira_aquatica_01_leaves_d','pachira_aquatica_01_bark_d'));mb.lathe([(.22,0),(.30,.5),(.27,.52),(.25,.44),(.001,.44)],'Shop_White',(8.95,y1-1.5,.02),28)
    prop(c,'potted_plant_01',(-9.1,y1-1.4,.02),1,1.5);prop(c,'potted_plant_02',(-8.9,y0+3.0,.02),0,1.3)
    # dining
    dx,dy=6.0,y0+6.2;mb.box((dx,dy,.74),(1.15,3.4,.05),'Lobby_Floor');mb.box((dx,dy-1.0,.36),(.5,.10,.72),'Shop_Brass');mb.box((dx,dy+1.0,.36),(.5,.10,.72),'Shop_Brass')
    for k in range(4):
        for s in (-1,1): prop(c,'dining_chair_02',(dx+s*.86,dy-1.25+k*.83,.02),(-math.pi/2 if s<0 else math.pi/2)+math.pi*0)
        y=dy-1.25+k*.83
        for s in (-1,1): mb.lathe([(.001,0),(.13,.012),(.14,.022)],'Shop_White',(dx+s*.36,y,.768),22);mb.lathe([(.04,0),(.006,.012),(.006,.10),(.04,.15),(.034,.22)],'Clear_Glass',(dx+s*.22,y+.2,.768),14)
    prop(c,'ceramic_vase_01',(dx,dy,.768));[R.pendant(mb,dx,dy-1.1+k*1.1,2.15,.2) for k in range(3)] ;[mb.tube([(dx,dy-1.1+k*1.1,4.2),(dx,dy-1.1+k*1.1,H-.1)],.006,'Car_Trim',4) for k in range(3)]
    # sheer drapes at the side walls and structural fins
    for sx in (-1,1):
        for y in (y0+3.2,):
            mb.box((sx*9.95,y,H/2),(.3,.5,H),'Suite_Plaster')
        t=np.linspace(0,1,70);G=np.array([np.c_[sx*(9.55+.10*np.sin(t*70)),y1-.9-1.7*t,np.full(70,z)] for z in (.03,H-.06)]);mb.grid(G,'Sheer')
    for x,m in ((-7.4,'Art_A'),(7.4,'Art_A')): pass
    softlight(c,'Residence_Fill',(0,y0+8.2,H-.3),12,420,(1,.86,.70),size2=7);softlight(c,'Residence_LibraryWash',(0,y0+4.0,H-.4),17,260,(1,.80,.58),(0,-1,-.75),.6)
    mz.v=[v+np.array([0,0,3.825]) for v in mz.v];mz.obj('Residence_Mezzanine_Library',c)
    mb.obj('Residence_Architecture',c);gl.obj('Residence_Glass',c)
    e=inst(c,(0,0,zf),math.pi,1,coll('Interior_SkyResidence',coll('04_INTERIORS')),'SKY_RESIDENCE_L120');return e,(y0,y1,zf)
def lobby():
    c=bpy.data.collections.new('Grand_Lobby_Fitout');mb=MB();gl=MB();rg=np.random.default_rng(9)
    # local: y outward along the bay bisector, x tangential. tower wall y~23-33, glass y~36-39
    mb.prism([(-5.2,26.6),(5.2,26.6),(5.2,27.5),(-5.2,27.5)],.06,1.12,'Lobby_Travertine','Lobby_Floor');mb.box((0,27.52,.16),(10.2,.03,.05),'Light_Warm');mb.box((0,27.53,.62),(10.4,.03,.5),'Shop_Brass')
    for x in (-3,0,3): mb.box((x,27.0,1.32),(.5,.05,.34),'Car_Trim')
    for sx in (-1,1):
        for (x,y) in ((9.5,33.6),(17.5,37.5)):
            x*=sx;r_=-sx*.45;rug(mb,x,y,5.6,4.2,r_,'Lobby_Rug');Q=lambda a,b:(x+a*math.cos(r_)-b*math.sin(r_),y+a*math.sin(r_)+b*math.cos(r_),.08)
            sofa(mb,*Q(0,-1.5)[:2],r_,3,'Boucle',seed=int(x*3+99));sofa(mb,*Q(0,1.5)[:2],r_+math.pi,3,'Lobby_Teal',seed=int(x*5+99));lowtable(mb,*Q(-.35,0)[:2],.62,.36);lowtable(mb,*Q(.65,.12)[:2],.42,.46,'Shop_Brass','Shop_Brass');club(mb,*Q(-2.25,0)[:2],r_-math.pi/2);club(mb,*Q(2.25,0)[:2],r_+math.pi/2);prop(c,'ceramic_vase_02',(Q(-.35,0)[0],Q(-.35,0)[1],.36),0,.8)
        for x,y in ((13.6,31.8),(13.2,38.0),(21.8,40.2)):
            x*=sx;mb.lathe([(.55,.06),(.72,.85),(.66,.88),(.62,.74),(.001,.74)],'Bronze',(x,y,0),36);prop(c,'pachira_aquatica_01',(x,y,.74),rg.uniform(0,6),1.9,('pachira_aquatica_01_leaves_d','pachira_aquatica_01_bark_d'))
    # suspended installation: 900 hand-blown glass fronds in a rising spiral
    for k in range(900):
        t=k/900;a=t*2*np.pi*4.2;r=1.0+3.9*t**.8+rg.normal(0,.28);x,y=r*1.75*math.cos(a),32.2+r*.62*math.sin(a);z=5.4+4.6*t**1.4+rg.normal(0,.2)+.5*math.sin(3*a);l=rg.uniform(.35,.8)
        m='Glass_Amber' if rg.random()<.42 else 'Glass_Clear';mb.lathe([(.002,0),(.022,l*.18),(.030,l*.5),(.012,l*.92),(.004,l)],m,(x,y,z),8)
        if k%3==0: mb.tube([(x,y,z+l),(x,y,13.2)],.0025,'Car_Trim',3)
        if k%6==0: mb.lathe([(.001,0),(.03,.03),(.001,.06)],'Shop_Bulb',(x,y,z-.07),8)
    softlight(c,'Lobby_Fill',(0,32,12.4),20,2600,(1,.93,.84),size2=6)
    for sx in (-1,1): softlight(c,'Lobby_WallWash',(sx*9,33.5,11.0),14,1300,(1,.90,.78),(-sx*.25,-1,-.55),1.2);softlight(c,'Lobby_SeatFill',(sx*14,35,9.5),8,800,(1,.93,.84),size2=4)
    # lift lobby portals
    I_=CN.ring_pairs()[0];a_=math.radians(120);W_=np.c_[I_[:,0]*math.cos(a_)-I_[:,1]*math.sin(a_),I_[:,0]*math.sin(a_)+I_[:,1]*math.cos(a_)];W_=W_[(W_[:,1]>10)&(np.abs(W_[:,0])<26)];W_=W_[np.argsort(W_[:,0])];wy=lambda x:float(np.interp(x,W_[:,0],W_[:,1]))
    for x in (-12.6,-8.6,8.6,12.6):
        ro=math.atan2(wy(x+1.2)-wy(x-1.2),2.4);yy=wy(x)+.62;mb.box((x,yy+.45,1.75),(3.2,.25,3.5),'Shop_Brass',ro);mb.box((x,yy+.60,1.6),(2.5,.1,3.1),'Shop_Steel',ro);mb.box((x,yy+.66,1.6),(.03,.05,3.1),'Car_Trim',ro)
    A=life.assets()
    for x,y,r_ in ((-1.4,28.3,3.3),(1.3,28.2,2.9),(5.6,29.6,1.0),(-5.9,29.4,-1.2),(-6.7,29.9,-1.4),(3.4,35.6,.3),(13.0,29.6,2.0),(-2.6,35.2,2.6)):
        o=(A['man']+A['woman'])[rg.integers(9)].objects[0];n=bpy.data.objects.new('fig',o.data);n.location=(x,y,.06);n.rotation_euler=(0,0,r_);c.objects.link(n)
    mb.obj('Lobby_Fitout_Mesh',c);gl.obj('Lobby_Fitout_Glass',c)
    return inst(c,(0,0,0),math.radians(-30-90),1,coll('Interior_GrandLobby',coll('04_INTERIORS')),'GRAND_LOBBY')
def build(): coll('04_INTERIORS');suite();lobby()
E_=R.emis;_c=R._c
_defs.update({'Suite_Oak':lambda N,m:N.out(N.tex('herringbone_parquet',2.6,N.pos(),val=1.25,sat=.8,rough=(.08,.55))),'Suite_Plaster':_c((.70,.67,.62),.75),'Suite_Cove':E_(hexc('ffd6a3'),9),'Ring_Light':E_(hexc('ffe0b5'),22),'Lamp_Shade':lambda N,m:N.out(N.pbr((.8,.74,.64),.8,0,Emission_Color=(1,.72,.42,1),Emission_Strength=1.2)),'Fire':E_(hexc('ff7a24'),14),
 'Suite_Rug':lambda N,m:N.out(N.tex('poly_wool_herringbone',.7,N.obj(),tint=(.95,.90,.82),val=1.5,sat=.3)),'Lobby_Rug':lambda N,m:N.out(N.tex('poly_wool_herringbone',.8,N.obj(),tint=(.45,.50,.52),val=1.2)),
 'Glass_Amber':lambda N,m:N.out(N.pbr(hexc('e08a2c'),.05,0,Transmission_Weight=.75,IOR=1.45,Emission_Color=(1,.55,.18,1),Emission_Strength=.35)),'Glass_Clear':lambda N,m:N.out(N.pbr((.95,.97,1),.03,0,Transmission_Weight=.85,IOR=1.45,Emission_Color=(1,.9,.75,1),Emission_Strength=.12))})
def _fab(col,sc=900):
    def f(N,m):
        p=N.pos();h=N.math('ADD',N.noise(p,sc*.12,3,.7),N.math('MULTIPLY',N.noise(p,sc*.5,2),.5));N.out(N.pbr(N.mix(N.noise(p,sc*.10,2),tuple(c*.78 for c in col),col),.92,0,N.bump(h,.5,.006),Sheen_Weight=.35,Sheen_Roughness=.4))
    return f
_defs.update({'Boucle':_fab(hexc('e9e0d0')),'Lobby_Teal':_fab(hexc('3f6464')),'Pillow_Rust':_fab(hexc('a8623c')),'Pillow_Sand':_fab(hexc('c4a67c')),'Pillow_Teal':_fab(hexc('335a5e'))})
@mdef('Rail_Glass')
def _(N,m): N.out(coated_glass(N,(.96,.98,.97),(1,1,1),1.16,0.0))
@mdef('Sheer')
def _(N,m): N.out(N.n('ShaderNodeMixShader',{0:.62,1:N.n('ShaderNodeBsdfTransparent').outputs[0],2:N.n('ShaderNodeBsdfTranslucent',{'Color':(.85,.82,.77)}).outputs[0]}))
