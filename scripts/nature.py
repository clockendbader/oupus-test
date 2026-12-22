"""Date palms (modelled leaflet by leaflet) + scanned trees, shrubs and grass."""
from common import *
def rotv(v,ax,a):
    ax=ax/np.linalg.norm(ax);return v*math.cos(a)+np.cross(ax,v)*math.sin(a)+ax*(ax@v)*(1-math.cos(a))
def palm(name,h=10,seed=0,nf=46,nl=44,lod=1):
    rg=np.random.default_rng(seed);mb=MB();lean=rg.uniform(-.05,.05,2);rows=int(h*(13 if lod else 7));seg=22 if lod else 8
    z=np.linspace(0,h,rows);a=np.linspace(0,2*np.pi,seg,endpoint=False)
    r=.25-.06*(z/h)+.14*np.exp(-z*2.6)+.07*np.exp(-((z-h)/.7)**2)
    G=np.zeros((rows,seg,3))
    for i in range(rows):
        k=((np.arange(seg)+(i//2)%2)%2);rr=r[i]*(1+.17*k*(1-(i%2)*.75)-.03+rg.normal(0,.02,seg))
        G[i]=np.c_[rr*np.cos(a)+lean[0]*z[i]**1.5*.32,rr*np.sin(a)+lean[1]*z[i]**1.5*.32,np.full(seg,z[i])]
    mb.grid(G,'Palm_Trunk',False,closev=True,flip=True);top=G[-1].mean(0);LQ=[];DQ=[];RQ=[]
    for f in range(nf+(8 if lod else 3)):
        dead=f>=nf;t=f/nf;az=f*2.39996+rg.normal(0,.12);el=math.radians(84-104*min(t,1)**.85+rg.normal(0,5)) if not dead else math.radians(rg.uniform(-60,-38))
        Ln=(2.4+1.9*math.sin(math.pi*min(1,.25+t*.7)))*rg.uniform(.92,1.08)*(h/10)**.25*(.72 if dead else 1);n=nl;s=np.linspace(0,1,n+1);d=np.array([math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)])
        p=top+np.array([math.cos(az),math.sin(az),0])*.12+[0,0,-.25*min(t,1)-(.3 if dead else 0)];P=[p];D=[d];droop=.045*(1+.7*math.cos(el))*44/n
        for i in range(n): d=d+np.array([0,0,-droop*(.35+1.3*s[i])]);d=d/np.linalg.norm(d);p=p+d*Ln/n;P.append(p);D.append(d)
        P=np.array(P);D=np.array(D);side=np.cross(D,[0,0,1]);side/=np.linalg.norm(side,axis=1)[:,None]+1e-9;up=np.cross(side,D)
        w=.035*(1-s)+.006;RQ.append(np.stack([P[:-1]-side[:-1]*w[:-1,None],P[1:]-side[1:]*w[1:,None],P[1:]+side[1:]*w[1:,None],P[:-1]+side[:-1]*w[:-1,None]],1))
        i0=int(n*.13)
        for sg in (-1,1):
            i=np.arange(i0,n);u=s[i];ll=(.62*np.sin(np.pi*np.clip(u*.86+.14,0,1))**.6+.06)*rg.uniform(.85,1.12,len(i))*(.6 if dead else 1)
            va=rg.normal(.42,.14,len(i));dr=side[i]*sg*np.cos(va)[:,None]*.80+up[i]*np.sin(va)[:,None]*.8+D[i]*(.55+.5*u)[:,None];dr/=np.linalg.norm(dr,axis=1)[:,None]
            wd=(.021 if lod else .05)*D[i];b=P[i];m=b+dr*ll[:,None]*.55;e=b+dr*ll[:,None]+np.c_[0*u,0*u,-.16*ll*(1.2-np.sin(np.clip(el,0,1.5)))]
            tgt=DQ if dead or (t>.93 and rg.random()<.4) else LQ
            tgt.append(np.stack([b-wd*.6,m-wd,m+wd,b+wd*.6],1));tgt.append(np.stack([m-wd,e-wd*.12,e+wd*.12,m+wd],1))
    mb.quads(np.concatenate(RQ),'Palm_Rachis');mb.quads(np.concatenate(LQ),'Palm_Leaf')
    if DQ: mb.quads(np.concatenate(DQ),'Palm_Dry')
    if lod:
        for k in range(5):
            az=rg.uniform(0,6.28);c=top+np.array([math.cos(az)*.55,math.sin(az)*.55,-.95])
            for _ in range(60): q=c+rg.normal(0,1,3)*[.11,.11,.26];mb.box(q,(.035,.035,.05),'Palm_Dates')
    c=bpy.data.collections.new(name);o=mb.obj(name,None);c.objects.link(o);return c
@mdef('Palm_Trunk')
def _(N,m):
    p=N.obj();n=N.noise(N.mapping(p,(1,1,.22)),46,4,.65);g=N.noise(p,3,2);c=N.mix(.35,N.ramp(n,[(.30,hexc('3d3025')),(.52,hexc('7d6850')),(.78,hexc('a8947b'))]),N.mix(g,hexc('5a4836'),hexc('b3a088')));N.out(N.pbr(c,.92,0,N.bump(n,.6,.02)))
def leaf(c0,c1,tr):
    def f(N,m):
        r=N.n('ShaderNodeNewGeometry').outputs['Random Per Island'];oi=N.n('ShaderNodeObjectInfo').outputs['Random'];c=N.mix(r,hexc(c0),hexc(c1));c=N.n('ShaderNodeHueSaturation',{'Color':c,'Value':N.math('MULTIPLY_ADD',oi,.35,.82),'Hue':N.math('MULTIPLY_ADD',oi,.02,.49)}).outputs[0]
        a=N.pbr(c,.42);b=N.n('ShaderNodeBsdfTranslucent',{'Color':N.mix(.5,c,hexc(tr))});N.out(N.n('ShaderNodeMixShader',{0:.28,1:a.outputs[0],2:b.outputs[0]}))
    return f
from common import _defs
_defs['Palm_Leaf']=leaf('4d6135','7d8f56','a9b85a');_defs['Palm_Dry']=leaf('8f7650','b89f72','c9a766')
@mdef('Palm_Rachis')
def _(N,m): N.out(N.pbr(hexc('8d9560'),.5))
@mdef('Palm_Dates')
def _(N,m): N.out(N.pbr(hexc('a5521c'),.35))
A={}
def pickname(s): 
    f=lambda o:o.name.split('.')[0]==s;f.__name__=s;return f
def single(model,obj,extra=()):
    """one object from a library blend, recentred at origin with its base on z=0"""
    key='AST_'+obj
    if key in bpy.data.collections: return bpy.data.collections[key]
    want=(obj,)+tuple(extra)
    with bpy.data.libraries.load(os.path.join(LIB,'models',model,model+'.blend')) as (a,b): b.objects=[o for o in a.objects if o in want]
    c=bpy.data.collections.new(key);main=[o for o in b.objects if o and o.name.split('.')[0]==obj][0];off=main.location.copy()
    for o in b.objects:
        if o: o.location=o.location-off if o is not main else (0,0,0);c.objects.link(o);o.hide_render=False;o.hide_viewport=False
    return c
def assets():
    if A: return A
    A['palm']=[palm('Palm_%d'%i,h,i) for i,h in enumerate((8.5,10.5,12.5,9.5))];A['palm_lo']=[palm('PalmLow_%d'%i,h,i+9,24,16,0) for i,h in enumerate((9,11))]
    A['tree']=[single('island_tree_01','island_tree_01_LOD1'),single('tree_small_02','tree_small_02_LOD1',('tree_small_02_trunk',))]
    A['shrub']=[single('shrub_02','shrub_02_%s_LOD1'%k) for k in 'abcd'];A['small']=[single('shrub_04','shrub_04_%s_LOD2'%k) for k in 'abcd']+[single('fern_02','fern_02_b'),single('fern_02','fern_02_c')]
    return A
def scatter(kind,pts,col,smin=.85,smax=1.15,z=None,seed=0):
    rg=np.random.default_rng(seed);S=assets()[kind]
    for p in pts:
        q=(p[0],p[1],p[2] if len(p)>2 else z);inst(S[rg.integers(len(S))],q,rg.uniform(0,6.28),rg.uniform(smin,smax),col)
