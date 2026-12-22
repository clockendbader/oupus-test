"""Scale figures, vehicles, boats, street furniture."""
from common import *
from common import _defs
def person(name,kind='thobe',seed=0,walk=True):
    rg=np.random.default_rng(seed);mb=MB();n=36;a=np.linspace(0,2*np.pi,n,endpoint=False);cs,sn=np.cos(a),np.sin(a)
    female=kind=='abaya';cloth={'thobe':'Cloth_White' if seed%3 else 'Cloth_Cream','abaya':'Cloth_Black','bisht':'Cloth_Brown'}[kind];H=1.0 if not female else .94
    st=.5 if walk else 0
    # robe sections: z, halfwidth x, half depth y, y offset, fold amplitude
    S=[(.05,.27,.21,.03,.030),(.10,.265,.205,.03,.028),(.3,.245,.18,.025,.022),(.6,.215,.155,.012,.014),(.85,.195,.14,0,.007),(1.0,.19,.135,0,.004),(1.18,.205,.14,0,.002),(1.32,.215,.135,-.005,.001),(1.41,.195,.115,-.008,0),(1.47,.12,.085,-.005,0),(1.50,.062,.06,0,0)]
    if female: S=[(z,w*1.06,d*1.12,y,f*1.3) for z,w,d,y,f in S]
    G=[]
    for z,w,d,y,f in S:
        fo=1+f/w*(np.sin(7*a+seed)+.6*np.sin(11*a+2*seed));y2=y+st*.14*np.exp(-z*2.4)*np.sin(a)*0
        G.append(np.c_[w*cs*fo+(st*.05*np.exp(-z*2)*np.sign(cs)*0),(d+st*.10*math.exp(-z*1.8))*sn*fo+y2,np.full(n,z*H)])
    mb.grid(np.array(G),cloth,closev=True,flip=True)
    # arms
    for s in (-1,1):
        sw=.22*s*(1 if walk else .2);A=[(.10*s,-.005,1.405),(.175*s,-.003,1.385),(.255*s,.02+sw*.15,1.24),(.29*s,.0+sw*.5,1.05),(.28*s,-.06+sw*1.0,.84)]
        A=np.array(A);t=np.linspace(0,1,13);P=np.stack([np.interp(t,np.linspace(0,1,5),A[:,j]) for j in range(3)],1);P[:,2]*=H;r=np.interp(t,[0,.25,.45,1],[.03,.062,.058,.064 if female else .046]);mb.tube(P,r,cloth,10)
        h=P[-1];mb.lathe([(0.001,-.09),(.03,-.07),(.036,-.02),(.028,.03),(.001,.05)],'Skin',h,8)
    hz=1.62*H
    mb.lathe([(.05,-.16),(.052,-.1),(.06,-.095)],'Skin',(0,0,hz),12)
    hd=[(0.001,-.100),(.028,-.097),(.047,-.075),(.060,-.03),(.066,.02),(.064,.07),(.045,.105),(.001,.12)];mb.lathe(hd,'Skin',(0,-.014,hz),20,1,1.24)
    mb.lathe([(.001,-.018),(.010,-.012),(.007,.012),(.001,.022)],'Skin',(0,-.094,hz-.004),8,1,1.3)
    for e in (-.024,.024): mb.lathe([(.001,-.005),(.012,0),(.001,.005)],'Hair',(e,-.081,hz+.022),8,1,.8);mb.lathe([(.001,-.003),(.015,0),(.001,.003)],'Hair',(e,-.080,hz+.037),8,1,.8)
    if not female:
        fa=np.radians(np.linspace(180,360,18));BB=[]
        for zz,rr in ((-.040,.0615),(-.065,.0545),(-.088,.040),(-.101,.022)): BB.append(np.c_[(rr+.0035)*np.cos(fa),(rr+.0035)*1.24*np.sin(fa)-.014,np.full(18,hz+zz)])
        mb.grid(np.array(BB),'Hair',flip=False)
    # head cover: open at the face (-y)
    m=26;fa=np.radians(np.linspace(-90+52,270-52,m));C=[]
    if female: prof=[(1.27,.20,.15),(1.36,.185,.135),(1.45,.13,.115),(1.53,.098,.108),(1.62,.094,.112),(1.69,.088,.106),(1.735,.062,.08),(1.755,.003,.003)]
    else: prof=[(1.10 if seed%2 else 1.2,.20,.17),(1.28,.205,.165),(1.40,.19,.15),(1.50,.135,.135),(1.60,.098,.118),(1.68,.092,.11),(1.735,.068,.085),(1.76,.003,.003)]
    gm='Cloth_Black' if female else ('Cloth_Shemagh' if seed%2 else 'Cloth_White')
    for i,(z,w,d) in enumerate(prof):
        f=1+(.05*np.sin(6*fa+seed) if z<1.5 else 0);C.append(np.c_[w*np.cos(fa)*f,d*np.sin(fa)*f-.004,np.full(m,z*H)+(.0 if i else -.10*np.abs(np.sin(fa*1.0))*(0 if female else 1))])
    mb.grid(np.array(C),gm,flip=True)
    if not female:
        t=np.linspace(0,2*np.pi,24,endpoint=False)
        for dz in (0,.018): mb.tube(np.c_[.091*np.cos(t),.110*np.sin(t)-.004,np.full(24,(1.695+dz)*H)-.012*np.sin(t)],.0105,'Cloth_Black',6,True)
    for s in (-1,1): y=-.05-s*(.13 if walk else 0);mb.lathe([(.001,0),(.045,0),(.045,.03),(.03,.06),(.001,.07)],'Leather_Dark',(s*.085,y,0),10,1,2.4)
    c=bpy.data.collections.new(name);c.objects.link(mb.obj(name,None));return c
@mdef('Skin')
def _(N,m): N.out(N.pbr(hexc('a87452'),.5,0,Subsurface_Weight=.05))
@mdef('Cloth_White')
def _(N,m): N.out(N.pbr((.80,.80,.78),.75,0,N.bump(N.noise(N.obj(),14,2),.25,.01)))
@mdef('Cloth_Cream')
def _(N,m): N.out(N.pbr((.66,.60,.50),.75))
@mdef('Cloth_Black')
def _(N,m): N.out(N.pbr((.012,.012,.014),.6,0,Sheen_Weight=.2))
@mdef('Cloth_Brown')
def _(N,m): N.out(N.pbr((.10,.055,.03),.7))
@mdef('Cloth_Shemagh')
def _(N,m):
    k=N.n('ShaderNodeTexChecker',{'Vector':N.obj(),'Scale':62,'Color1':(.45,.02,.02,1),'Color2':(.82,.80,.78,1)}).outputs[0];N.out(N.pbr(k,.8))
@mdef('Leather_Dark')
def _(N,m): N.out(N.pbr((.03,.02,.015),.4))
# ------------------------------------------------------------------ vehicles
def carbody(name,paint,suv=False):
    mb=MB();L=4.75 if not suv else 4.9;W=.93 if not suv else .98;H=1.44 if not suv else 1.82
    xs=np.array([-1,-.975,-.93,-.80,-.62,-.47,-.30,-.10,.14,.34,.50,.66,.82,.93,.975,1.])*L/2
    belt=np.array([.50,.66,.74,.80,.86,.90,.92,.93,.93,.94,.96,.97,.95,.88,.78,.55])*(1.0 if not suv else 1.14);
    roof=np.array([0,0,0,0,.02,.22,.40,.50,.52,.47,.30,.08,.0,0,0,0.])*(1 if not suv else 1.0)
    if suv: roof=np.array([0,0,0,0,.05,.40,.60,.66,.67,.665,.65,.60,.45,.05,0,0])
    wid=np.array([.70,.84,.92,.97,.99,1,1,1,1,1,1,.99,.97,.93,.86,.72])*W;low=np.array([.30,.24,.21,.19,.18,.18,.18,.18,.18,.18,.18,.18,.19,.22,.26,.34])*(1 if not suv else 1.35)
    G=[]
    for x,b,w,l in zip(xs,belt,wid,low): G.append([(x,-w*.90,l),(x,-w*.985,l+.10),(x,-w,b*.62),(x,-w*.985,b*.86),(x,-w*.93,b),(x,-w*.55,b+.03),(x,0,b+.04),(x,w*.55,b+.03),(x,w*.93,b),(x,w*.985,b*.86),(x,w,b*.62),(x,w*.985,l+.10),(x,w*.90,l)])
    G=np.array(G);mb.grid(G,paint,flip=True);mb.poly(G[0][::-1],paint);mb.poly(G[-1],paint)
    ix=np.where(roof>.01)[0];i0,i1=ix[0]-1,ix[-1]+1;C=[]
    for i in range(i0,i1+1):
        r=roof[i];w=wid[i];b=belt[i];t=1-.26*min(1,r/.5);C.append([(xs[i],-w*.90,b),(xs[i],-w*(.90*t+.02),b+r*.86+.01),(xs[i],-w*.62*t,b+r+.02),(xs[i],0,b+r+.045),(xs[i],w*.62*t,b+r+.02),(xs[i],w*(.90*t+.02),b+r*.86+.01),(xs[i],w*.90,b)])
    C=np.array(C);mb.grid(C[:,:2],'Car_Glass',flip=True);mb.grid(C[:,-2:],'Car_Glass',flip=True);k=4 if suv else 3
    mb.grid(C[:k,1:6],'Car_Glass',flip=True);mb.grid(C[k-1:-2 if not suv else -2,1:6],paint,flip=True);mb.grid(C[-3 if not suv else -3:,1:6],'Car_Glass',flip=True)
    for i in range(k-1,len(C)-2,2):
        for s in (1,-2): mb.tube([C[i][s],C[i][0 if s==1 else -1]],.03,'Car_Trim',5)
    wr=.335 if not suv else .39
    for x in (-L*.315,L*.30):
        for s in (-1,1):
            y=s*(W-.10);t=np.linspace(0,2*np.pi,28,endpoint=False)
            def ringp(r,yy): return np.c_[x+r*np.cos(t),np.full(28,yy),wr+r*np.sin(t)]
            mb.grid(np.array([ringp(wr*.62,y+s*.09),ringp(wr*.93,y+s*.115),ringp(wr,y+s*.08),ringp(wr,y-s*.10)]),'Car_Tyre',closev=True,flip=s<0)
            mb.grid(np.array([ringp(wr*.08,y+s*.07),ringp(wr*.60,y+s*.06),ringp(wr*.63,y+s*.09)]),'Car_Trim',closev=True,flip=s<0)
            for q in range(5): an=q*1.2566;mb.tube([(x+.05*math.cos(an),y+s*.10,wr+.05*math.sin(an)),(x+wr*.6*math.cos(an),y+s*.085,wr+wr*.6*math.sin(an))],.028,'Car_Rim',5)
            mb.grid(np.array([ringp(wr*1.16,y+s*.108),ringp(wr*1.0,y+s*.106)]),'Car_Trim',closev=True,flip=s<0)
    for s in (-1,1):
        mb.box((-L/2*.945,s*W*.66,belt[2]*.86),(.16,.42,.09),'Car_HeadLight',s*.35);mb.box((L/2*.955,s*W*.62,belt[-3]*.84),(.12,.46,.10),'Car_TailLight',-s*.3);mb.box((-L*.17,s*(W+.09),belt[5]+.08),(.12,.18,.12),paint)
    mb.box((-L/2*.985,0,.48),(.06,1.0,.17),'Car_Trim');c=bpy.data.collections.new(name);c.objects.link(mb.obj(name,None));return c
_defs['Car_Glass']=lambda N,m:N.out(coated_glass(N,refl=(1,1,1),ior=1.7,rough=0,opaque=(.008,.01,.012)))
_defs['Car_Trim']=lambda N,m:N.out(N.pbr((.01,.01,.011),.35))
_defs['Car_Tyre']=lambda N,m:N.out(N.pbr((.012,.012,.012),.8))
_defs['Car_Rim']=lambda N,m:N.out(N.pbr((.55,.56,.58),.2,1))
_defs['Car_HeadLight']=lambda N,m:N.out(N.pbr((.8,.85,.9),.08,0,Emission_Color=(1,.95,.85,1),Emission_Strength=N.n('ShaderNodeValue',name='HEADLIGHT').outputs[0]))
_defs['Car_TailLight']=lambda N,m:N.out(N.pbr((.35,.01,.01),.12,0,Emission_Color=(1,.03,.01,1),Emission_Strength=N.n('ShaderNodeValue',name='TAILLIGHT').outputs[0]))
for k,c in dict(White=(.72,.73,.73),Black=(.006,.006,.008),Silver=(.42,.44,.46),Pearl=(.60,.56,.48),Red=(.32,.008,.008),Blue=(.012,.045,.14),Grey=(.09,.095,.10)).items():
    _defs['Paint_'+k]=(lambda c:lambda N,m:N.out(N.pbr(c,.28,.0 if c[0]>.3 else .3,None,Coat_Weight=1.0,Coat_Roughness=.02)))(c)
def boat(name,yacht=False):
    mb=MB();L,W,D=(9.5,1.25,1.0) if not yacht else (17,2.3,2.2);u=np.linspace(0,1,24);G=[]
    for t in u:
        w=W*(np.sin(np.pi*np.clip(t*.80+.20,0,1))**.7 if yacht else np.sin(np.pi*np.clip(t*.88+.07,0,1))**.65)+.02;sh=D*(1+.9*(2*t-1)**4+(.35*(1-t)**3 if yacht else .3*(2*t-1)**2));x=(t-.5)*L
        G.append([(x,-w,sh),(x,-w*.90,sh*.45),(x,-w*.45,-.1),(x,0,-.32),(x,w*.45,-.1),(x,w*.90,sh*.45),(x,w,sh)])
    G=np.array(G);mb.grid(G,'Boat_White' if yacht else 'Boat_Wood',flip=True);dk=G[:,[0,-1]].copy();dk[:,:,2]-=.22;mb.grid(dk,'Deck_Timber',False,flip=False)
    for s in (0,-1): mb.tube(G[:,s],.05,'Boat_White' if yacht else 'Boat_Red',5)
    if yacht:
        for z,l0,l1,w,h in ((2.1,-5.2,4.6,1.7,1.25),(3.35,-2.6,3.4,1.35,1.0)):
            mb.prism([(l0,-w*.35),(l0+2.4,-w),(l1,-w),(l1,w),(l0+2.4,w),(l0,w*.35)],z,z+h,'Car_Glass',None);mb.prism([(l0-.5,-w*.5),(l0+2.2,-w-.2),(l1+1.4,-w-.2),(l1+1.4,w+.2),(l0+2.2,w+.2),(l0-.5,w*.5)],z+h,z+h+.14,'Boat_White','Boat_White','Boat_White')
        mb.tube([(1,0,4.4),(1.3,0,6.2)],.05,'Boat_White',6)
    else:
        for x in (-1.8,2.6):
            for y in (-.95,.95): mb.tube([(x,y,.8),(x,y,2.75)],.035,'Boat_Wood',6)
        c=np.array([[(x,y,2.75+.22*(1-(y/1.1)**2)) for y in np.linspace(-1.1,1.1,7)] for x in np.linspace(-2.2,3.,5)]);mb.grid(c,'Cloth_Cream');mb.grid(c-[0,0,.03],'Cloth_Cream',flip=True)
        for y in (-.75,.75): mb.box((.4,y,1.05),(3.8,.45,.3),'Boat_Red')
    c=bpy.data.collections.new(name);c.objects.link(mb.obj(name,None));return c
_defs['Boat_White']=lambda N,m:N.out(N.pbr((.80,.80,.78),.18,0,Coat_Weight=.5))
_defs['Boat_Red']=lambda N,m:N.out(N.pbr((.32,.03,.02),.6))
_defs['Boat_Wood']=lambda N,m:N.out(N.tex('walnut_veneer',1.5,N.obj(),val=.8))
# --------------------------------------------------------------- furniture
def lamp(name,h=5.5):
    mb=MB();mb.lathe([(.16,0),(.16,.05),(.07,.12),(.05,h)],'Bronze',seg=12);mb.lathe([(.05,h),(.30,h+.02),(.30,h+.09),(.05,h+.16),(.001,h+.17)],'Bronze',seg=16);a=np.linspace(0,-2*np.pi,16,endpoint=False);mb.poly(np.c_[.27*np.cos(a),.27*np.sin(a),np.full(16,h+.012)],'Light_Lamp')
    mb.lathe([(.075,h-1.3),(.075,h-.05)],'Light_Lamp',seg=10);c=bpy.data.collections.new(name);c.objects.link(mb.obj(name,None));return c
def bench(name):
    mb=MB();mb.box((0,0,.2),(2.4,.55,.4),'PodiumStone')
    for i in range(6): mb.box((0,-.24+i*.096,.43),(2.5,.08,.05),'Deck_Timber')
    c=bpy.data.collections.new(name);c.objects.link(mb.obj(name,None));return c
def umbrella(name,col='Cloth_Cream'):
    mb=MB();mb.lathe([(.28,0),(.28,.06),(.03,.08),(.028,2.7)],'Bronze',seg=12);n=8;a=np.linspace(0,2*np.pi,n,endpoint=False)+.39
    G=np.array([np.c_[r*np.cos(a),r*np.sin(a),np.full(n,z)] for r,z in ((1.65,2.12),(1.65,2.30),(.9,2.55),(.04,2.82))]);mb.grid(G,col,False,closev=True,flip=True);G2=G[1:]-[0,0,.02];mb.grid(G2,col,False,closev=True)
    c=bpy.data.collections.new(name);c.objects.link(mb.obj(name,None));return c
def planter(name,L=3.,W=1.,H=.6):
    mb=MB();mb.prism([(-L/2,-W/2),(L/2,-W/2),(L/2,W/2),(-L/2,W/2)],0,H,'PodiumStone');q=[(-L/2,-W/2),(L/2,-W/2),(L/2,W/2),(-L/2,W/2)]
    I=[(x*(1-.16/L),y*(1-.16/W)) for x,y in q]
    for i in range(4): j=(i+1)%4;mb.quads([[(*q[i],H),(*q[j],H),(*I[j],H),(*I[i],H)]],'PodiumStone')
    mb.poly([(*p,H-.05) for p in I],'Soil');c=bpy.data.collections.new(name);c.objects.link(mb.obj(name,None));return c
_defs['Road_Lamp']=lambda N,m:N.out(N.pbr((.7,.7,.7),.4,0,Emission_Color=hexc('ffcf94')+(1,),Emission_Strength=N.math('MULTIPLY',N.n('ShaderNodeValue',name='LAMP').outputs[0],9.0)))
_defs['Light_Lamp']=lambda N,m:N.out(N.n('ShaderNodeEmission',{'Color':hexc('ffd9a8'),'Strength':N.n('ShaderNodeValue',name='LAMP').outputs[0]}))
P={}
def assets():
    if P: return P
    P['man']=[person('Fig_Man_%d'%i,'thobe',i,i%3!=2) for i in range(1,6)]+[person('Fig_Bisht','bisht',7,False)];P['woman']=[person('Fig_Woman_%d'%i,'abaya',i,i%2==0) for i in range(3)]
    P['car']=[carbody('Car_%s_%d'%(c,s),'Paint_'+c,s) for c,s in (('White',0),('White',1),('Black',1),('Silver',0),('Grey',0),('Pearl',1),('Red',0),('Blue',0),('White',1),('Black',0))]
    P['dhow']=[boat('Boat_Dhow')];P['yacht']=[boat('Boat_Yacht',True)];P['lamp']=[lamp('Prop_Lamp')];P['bench']=[bench('Prop_Bench')];P['umb']=[umbrella('Prop_Umbrella'),umbrella('Prop_Umbrella_T','Cloth_Terracotta')];P['planter']=[planter('Prop_Planter')]
    return P
_defs['Cloth_Terracotta']=lambda N,m:N.out(N.pbr(hexc('a4553a'),.8))
_defs['Hair']=lambda N,m:N.out(N.pbr((.010,.007,.005),.7))
def hero_cars():
    """Khronos CarConcept (CC-BY 4.0) joined into one mesh, repainted per colour"""
    if 'hero' in P: return P['hero']
    bpy.ops.import_scene.gltf(filepath=LIB+'/models/CarConcept/CarConcept.glb');ob=[o for o in bpy.context.selected_objects];ms=[o for o in ob if o.type=='MESH']
    dg=bpy.context.evaluated_depsgraph_get()
    for o in ms: o.data=o.data.copy() if o.data.users>1 else o.data;o.data.transform(o.matrix_world)
    for o in ob: o.parent=None
    for o in ms: o.matrix_world=Matrix.Identity(4)
    with bpy.context.temp_override(active_object=ms[0],selected_editable_objects=ms,object=ms[0]): bpy.ops.object.join()
    b=ms[0];z=min(v.co.z for v in b.data.vertices);b.data.transform(Matrix.Translation((0,0,-z)));L=[]
    for o in ob:
        try:
            if o!=b: bpy.data.objects.remove(o)
        except ReferenceError: pass
    b.users_collection[0].objects.unlink(b)
    for k in ('Red','Pearl','White','Silver','Blue','Black'):
        me=b.data.copy()
        for i,mt in enumerate(me.materials):
            if mt.name.startswith('Paint 1') or mt.name.startswith('Paint 2'): me.materials[i]=M('Paint_'+k)
        c=bpy.data.collections.new('HeroCar_'+k);c.objects.link(bpy.data.objects.new('HeroCar_'+k,me));L.append(c)
    P['hero']=L;return L
