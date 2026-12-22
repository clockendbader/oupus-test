"""Masterplan: lagoon, promenade, plaza, roads, bridges, mall, pavilions."""
from common import *
import tower as T
CITY,PROM,WATER=-6.0,-12.0,-14.0
def catmull(P,n=14,closed=False):
    P=np.asarray(P,float);Q=np.vstack([P[-1:],P,P[:2]]) if closed else np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);out=[]
    for i in range(1,len(Q)-2):
        p0,p1,p2,p3=Q[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False): out.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    if not closed: out.append(Q[-2])
    return np.array(out)
def arcp(r,a0,a1,n): t=np.radians(np.linspace(a0,a1,n));return np.c_[r*np.cos(t),r*np.sin(t)]
def resample(P,step):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=max(2,int(s[-1]/step)+1);q=np.linspace(0,s[-1],n)
    return np.stack([np.interp(q,s,P[:,j]) for j in range(P.shape[1])],1)
def normals(P):
    t=np.gradient(P[:,:2],axis=0);t/=np.linalg.norm(t,axis=1)[:,None];return np.c_[-t[:,1],t[:,0]]
MAIN=resample(np.vstack([catmull([(-2600,2300),(-1900,1650),(-1300,980),(-900,600),(-620,340),(-440,190),(-335,60),(-262,-50)]),arcp(172,214,326,60),catmull([(212,-84),(290,-80),(352,-110),(384,-175),(388,-300),(362,-480),(300,-680),(170,-880),(0,-1010),(-250,-1080),(-560,-1010),(-820,-770),(-1010,-400),(-1300,60),(-1900,760),(-2700,1500)])]),6)
_ang=np.degrees(np.arctan2(MAIN[:,1],MAIN[:,0]))%360;_r=np.linalg.norm(MAIN,axis=1)
def inner_line():
    N=normals(MAIN);w=np.full(len(MAIN),24.);P=MAIN+N*w[:,None]
    m=(_ang>205)&(_ang<335)&(_r<260);k=np.clip((172+38-_r)/38,0,1)*m # snap to r=137 at the podium
    Q=MAIN/_r[:,None]*137;P=P*(1-k[:,None])+Q*k[:,None]
    from numpy import hanning
    h=hanning(9);h/=h.sum();S=np.stack([np.convolve(np.pad(P[:,j],4,'edge'),h,'valid') for j in (0,1)],1)
    return np.where((k>.98)[:,None],P,S)
INNER=inner_line()
def land_polys():
    """one land mass wrapping the lagoon; open to the sea at north-west"""
    a=INNER; far=[(-3400,900),(-4300,-1500),(-5200,-9000),(-9000,-60000),(60000,-60000),(60000,60000),(9000,60000),(-900,16000),(-1900,5200),(-3000,3100)]
    return np.vstack([a,far])
def in_poly(p,P):
    x,y=p;X,Y=P[:,0],P[:,1];X2,Y2=np.roll(X,-1),np.roll(Y,-1)
    c=((Y>y)!=(Y2>y))&(x<(X2-X)*(y-Y)/(Y2-Y+1e-12)+X);return c.sum()%2==1
LANDP=land_polys()
def on_land(p,margin=0):
    if not in_poly(p,LANDP): return False
    return margin==0 or np.min(np.linalg.norm(INNER-np.asarray(p),axis=1))>margin
RING=np.vstack([catmull([(-1010,-900),(-700,-372)],12)[:-1],arcp(420,150,-5,80),catmull([(436,-250),(430,-500),(350,-820),(200,-1300),(60,-2000)],12)])
NW=catmull([(-322,270),(-235,170),(-170,105),(-112,60)],12);NE=catmull([(322,270),(235,170),(170,105),(112,60)],12)
def shop_runs():
    """straight 12 m bays along the retaining wall west and east of the tower podium"""
    out=[]
    for m in ((INNER[:,0]<-172)&(INNER[:,0]>-330)&(INNER[:,1]<62),(INNER[:,0]>178)&(INNER[:,0]<330)&(INNER[:,1]>-90)):
        i=np.where(m)[0];i=i[(np.linalg.norm(INNER[i],axis=1)>165)];i=max(np.split(i,np.where(np.diff(i)>1)[0]+1),key=len);P=resample(INNER[i[0]:i[-1]+1],12.);out.append((i[0],i[-1],P))
    return out
RUNS=shop_runs()
ROADS=[] # (path3d,width) for traffic
def smooth(P,k=9):
    h=np.hanning(k+2)[1:-1];h/=h.sum();return np.stack([np.convolve(np.pad(P[:,j],k//2,'edge'),h,'valid') for j in range(P.shape[1])],1)
def strip(mb,P,z,a,b,mat):
    N=normals(P);z=np.broadcast_to(z,(len(P),));A=np.c_[P+N*a,z];B=np.c_[P+N*b,z]
    mb.grid(np.stack([A,B],1),mat,False,flip=(b>a))
def road(mb,P,w,z=CITY+.03,median=0,walk=5,lanes=3):
    P=resample(P,6);h=w/2;z=np.broadcast_to(z,(len(P),)).astype(float);ROADS.append((np.c_[P,z],w,median,lanes))
    strip(mb,P,z,-h,h,'Asphalt')
    for s in (-1,1):
        strip(mb,P,z+.15,*( (h,h+walk) if s>0 else (-h-walk,-h)),'Sidewalk')
        N=normals(P);e=P+N*s*h;mb.grid(np.stack([np.c_[e,z],np.c_[e,z+.15]],1),'Curb',False,flip=s>0)
        strip(mb,P,z+.012,s*(h-.45),s*(h-.6) ,'RoadPaint') if s<0 else strip(mb,P,z+.012,h-.6,h-.45,'RoadPaint')
    if median:
        m=median/2;strip(mb,P,z+.25,-m,m,'Lawn')
        N=normals(P)
        for s in (-1,1): e=P+N*s*m;mb.grid(np.stack([np.c_[e,z],np.c_[e,z+.28]],1),'Curb',False,flip=s<0);strip(mb,P,z+.28,*sorted((s*m,s*(m-.25))),'Curb')
    lw=(h-median/2)/lanes;D=resample(P,3);Nn=normals(D);zz=np.interp(np.linspace(0,1,len(D)),np.linspace(0,1,len(P)),z);T_=np.c_[Nn[:,1],-Nn[:,0]]
    for s in (-1,1):
        for l in range(1,lanes):
            o=s*(median/2+l*lw);c=(D+Nn*o)[::3];n=Nn[::3];t=T_[::3];q=zz[::3]+.014
            mb.quads(np.stack([np.c_[c-t*1.5-n*.07,q],np.c_[c+t*1.5-n*.07,q],np.c_[c+t*1.5+n*.07,q],np.c_[c-t*1.5+n*.07,q]],1),'RoadPaint')
def disc(r,z,n=160,a0=0,a1=360): return np.c_[arcp(r,a0,a1,n+1)[:-1],np.full(n,z)]
def build():
    root=coll('02_SITE');g=coll('Terrain',root);r=coll('Roads',root);p=coll('Plaza_Podium',root);w=coll('Water',root);mm=coll('Mall_Pavilions',root)
    mb=MB();e=140000;mb.quads([[[-e,-e,WATER],[e,-e,WATER],[e,e,WATER],[-e,e,WATER]]],'Water');mb.obj('Lagoon_RedSea',w)
    # land, promenade, sea wall
    mb=MB();mb.poly(np.c_[LANDP,np.full(len(LANDP),CITY-.02)],'Ground')
    n=len(INNER);far=LANDP[n-1:].tolist()+[LANDP[0].tolist()];far=np.array(far)
    mb.grid(np.stack([np.c_[far,np.full(len(far),CITY-.02)],np.c_[far,np.full(len(far),WATER-2)]],1),'Sand')
    A,B=INNER,MAIN;mb.grid(np.stack([np.c_[A,np.full(n,PROM)],np.c_[B,np.full(n,PROM)]],1),'Promenade',False,flip=True)
    N=normals(MAIN);C=B+N*.7
    mb.grid(np.stack([np.c_[C,np.full(n,PROM)],np.c_[C,np.full(n,PROM+.45)],np.c_[B-N*.15,np.full(n,PROM+.45)],np.c_[B-N*.15,np.full(n,PROM+.1)],np.c_[B,np.full(n,PROM+.1)],np.c_[B,np.full(n,WATER-3)]],1),'SeaWall',False,flip=True)
    ang=np.degrees(np.arctan2(INNER[:,1],INNER[:,0]))%360;shop=(ang>209)&(ang<331)&(np.linalg.norm(INNER,axis=1)<150)
    i0,i1=np.where(shop)[0][[0,-1]]
    (w0,w1,_),(e0,e1,_)=RUNS
    for a,b in ((0,w0+1),(w1,i0+1),(i1,e0+1),(e1,n)):
        if b-a<3: continue
        I=INNER[a:b];nn=normals(I);m=b-a
        mb.grid(np.stack([np.c_[I,np.full(m,PROM)],np.c_[I,np.full(m,CITY+1.0)],np.c_[I+nn*.4,np.full(m,CITY+1.0)],np.c_[I+nn*.4,np.full(m,CITY)]],1),'PodiumStone',False)
        mb.grid(np.stack([np.c_[I-nn*3.2,np.full(m,PROM)],np.c_[I-nn*3.2,np.full(m,PROM+.7)],np.c_[I-nn*2.9,np.full(m,PROM+.7)],np.c_[I-nn*2.9,np.full(m,PROM+.6)],np.c_[I,np.full(m,PROM+.6)]],1),'PodiumStone',False,flip=True)
    mb.obj('Land_Promenade',g)
    # plaza deck at z=0 with drop-off loop
    mb=MB();mb.poly(disc(125,0),'Plaza_Stone');mb.prism(arcp(125,-29.5,209.5,140).tolist()+[(0,0)],CITY-.2,-.02,'PodiumStone')
    mb.prism(np.vstack([arcp(125.6,209.5,330.5,90),arcp(113,330.5,209.5,90)]),-.75,-.004,'PodiumStone',None,'Tower_Ceiling')
    ROADS.append((np.c_[arcp(113.5,0,360,200),np.full(200,.03)],8,0,1))
    a=arcp(1,0,360,241);mb.grid(np.stack([np.c_[a*118,np.full(241,.012)],np.c_[a*109.4,np.full(241,.012)]],1),'Plaza_DarkGranite',False,flip=True)
    for rr in (118.15,109.25): mb.grid(np.stack([np.c_[a*(rr+.15),np.full(241,.016)],np.c_[a*(rr-.15),np.full(241,.016)]],1),'Plaza_Inlay',False,flip=True)
    for k in range(36): # sweeping bands of golden stone across the forecourt
        rr=np.linspace(52,109,24);t=np.radians(k*10+(rr-52)*.32);q=np.c_[rr*np.cos(t),rr*np.sin(t)]
        strip(mb,q,.008,-.9-.5*(k%3),0,'Plaza_GoldStone')
    # balustrade round the raised deck
    gl=MB();b=arcp(124.6,-29,209,300);seg=np.stack([np.c_[b,np.full(300,0.)],np.c_[b,np.full(300,1.15)]],1);gl.grid(seg,'Clear_Glass',False);gl.tube(np.c_[b,np.full(300,1.15)],.03,'Tower_Frame',5)
    b=arcp(125.3,209,331,220);gl.grid(np.stack([np.c_[b,np.full(220,0.)],np.c_[b,np.full(220,1.15)]],1),'Clear_Glass',False);gl.tube(np.c_[b,np.full(220,1.15)],.03,'Tower_Frame',5)
    b=arcp(136.7,209.5,330.5,260);gl.grid(np.stack([np.c_[b,np.full(260,CITY)],np.c_[b,np.full(260,CITY+1.15)]],1),'Clear_Glass',False);gl.tube(np.c_[b,np.full(260,CITY+1.15)],.03,'Tower_Frame',5)
    gl.obj('Plaza_Balustrades',p)
    t=arcp(1,209.5,330.5,120);mb.grid(np.stack([np.c_[t*137.2,np.full(120,CITY+.01)],np.c_[t*113,np.full(120,CITY+.01)]],1),'Promenade',False,flip=True)
    mb.grid(np.stack([np.c_[t*137.4,np.full(120,CITY-.7)],np.c_[t*137.4,np.full(120,CITY+.02)],np.c_[t*137.0,np.full(120,CITY+.02)]],1),'PodiumStone',False,flip=True)
    # end stairs linking the three levels
    for a0,s in ((209,-1),(331,1)):
        d=arcp(1,a0,0,1)[0];tn=np.array([-d[1],d[0]])*s
        for lv,(r0,zt) in enumerate(((125,0.),(137,CITY))):
            for k in range(36): c=d*(r0+k*.32+.16)+tn*4.4;z=zt-(k+1)*6/36.;mb.box((*c,(z+zt-6)/2),(.33,8,z-zt+6+.01),'Promenade',math.radians(a0))
    mb.obj('Plaza_Deck',p)
    for a in (-30,90,210): c=arcp(88,a,0,1)[0];fountain(p,(float(c[0]),float(c[1])),0.)
    # roads
    mb=MB();road(mb,smooth(RING,15),30,median=6,lanes=3)
    for P in (NW,NE):
        P2=resample(P,6);z=np.interp(np.linspace(0,1,len(P2)),[0,.25,.95,1],[CITY,CITY,0,0])+.03;road(mb,P,15,z=z,walk=3,lanes=2)
        for s in (-1,1):
            N=normals(P2);e_=P2+N*s*10.6;mb.grid(np.stack([np.c_[e_,np.full(len(P2),CITY-.1)],np.c_[e_,z+.15]],1),'PodiumStone',False,flip=s<0)
    for a in (8,28,52,75,105,128,146):
        road(mb,arcp(1,a,a,1)*np.linspace(435,5600,130)[:,None],22,z=CITY+.02,median=4,lanes=2)
    for rr,a0,a1 in ((800,-28,150),(1300,-40,152),(2000,-45,146)): road(mb,arcp(rr,a0,a1,220),20,z=CITY+.025,median=3,lanes=2)
    mb.obj('Roads',r)
    bridges(coll('Bridges',root));mall(mm);pavilion(mm)
def fountain(col,c,z,r=9):
    mb=MB();mb.lathe([(r,0),(r,.5),(r-.45,.5),(r-.45,.32)],'Plaza_DarkGranite',(*c,z),64,smooth=False)
    a=np.linspace(0,2*np.pi,64,endpoint=False);mb.poly(np.c_[c[0]+(r-.45)*np.cos(a),c[1]+(r-.45)*np.sin(a),np.full(64,z+.36)],'Pool_Water')
    mb.obj('Fountain_Basin',col);rs=np.random.default_rng(1);sp=MB();mist=MB()
    # each jet: a bundle of thin ballistic water strands that break into droplets as they fall
    for ring,k,h in ((0,1,6.2),(2.6,7,3.9),(5.6,14,2.3)):
        for i in range(k):
            x,y=c[0]+ring*math.cos(6.283*i/k),c[1]+ring*math.sin(6.283*i/k);v0=math.sqrt(2*9.81*h)
            for q in range(26 if h>3 else 15):
                an=rs.random()*6.283;vr=abs(rs.normal(0,.20));vz=v0*rs.uniform(.90,1.0);T_=2*vz/9.81;t=np.linspace(0,T_*rs.uniform(.5,.62),12)
                R_=.02+vr*t;P=np.c_[x+R_*math.cos(an),y+R_*math.sin(an),z+.38+vz*t-4.905*t*t];sp.tube(P,rs.uniform(.007,.013),'Spray',4)
                for t_ in T_*(.42+.58*rs.random(26)):
                    r_=.02+vr*t_+rs.normal(0,.035);b=x+r_*math.cos(an),y+r_*math.sin(an),z+.38+vz*t_-4.905*t_*t_+rs.normal(0,.05);s_=.008+.016*rs.random()**2;sp.lathe([(.0005,0),(s_,s_*1.3),(.0005,s_*3.4)],'Spray',b,5)
            for q in range(16):
                a_=rs.random()*6.283;r_=rs.random()*.5;s_=.05+.09*rs.random();mist.lathe([(.001,0),(s_,s_*.6),(.001,s_*1.1)],'Mist',(x+r_*math.cos(a_),y+r_*math.sin(a_),z+.34),7)
    mist.obj('Fountain_Splash',col)
    sp.obj('Fountain_Jets',col)
def bridges(col):
    mb=MB();gl=MB()
    for P in (catmull([(-150,-96),(-190,-150),(-172,-215),(-205,-262)]),catmull([(-262,-318),(-330,-420),(-300,-600),(-360,-800),(-330,-1060)],20),catmull([(158,-90),(215,-150),(190,-240),(262,-330),(372,-345)])):
        P=resample(P,2.);n=len(P);u=np.linspace(0,1,n);z=PROM+.05+3.4*np.sin(np.pi*u)**.8*min(1,n/60);N=normals(P)
        prof=[(-2.6,.12),(-2.6,-.35),(-1.0,-.95),(1.0,-.95),(2.6,-.35),(2.6,.12)]
        mb.grid(np.stack([np.c_[P+N*a,z+b] for a,b in prof],1),'Tower_WhiteSoffit',False,flip=False);strip(mb,P,z+.13,-2.6,2.6,'Deck_Timber')
        for s in (-1,1):
            e=P+N*s*2.5;gl.grid(np.stack([np.c_[e,z+.13],np.c_[e,z+1.2]],1),'Clear_Glass',False,flip=s>0);gl.tube(np.c_[e,z+1.2],.04,'Tower_Frame',5)
        for i in range(10,n-8,14): mb.lathe([(.35,WATER-2),(.35,z[i]-1.6),(.9,z[i]-.9)],'Tower_WhiteSoffit',(*P[i],0),14)
    # island
    I=catmull([(-190,-268),(-214,-246),(-262,-250),(-300,-282),(-296,-318),(-256,-330),(-212,-312)],12,True)
    c=I.mean(0);L_=[(1.06,WATER-1),(1.0,WATER+.5),(.93,PROM-.6),(.86,PROM+.1),(.5,PROM+.8),(.15,PROM+1.1)]
    mb.grid(np.stack([np.c_[c+(I-c)*s,np.full(len(I),z)] for s,z in L_],0),'Sand',closev=True,flip=True);mb.poly(np.c_[c+(I-c)*.16,np.full(len(I),PROM+1.1)],'Lawn')
    mb.grid(np.stack([np.c_[c+(I-c)*s,np.full(len(I),z+.05)] for s,z in L_[3:]],0),'Lawn',closev=True,flip=True)
    # highway bridge piers on ring road over the creek
    R=resample(smooth(RING,15),24)
    for q in R:
        if not in_poly(q,LANDP): mb.box((*q,(CITY+WATER)/2-1),(3,16,CITY-WATER+1.8),'Tower_WhiteSoffit',math.radians(60))
    D=resample(smooth(RING,15),6);m=np.array([not on_land(q) for q in D]);
    ix=np.where(m)[0]
    if len(ix):
        a,b=ix[0]-1,ix[-1]+2;P=D[a:b];N=normals(P);mb.grid(np.stack([np.c_[P+N*x,np.full(len(P),CITY+dz)] for x,dz in ((-21,.2),(-21,-.9),(-10,-2.2),(10,-2.2),(21,-.9),(21,.2))],1),'Tower_WhiteSoffit',False)
    mb.obj('Bridges_Island',col);gl.obj('Bridge_Rails',col)
def mall(col):
    """annular commercial mall north of the tower, ribbon roof with skylight valleys"""
    mb=MB();gl=MB();a0,a1=57,123;z0=CITY
    def ann(r0,r1,b0,b1,n=60): return np.vstack([arcp(r0,b0,b1,n),arcp(r1,b1,b0,n)])
    nR,nA=30,90;A=np.radians(np.linspace(a0-1.5,a1+1.5,nA));Rr=np.linspace(150,362,nR)
    def H(r,a): x=(r-150)/212;y=(np.degrees(a)-a0)/(a1-a0);return 19+5*np.sin(np.pi*x)+3.5*np.sin(y*np.pi*3+1)*np.sin(np.pi*x*1.5)-6*np.exp(-((y-.33)/.018)**2)*(x>.1)*(x<.9)-6*np.exp(-((y-.67)/.018)**2)*(x>.1)*(x<.9)
    G=np.array([[(r*math.cos(a),r*math.sin(a),z0+H(r,a)) for a in A] for r in Rr]);B=G-[0,0,1.6]
    mb.grid(G,'Mall_Roof',True);mb.grid(B,'Tower_WhiteSoffit',True,flip=True)
    for X,Y,f in ((G[0],B[0],0),(G[-1],B[-1],1),(G[:,0],B[:,0],1),(G[:,-1],B[:,-1],0)): mb.grid(np.stack([X,Y],0),'Tower_SilverPanel',False,flip=not f)
    for y in (.33,.67):
        an=math.radians(a0+(a1-a0)*y);
        for k in range(24):
            r=178+k*7;p=np.array([r*math.cos(an),r*math.sin(an)]);t=np.array([-math.sin(an),math.cos(an)]);d=np.array([math.cos(an),math.sin(an)]);z=z0+float(H(r,an))+5.2;w=3.6+r*.012
            q=[np.r_[p+d*a+t*b,z+c] for a,b,c in ((-3.4,-w,-.9),(3.4,-w,-.9),(3.4,0,.5),(-3.4,0,.5),(3.4,w,-.9),(-3.4,w,-.9))]
            gl.quads([[q[0],q[1],q[2],q[3]],[q[3],q[2],q[4],q[5]]],'Tower_VisionGlass');mb.tube([q[0],q[3],q[5]],.12,'Tower_Frame',5)
    # front (tower side) fully glazed galleria, stone flanks
    f=arcp(158,a0,a1,130)
    for i in range(129):
        p,q=f[i],f[i+1];zt=z0+float(H(158,math.atan2(p[1],p[0])))-1.4
        for k in range(6):
            a_,b_=z0+(zt-z0)*k/6,z0+(zt-z0)*(k+1)/6;gl.quads([[[*q,a_+.05],[*p,a_+.05],[*p,b_],[*q,b_]]],'Shop_Glass')
        if i%3==0: d=p/np.linalg.norm(p);mb.tube([(*p,z0),(*(p-d*4.5),zt)],[.28,.18],'Tower_WhiteSoffit',8)
    mb.prism(np.vstack([arcp(172,a0+.8,a1-.8,60),arcp(355,a1-.8,a0+.8,60)]),z0,z0+17.5,'Mall_Stone',None,None)
    for lv in (0,5.6,11.2):
        mb.prism(ann(159,175,a0+.5,a1-.5),z0+lv-.4+.41*(lv==0),z0+lv+.02,'Tower_WhiteSoffit','Lobby_Floor','Tower_Ceiling')
        for a in np.linspace(a0+1.2,a1-1.2,46):
            d=arcp(1,a,0,1)[0];mb.box((*(d*171.6),z0+lv+2.3),(.3,5.2,3.6),'Shopfront_Glow',math.radians(a));mb.box((*(d*171.4),z0+lv+4.6),(.3,5.6,.8),'Bronze',math.radians(a))
    mb.obj('Mall_Building',col);gl.obj('Mall_Glass',col)
    pool=MB();P=np.vstack([arcp(130,64,116,40),arcp(147,116,64,40)]);pool.prism(P,z0,z0+.5,'Plaza_DarkGranite',None);P=np.vstack([arcp(130.5,64.3,115.7,40),arcp(146.5,115.7,64.3,40)]);pool.poly(np.c_[P,np.full(80,z0+.42)],'Pool_Water');pool.obj('Mall_ReflectingPool',col)
def pavilion(col):
    """lens-shaped event pavilion west of the tower"""
    mb=MB();gl=MB();c=np.array([-118,-58]);ax=np.array([math.cos(math.radians(-58)),math.sin(math.radians(-58))]);pr=np.array([-ax[1],ax[0]]);Lh=33
    us=np.linspace(-1,1,45);vs=np.linspace(-1,1,17)
    def P(u,v,k=1.): w=11.5*(1-u*u)**.62*k;h=11.5*(1-abs(u)**2.4)**.75;return np.r_[c+ax*u*Lh+pr*v*w,CITY+h*(1-.52*abs(v)**2.6)+.3+u*1.8]
    G=np.array([[P(u,v,1.13) for v in vs] for u in us]);mb.grid(G,'Canopy_Metal');mb.grid(G-[0,0,.55],'Canopy_Soffit',flip=True)
    for s in (0,-1): mb.grid(np.stack([G[:,s],G[:,s]-[0,0,.55]],1),'Canopy_Metal',flip=s==0)
    for s in (-1,1):
        for i in range(2,42):
            a,b=P(us[i],s*.93),P(us[i+1],s*.93)
            for k in range(9):
                f0,f1=k/9,(k+1)/9;z=lambda q,f:CITY+(q[2]-.6-CITY)*f
                gl.quads([[[a[0],a[1],z(a,f0)],[b[0],b[1],z(b,f0)],[b[0],b[1],z(b,f1)],[a[0],a[1],z(a,f1)]]],'Lobby_Glass')
                o=pr*s*.3;mb.tube([(a[0]+o[0],a[1]+o[1],z(a,f1)),(b[0]+o[0],b[1]+o[1],z(b,f1))],.05,'Tower_WhiteSoffit',4)
            if i%4==0: mb.tube([(a[0],a[1],CITY),a-[0,0,.6]],.16,'Tower_WhiteSoffit',8)
    fl=[tuple(P(u,.92)[:2]) for u in us]+[tuple(P(u,-.92)[:2]) for u in us[::-1]];mb.prism(fl,CITY,CITY+.1,'PodiumStone','Lobby_Floor')
    for u in np.linspace(-.6,.6,5): q=P(u,0);mb.box((q[0],q[1],q[2]-2.2),(3.5,.25,.12),'Light_Warm',math.radians(-58))
    mb.obj('Event_Pavilion',col);gl.obj('Event_Pavilion_Glass',col)
# ---------------------------------------------------------------- materials
@mdef('Water')
def _(N,m):
    p=N.pos();a=N.noise(N.mapping(p,(1,1.7,1),(0,0,.4)),.11,2,.5);b=N.noise(N.mapping(p,(1,1.5,1),(0,0,-.5)),.62,3,.55);c=N.noise(p,2.6,2,.5)
    cd=N.n('ShaderNodeCameraData').outputs[2];fade=N.math('DIVIDE',1,N.math('ADD',1,N.math('MULTIPLY',cd,.0011)))
    h=N.math('ADD',N.math('MULTIPLY',a,.55),N.math('ADD',N.math('MULTIPLY',b,.24),N.math('MULTIPLY',c,.045)))
    bp=N.n('ShaderNodeBump',{'Height':h,'Strength':N.math('MULTIPLY',fade,.62),'Distance':.75}).outputs[0]
    f=N.n('ShaderNodeFresnel',{'IOR':1.33,'Normal':bp}).outputs[0]
    g=N.n('ShaderNodeBsdfAnisotropic',{'Color':(.95,.97,1),'Roughness':N.math('MULTIPLY_ADD',N.math('SUBTRACT',1,fade),.16,.035),'Normal':bp})
    shore=N.noise(p,.004,2);col=N.mix(shore,(.004,.024,.036),(.010,.046,.058))
    N.out(N.n('ShaderNodeMixShader',{0:f,1:N.n('ShaderNodeBsdfDiffuse',{'Color':col}).outputs[0],2:g}))
@mdef('Pool_Water')
def _(N,m):
    p=N.pos();h=N.noise(p,1.4,3);bp=N.bump(h,.25,.06);f=N.n('ShaderNodeFresnel',{'IOR':1.33,'Normal':bp}).outputs[0]
    N.out(N.n('ShaderNodeMixShader',{0:f,1:N.pbr((.02,.16,.18),.3).outputs[0],2:N.n('ShaderNodeBsdfAnisotropic',{'Color':(1,1,1),'Roughness':.01,'Normal':bp}).outputs[0]}))
@mdef('Spray')
def _(N,m): N.out(N.n('ShaderNodeMixShader',{0:.45,1:N.n('ShaderNodeBsdfTransparent').outputs[0],2:N.pbr((.92,.96,1.0),.12,0).outputs[0]}))
@mdef('Mist')
def _(N,m): N.out(N.n('ShaderNodeMixShader',{0:.30,1:N.n('ShaderNodeBsdfTransparent').outputs[0],2:N.pbr((.95,.97,1.0),.5,0).outputs[0]}))
@mdef('Ground')
def _(N,m):
    p=N.pos();r=N.n('ShaderNodeVectorMath',{0:p},operation='LENGTH').outputs[1];near=N.math('LESS_THAN',r,405.);far=N.math('MULTIPLY',N.math('SUBTRACT',r,3300),1/1400,clamp=True)
    b=N.n('ShaderNodeTexBrick',{'Vector':p,'Color1':(*hexc('c9bda9'),1),'Color2':(*hexc('b8ab95'),1),'Mortar':(.13,.11,.09,1),'Scale':1.0,'Mortar Size':.008,'Brick Width':1.2,'Row Height':.6},offset=.5).outputs[0]
    d=N.noise(p,.11,4,.6);b=N.mix(.6,b,N.mix(d,(.70,.68,.65),(1.1,1.08,1.06)),'MULTIPLY')
    st=N.mix(N.noise(p,.02,5,.6),(.085,.080,.075),(.17,.155,.135));sand=N.mix(1,N.img(os.path.join(LIB,'textures','aerial_sand_diff.jpg'),N.mapping(p,(.004,)*3),box=True),(1.0,.90,.78),'MULTIPLY')
    N.out(N.pbr(N.mix(near,N.mix(far,st,sand),b),.72))
@mdef('Sand')
def _(N,m): N.out(N.tex('coast_sand_01',4.,tint=(1,.95,.85)))
def paver(N,c0,c1,mortar,w,h,rough=(.32,.16),off=.5,vec=None,bmp=.25):
    v=vec if vec is not None else N.pos();b=N.n('ShaderNodeTexBrick',{'Vector':v,'Color1':(*c0,1),'Color2':(*c1,1),'Mortar':(*mortar,1),'Scale':1.0,'Mortar Size':.006,'Mortar Smooth':.1,'Bias':0,'Brick Width':w,'Row Height':h},offset=off)
    g=N.noise(v,38,3,.7);d=N.noise(v,.16,4,.6);c=N.mix(.22,b.outputs[0],N.mix(g,(.55,.52,.48),(1.35,1.33,1.3)),'MULTIPLY');c=N.mix(.55,c,N.mix(d,(.72,.70,.67),(1.12,1.1,1.08)),'MULTIPLY')
    r=N.math('MULTIPLY_ADD',d,rough[1],rough[0]);N.out(N.pbr(c,r,0,N.bump(N.math('SUBTRACT',N.math('MULTIPLY',g,.12),b.outputs[1]),bmp,.006)))
@mdef('Promenade')
def _(N,m): paver(N,hexc('cbbda6'),hexc('b3a48c'),(.10,.085,.07),1.2,.4)
@mdef('SeaWall')
def _(N,m): N.out(N.tex('white_sandstone_blocks_02',4.,val=.95))
@mdef('PodiumStone')
def _(N,m):
    p=N.pos();b=N.n('ShaderNodeSeparateXYZ',{0:p});w=N.noise(N.mapping(p,(.3,.3,2.4)),1.3,6,.6);c=N.ramp(w,[(.2,hexc('b7a288')),(.55,hexc('d3c2a8')),(.85,hexc('e4d8c4'))])
    j=N.math('LESS_THAN',N.math('PINGPONG',b.outputs[2],.45),.012);N.out(N.pbr(N.mix(j,c,(.18,.15,.12)),.55,0,N.bump(w,.15,.01)))
@mdef('Plaza_Stone')
def _(N,m): paver(N,hexc('d2c7b4'),hexc('c0b39d'),(.14,.12,.10),1.5,.75,(.18,.22))
@mdef('Plaza_DarkGranite')
def _(N,m): N.out(N.tex('granite_tile',3.,val=.55,rough=(.04,.6),sat=.3))
@mdef('Plaza_Inlay')
def _(N,m): N.out(N.pbr((.75,.68,.55),.35))
@mdef('Asphalt')
def _(N,m): N.out(N.tex('asphalt_02',7.,val=.62,rough=(.15,.75),Emission_Color=(1,.72,.42,1),Emission_Strength=N.n('ShaderNodeValue',name='ROADGLOW').outputs[0]))
@mdef('Sidewalk')
def _(N,m): paver(N,hexc('bfb29e'),hexc('ab9f8c'),(.12,.10,.085),.8,.4,(.5,.2))
@mdef('Curb')
def _(N,m): N.out(N.pbr((.5,.48,.44),.7))
@mdef('RoadPaint')
def _(N,m): N.out(N.pbr((.78,.78,.74),.55))
@mdef('Lawn')
def _(N,m): N.out(N.tex('leafy_grass',5.,tint=(.72,1.0,.55),val=.85,nst=2))
@mdef('Garden_Gravel')
def _(N,m): p=N.pos();n=N.noise(p,30,2);N.out(N.pbr(N.mix(n,hexc('a08a6c'),hexc('d9c7a8')),.9,0,N.bump(n,.4,.02)))
@mdef('Flower_Bed')
def _(N,m):
    p=N.pos();n=N.noise(p,3.2,3,.7);k=N.noise(p,.35,1);c=N.ramp(n,[(.40,hexc('3f5a2c')),(.50,hexc('5d7a3a')),(.53,hexc('c2407a')),(.62,hexc('e37aa6'))],'CONSTANT');d=N.ramp(n,[(.40,hexc('3f5a2c')),(.50,hexc('5d7a3a')),(.53,hexc('f2ede2')),(.62,hexc('f0c94a'))],'CONSTANT')
    N.out(N.pbr(N.mix(N.math('GREATER_THAN',k,.5),c,d),.8,0,N.bump(n,.9,.12)))
@mdef('Deck_Timber')
def _(N,m): N.out(N.tex('oak_veneer_01',1.8,val=.85,sat=.8))
@mdef('Mall_Roof')
def _(N,m):
    u=N.n('ShaderNodeSeparateXYZ',{0:N.uv()});s=N.math('LESS_THAN',N.math('PINGPONG',u.outputs[1],1/240),.00035);s2=N.math('LESS_THAN',N.math('PINGPONG',u.outputs[0],1/36),.0007)
    N.out(N.pbr(N.mix(N.math('MAXIMUM',s,s2),(.76,.75,.72),(.33,.32,.31)),.38,.25))
@mdef('Mall_Stone')
def _(N,m): N.out(N.tex('white_sandstone_blocks_02',6.,tint=(1,.95,.88)))
@mdef('Shopfront_Glow')
def _(N,m):
    r=N.n('ShaderNodeNewGeometry').outputs['Random Per Island'];c=N.ramp(r,[(0,hexc('ffca8f')),(.4,hexc('ffe6c7')),(.7,hexc('dfeaff')),(1,hexc('ffd2a8'))]);t=N.noise(N.pos(),1.1,4,.7)
    N.out(N.n('ShaderNodeEmission',{'Color':c,'Strength':N.math('MULTIPLY',N.math('POWER',t,2),6)}))
@mdef('Plaza_GoldStone')
def _(N,m): N.out(N.tex('large_floor_tiles_02',4.2,tint=(1,.78,.50),val=1.1,rough=(.05,.6)))
