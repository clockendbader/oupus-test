"""Business precincts (modelled facades) and the wider Jeddah Economic City context."""
from common import *
from common import _defs
import site_ as SI
rng=np.random.default_rng(21)
def poly_rect(c,w,d,rot=0):
    r=math.radians(rot);R=np.array([[math.cos(r),-math.sin(r)],[math.sin(r),math.cos(r)]]);return np.array([[-w/2,-d/2],[w/2,-d/2],[w/2,d/2],[-w/2,d/2]])@R.T+c
def poly_lens(c,L,w,rot=0,n=26):
    u=np.linspace(-1,1,n);r=math.radians(rot);R=np.array([[math.cos(r),-math.sin(r)],[math.sin(r),math.cos(r)]])
    a=np.c_[u*L/2,-w/2*(1-np.abs(u)**2.1)-.8];b=np.c_[u[::-1]*L/2,w/2*(1-np.abs(u[::-1])**2.1)+.8];return np.vstack([a,b])@R.T+c
def poly_quarter(c,r_,rot=0,n=18):
    t=np.radians(np.linspace(0,90,n));r=math.radians(rot);R=np.array([[math.cos(r),-math.sin(r)],[math.sin(r),math.cos(r)]]);return (np.vstack([[0,0],np.c_[np.cos(t),np.sin(t)]*r_])-[r_*.42]*2)@R.T+c
def poly_round(c,w,d,rad,rot=0,n=8):
    P=[];r=math.radians(rot);R=np.array([[math.cos(r),-math.sin(r)],[math.sin(r),math.cos(r)]])
    for sx,sy,a in ((1,-1,-90),(1,1,0),(-1,1,90),(-1,-1,180)):
        t=np.radians(np.linspace(a,a+90,n));P.append(np.c_[sx*(w/2-rad)+rad*np.cos(t),sy*(d/2-rad)+rad*np.sin(t)])
    return np.vstack(P)@R.T+c
def ccw(P):
    a=np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]);return P if a>0 else P[::-1]
def offset(P,d):
    n=len(P);e=np.roll(P,-1,0)-P;e/=np.linalg.norm(e,axis=1)[:,None]+1e-9;nn=np.c_[e[:,1],-e[:,0]];a=np.roll(nn,1,0)+nn;a/=(np.linalg.norm(a,axis=1)**2/2)[:,None]+1e-9
    return P+a*d
PAL={'stone':('Bldg_Limestone','Bldg_GlassBronze'),'white':('Bldg_White','Bldg_GlassBlue'),'glass':('Bldg_Alu','Bldg_GlassBlue'),'bronze':('Bldg_Bronze','Bldg_GlassGrey'),'sand':('Bldg_Sandstone','Bldg_GlassBronze')}
def building(name,P,floors,style,pal,col,z0=SI.CITY,fh=4.0,gh=6.0,mod=1.5):
    P=ccw(np.asarray(P,float));wall,glass=PAL[pal];mb=MB();H=gh+floors*fh;zt=z0+H
    core=P.mean(0)+(P-P.mean(0))*.42
    mb.prism(core,z0,zt+3.2,'Tower_CoreWall','Bldg_Roof')
    IN=offset(P,-.35)
    for f in range(floors+1):
        z=z0+gh+f*fh;mb.prism(IN,z-.4,z,wall if style!='glass' else 'Tower_Slab','Bldg_Roof' if f==floors else 'Tower_Slab','Tower_Ceiling')
    # ground floor arcade
    g=offset(P,-3.2);L=np.roll(g,-1,0)
    for p,q in zip(g,L):
        ln=np.linalg.norm(q-p);k=max(1,round(ln/3))
        for i in range(k):
            a,b=p+(q-p)*i/k,p+(q-p)*(i+1)/k;mb.quads([[[*a,z0+.1],[*b,z0+.1],[*b,z0+gh-.9],[*a,z0+gh-.9]]],'Shop_Glass');t=(b-a)/np.linalg.norm(b-a);inn=np.array([-t[1],t[0]])
            mb.box((*a,z0+gh/2),(.1,.16,gh),'Bronze',math.atan2(t[1],t[0]))
            m=(a+b)/2+inn*3.2;mb.box((*m,z0+2.2),(np.linalg.norm(b-a)*.92,.2,3.4),'Shopfront_Glow',math.atan2(t[1],t[0]))
    mb.prism(offset(P,.25),z0+gh-.9,z0+gh+.05,wall,wall,'Tower_WhiteSoffit')
    e=np.roll(P,-1,0)-P;acc=0
    for p,d in zip(P,e):
        ln=np.linalg.norm(d)
        if ln<.05: continue
        t=d/ln;o=np.array([t[1],-t[0]]);rot=math.atan2(t[1],t[0]);k=max(1,round(ln/(mod*(2 if style in('punched','balcony') else 1))));m=ln/k
        for i in range(k):  # columns every module
            if ln>2.4 and (i%(4 if style!='punched' else 2)==0): mb.box((*(p+t*i*m-o*.6),z0+gh/2),(.9,.9,gh),wall,rot)
        S=np.arange(k);A=p+np.outer(S*m,t);B=A+t*m
        def panel(dep,za,zb,ins,mat):
            a,b=A+t*ins-o*dep,B-t*ins-o*dep;Q=[]
            for f in range(floors):
                z=z0+gh+f*fh;Q.append(np.stack([np.c_[a,np.full(k,z+za)],np.c_[b,np.full(k,z+za)],np.c_[b,np.full(k,z+zb)],np.c_[a,np.full(k,z+zb)]],1))
            mb.quads(np.concatenate(Q),mat)
        def ledge(za,zb,dep,mat): # full width band with returns
            for f in range(floors):
                z=z0+gh+f*fh;mb.box((*(p+t*ln/2+o*(dep/2-.05)),z+(za+zb)/2),(ln+.02+dep*.0,dep+.1,zb-za),mat,rot)
        if style=='glass':
            panel(.05,.9,fh-.05,.04,glass);panel(.05,.05,.86,.04,'Tower_SpandrelGlass')
            for i in range(k): mb.box((*(p+t*i*m+o*.09),z0+gh+floors*fh/2),(.06,.22,floors*fh),wall,rot)
            for f in range(floors): mb.box((*(p+t*ln/2),z0+gh+f*fh+.88),(ln,.08,.07),wall,rot)
        elif style=='fins':
            panel(.45,.7,fh,.0,glass);ledge(0,.7,.02,wall)
            for i in range(k): mb.box((*(p+t*(i+.5)*m+o*.18),z0+gh+floors*fh/2),(.28,1.1,floors*fh),wall,rot)
        elif style=='punched':
            panel(.55,.8,fh-.7,m*.17,glass);w_=m*.17
            for f in range(floors):
                z=z0+gh+f*fh;mb.box((*(p+t*ln/2-o*.3),z+.05),(ln,.6,1.5),wall,rot)
            for i in range(k+1): mb.box((*(p+t*min(max(i*m,w_/2),ln-w_/2)-o*.3),z0+gh+floors*fh/2),(w_*2,.6,floors*fh),wall,rot)
            c_=A+t*m/2
            for f in range(floors):
                if f%2==0:
                    for i in range(k):
                        mb.box((*(c_[i]-o*.12),z0+gh+f*fh+2.1),(.07,.12,2.5),'Bronze',rot)
        elif style=='bands':
            panel(.5,1.0,fh,.02,glass);ledge(0,1.0,.55,wall)
            for i in range(k): mb.box((*(p+t*i*m-o*.42),z0+gh+floors*fh/2),(.06,.1,floors*fh),'Bldg_Alu',rot)
        elif style=='balcony':
            panel(1.5,.1,fh-.4,.03,glass);ledge(-.25,.12,1.0,wall)
            for f in range(floors):
                z=z0+gh+f*fh;mb.box((*(p+t*ln/2+o*.9),z+.65),(ln,.03,1.05),'Clear_Glass',rot);mb.box((*(p+t*ln/2+o*.9),z+1.2),(ln,.07,.05),'Tower_Frame',rot)
            for i in range(0,k,3):
                mb.box((*(p+t*i*m-o*.2),z0+gh+floors*fh/2),(.3,2.2,floors*fh),wall,rot)
        elif style=='mashrabiya':
            panel(.8,.1,fh-.2,.02,glass);ledge(-.2,.15,.25,wall);D=[]
            for f in range(floors):
                z=z0+gh+f*fh
                for i in range(k):
                    if rng.random()<.22: continue
                    a=p+t*i*m+o*.12;c=a+t*m/2
                    for u0,v0,u1,v1 in ((0,.15,.5,1.95),(.5,1.95,1,.15),(0,3.75,.5,1.95),(.5,1.95,1,3.75),(0,1.95,.5,3.75),(.5,3.75,1,1.95),(0,1.95,.5,.15),(.5,.15,1,1.95)):
                        q0,q1=np.r_[a+t*m*u0,z+v0],np.r_[a+t*m*u1,z+v1];dv=q1-q0;dv/=np.linalg.norm(dv);nn=np.cross(dv,np.r_[o,0])*.055;D.append([q0-nn,q1-nn,q1+nn,q0+nn])
            if D: mb.quads(D,wall)
    # lights, parapet, plant
    li=MB();mn,mx=P.min(0),P.max(0)
    for f in range(floors):
        for _ in range(max(6,int(len(P)*.0+np.prod(mx-mn)/85))):
            q=rng.uniform(mn,mx)
            if SI.in_poly(q,IN) and not SI.in_poly(q,core) and rng.random()<.6:
                z=z0+gh+(f+1)*fh-.46;s=rng.choice([.6,1.2]);l_=rng.choice([1.2,2.4]);li.quads([[[q[0]-l_,q[1]-s,z],[q[0]-l_,q[1]+s,z],[q[0]+l_,q[1]+s,z],[q[0]+l_,q[1]-s,z]]],'Tower_RoomLight')
    O=offset(P,.05);mb.prism(O,zt-.05,zt+1.3,wall);mb.prism(offset(P,-.4)[::-1],zt,zt+1.3,wall)
    a,b=offset(P,.05),offset(P,-.4);mb.quads(np.stack([np.c_[a,np.full(len(a),zt+1.3)],np.c_[np.roll(a,-1,0),np.full(len(a),zt+1.3)],np.c_[np.roll(b,-1,0),np.full(len(a),zt+1.3)],np.c_[b,np.full(len(a),zt+1.3)]],1),wall)
    for _ in range(7):
        q=P.mean(0)+(P[rng.integers(len(P))]-P.mean(0))*rng.uniform(.5,.72);mb.box((*q,zt+.9),(rng.uniform(2,4),rng.uniform(2,3),1.8),'Bldg_Alu',rng.uniform(0,3))
    mb.obj(name,col);li.obj(name+'_Lights',col)
PRECINCT=[ # name, polygon, floors, style, palette   (positions traced from the published site plan)
 ('North_Lens_Tower',poly_lens((-217,-3),62,24,58),26,'fins','white'),
 ('North_Waterfront_A',poly_rect((-281,69),30,30,-30),17,'mashrabiya','sand'),
 ('North_Waterfront_B',poly_rect((-339,146),30,30,-38),14,'punched','stone'),
 ('North_Quarter_Tower',poly_quarter((-392,232),40,130),30,'glass','glass'),
 ('North_Office_C',poly_rect((-256,262),50,30,36),20,'bands','white'),
 ('North_Office_D',poly_rect((-263,137),40,28,-46),13,'fins','bronze'),
 ('South_Lens_Tower',poly_lens((215,-26),60,23,112),24,'fins','stone'),
 ('South_Office_A',poly_round((286,-28),32,32,5,8),15,'balcony','white'),
 ('South_Quarter_Tower',poly_quarter((366,-34),40,185),21,'glass','glass'),
 ('South_Office_B',poly_rect((306,152),28,42,18),24,'mashrabiya','white'),
 ('South_Office_C',poly_rect((250,84),26,44,24),17,'bands','sand'),
 ('South_Hotel',poly_round((240,240),58,24,11,-52),12,'balcony','stone')]
def far_city(col):
    mats=['City_A','City_B','City_C','City_D'];n=0;blds=[]
    rd=[np.asarray(p[0])[:,:2] for p in SI.ROADS];RD=np.vstack([SI.resample(p,12) for p in rd])
    rg=np.random.default_rng(5);mb={};pad=MB();TREES=[]
    clusters=[(np.array([math.cos(math.radians(a))*r,math.sin(math.radians(a))*r]),h) for a,r,h in ((38,900,95),(118,1150,80),(-32,1000,70),(152,1500,85),(76,2100,60),(8,1900,60),(-75,1900,75))]
    r=478.
    while r<9000:
        st=74 if r<1500 else 96 if r<3600 else 170;nc=int(2*np.pi*r/(st*1.25));da=2*np.pi/nc;off=rg.random()*da
        for q in range(nc):
            a=q*da+off;p=np.array([r*math.cos(a),r*math.sin(a)])
            if not SI.on_land(p,48): continue
            hw=st*1.25/2-6.5;hd=st/2-6.5;dm=np.min(np.linalg.norm(RD-p,axis=1))
            if dm<20: continue
            if dm<max(hw,hd)+15: hw*=.62;hd*=.62
            if dm<max(hw,hd)+13: continue
            u=rg.random();t=np.array([-math.sin(a),math.cos(a)]);d=np.array([math.cos(a),math.sin(a)]);z=SI.CITY
            q4=[p+t*x*hw+d*y*hd for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
            sand=r>3600 and u<.5;park=u<.10 if r<3600 else False
            pad.poly(np.c_[ccw(np.array(q4)),np.full(4,z+.14)],'Lawn' if park else 'Block_Sand' if sand or u>.93 else 'Block_Pave')
            if r<2300:
                for x,y in ((-.88,-.88),(0,-.9),(.88,-.88),(.88,.9),(0,.9),(-.88,.9)):
                    if rg.random()<(.75 if r<1200 else .4): TREES.append((*(p+t*x*hw+d*y*hd),z+.1))
                if park: TREES+= [(*(p+t*rg.uniform(-.8,.8)*hw+d*rg.uniform(-.8,.8)*hd),z+.1) for _ in range(7)]
            if park or u>.93 or (sand and u<.3): continue
            boost=sum(h*math.exp(-(np.linalg.norm(p-c)/210)**2) for c,h in clusters);h=9+rg.gamma(2.2,1)*(7.5 if r<1500 else 5.5 if r<3600 else 3.2)+boost*rg.uniform(.45,1.15)
            k=int(rg.integers(4)) if h>26 else int(rg.choice([0,2,3,0]));key=mats[k];m=mb.setdefault(key,MB())
            def pr(P,z0,z1,roof='Bldg_Roof'):
                P=ccw(P);nn=len(P);Q=np.roll(P,-1,0);L=np.r_[0,np.cumsum(np.linalg.norm(Q-P,axis=1))]+rg.integers(0,900)*450.
                m.quads(np.stack([np.c_[P,np.full(nn,z0)],np.c_[Q,np.full(nn,z0)],np.c_[Q,np.full(nn,z1)],np.c_[P,np.full(nn,z1)]],1),key,np.stack([np.c_[L[:-1],np.full(nn,z0-z)],np.c_[L[1:],np.full(nn,z0-z)],np.c_[L[1:],np.full(nn,z1-z)],np.c_[L[:-1],np.full(nn,z1-z)]],1));m.poly(np.c_[P,np.full(nn,z1)],roof)
            def bar(cx,cy,w,dp,hh,rnd=False):
                c=p+t*cx+d*cy;ro=math.degrees(a)+90;P=poly_round(c,w,dp,min(w,dp)*.32,ro,5) if rnd else poly_rect(c,w,dp,ro);pr(P,z,z+hh)
                pr(poly_rect(c+t*w*.12,min(8,w*.3),min(6,dp*.4),ro),z+hh,z+hh+3.2)
                for _ in range(2): e=c+t*rg.uniform(-.35,.35)*w+d*rg.uniform(-.3,.3)*dp;m.box((*e,z+hh+.7),(2.6,2,1.4),'Bldg_Alu',a)
            W2,D2=hw*2*.84,hd*2*.84;s_=rg.random()
            if h>58: bar(0,0,W2,D2,rg.uniform(9,14));w=min(34,W2*.5);bar(rg.uniform(-.2,.2)*W2,0,w,min(28,D2*.62),h,rg.random()<.35)
            elif s_<.30: bar(0,-D2*.33,W2,D2*.30,h);bar(-W2*.36,D2*.17,W2*.26,D2*.66,h*rg.uniform(.7,1));bar(W2*.36,D2*.17,W2*.26,D2*.66,h*rg.uniform(.6,1))
            elif s_<.62: bar(-W2*.27,0,W2*.40,D2*rg.uniform(.6,.95),h);bar(W2*.27,0,W2*.40,D2*rg.uniform(.6,.95),h*rg.uniform(.55,1.1))
            elif s_<.84: bar(0,0,W2*.9,D2*.62,h);bar(0,-D2*.40,W2*.5,D2*.16,h*.45)
            else:
                for x in (-1,1):
                    for y in (-1,1): bar(x*W2*.27,y*D2*.27,W2*.38,D2*.36,h*rg.uniform(.6,1.05))
            n+=1
        r+=st*(1.0)
    pad.obj('Context_Blocks',col)
    import nature
    nature.scatter('palm_lo',TREES,coll('City_Trees',bpy.data.collections['03_BUSINESS_DISTRICT']),.8,1.2,seed=3)
    for k,m in mb.items(): m.obj('Context_'+k,col)
    print('far city',n,'trees',len(TREES));return blds
FAR=[]
def build(far=True):
    root=coll('03_BUSINESS_DISTRICT');c=coll('Precinct_Towers',root)
    for n,P,f,s,pl in PRECINCT: building(n,P,f,s,pl,c)
    if far: FAR.extend(far_city(coll('City_Context',root)))
@mdef('Bldg_Limestone')
def _(N,m): N.out(N.tex('white_sandstone_blocks_02',5.,tint=(1,.93,.82)))
@mdef('Bldg_Sandstone')
def _(N,m): N.out(N.tex('plastered_wall_04',4.,tint=(.86,.68,.50),val=1.1))
@mdef('Bldg_White')
def _(N,m): N.out(N.pbr((.74,.73,.70),.45))
@mdef('Bldg_Alu')
def _(N,m): N.out(N.pbr((.55,.57,.59),.32,.9))
@mdef('Bldg_Bronze')
def _(N,m): N.out(N.pbr((.23,.15,.09),.34,.9))
@mdef('Bldg_Roof')
def _(N,m): N.out(N.tex('concrete_floor_02',6.,tint=(1,.96,.9),val=1.0))
@mdef('Bldg_GlassBlue')
def _(N,m): N.out(coated_glass(N,(.30,.42,.47),(.84,.93,1),2.3,.004))
@mdef('Bldg_GlassBronze')
def _(N,m): N.out(coated_glass(N,(.42,.36,.28),(1,.93,.84),2.1,.004))
@mdef('Bldg_GlassGrey')
def _(N,m): N.out(coated_glass(N,(.30,.32,.33),(.92,.95,1),2.4,.004))
_defs['Block_Pave']=lambda N,m:N.out(N.pbr(N.mix(N.noise(N.pos(),.05,5,.65),hexc('a3988a'),hexc('d2c6b2')),.8))
_defs['Block_Sand']=lambda N,m:N.out(N.pbr(N.mix(N.noise(N.pos(),.03,5,.65),hexc('b59f80'),hexc('d3c0a0')),.9))
def cityfac(wall,glass,wx,fz,wf,hf,refl):
    def f(N,m):
        s=N.n('ShaderNodeSeparateXYZ',{0:N.uv()});u=N.math('DIVIDE',s.outputs[0],wx);v=N.math('DIVIDE',s.outputs[1],fz);fu,fv=N.math('FRACT',u),N.math('FRACT',v)
        a=N.math('LESS_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',fu,.5)),wf/2);b=N.math('LESS_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',fv,.52)),hf/2);w=N.math('MULTIPLY',a,b)
        cell=N.n('ShaderNodeCombineXYZ',{0:N.math('FLOOR',u),1:N.math('FLOOR',v)});rn=N.n('ShaderNodeTexWhiteNoise',{'Vector':cell},noise_dimensions='2D');r=rn.outputs[0]
        bl=N.n('ShaderNodeTexWhiteNoise',{'W':N.math('FLOOR',N.math('DIVIDE',s.outputs[0],450))},noise_dimensions='1D').outputs[0]
        wc=N.mix(bl,wall[0],wall[1]);nz=N.noise(N.pos(),.05,3);wc=N.mix(.25,wc,N.mix(nz,(.5,.45,.4),(1,1,1)),'MULTIPLY')
        wal=N.pbr(wc,.75);st=N.n('ShaderNodeValue',name='CITYLIGHT');st.outputs[0].default_value=0.0
        lit=N.math('MULTIPLY',N.math('GREATER_THAN',r,.58),N.math('MULTIPLY',st.outputs[0],N.math('MULTIPLY_ADD',N.math('FRACT',N.math('MULTIPLY',r,91.7)),1.6,.3)))
        lc=N.ramp(N.math('FRACT',N.math('MULTIPLY',r,53.1)),[(0,hexc('ffb765')),(.6,hexc('ffdca8')),(1,hexc('e4edff'))])
        inner=N.pbr(N.mix(N.math('FRACT',N.math('MULTIPLY',r,17.3)),(.01,.014,.018),glass),.4,0,Emission_Color=lc,Emission_Strength=lit)
        # slight per-pane tilt breaks up mirror reflections
        off=N.n('ShaderNodeVectorMath',{0:rn.outputs[1],1:(.5,.5,.5)},operation='SUBTRACT').outputs[0];off=N.n('ShaderNodeVectorMath',{0:off,3:.018},operation='SCALE').outputs[0]
        nn=N.n('ShaderNodeVectorMath',{0:N.n('ShaderNodeNewGeometry').outputs['Normal'],1:off},operation='ADD').outputs[0]
        fr=N.n('ShaderNodeFresnel',{'IOR':refl,'Normal':nn}).outputs[0];gl=N.n('ShaderNodeMixShader',{0:fr,1:inner.outputs[0],2:N.n('ShaderNodeBsdfAnisotropic',{'Color':(.9,.95,1),'Roughness':.01,'Normal':nn}).outputs[0]})
        N.out(N.n('ShaderNodeMixShader',{0:w,1:wal.outputs[0],2:gl.outputs[0]}))
    return f
_defs['City_A']=cityfac((hexc('cdbfa6'),hexc('e6ddcc')),(.05,.06,.07),2.7,3.7,.52,.60,1.8)
_defs['City_B']=cityfac((hexc('b9b6ae'),hexc('d9d6cf')),(.03,.06,.08),1.5,4.0,.95,.80,2.3)
_defs['City_C']=cityfac((hexc('c9b494'),hexc('e6dac4')),(.06,.05,.04),3.6,3.6,.70,.52,1.8)
_defs['City_D']=cityfac((hexc('e8e4db'),hexc('f4f2ec')),(.04,.06,.08),6.0,3.8,.97,.62,2.1)
