"""Jeddah Tower: panelised curtain wall built from the published geometry
(4.0 x 1.5 m unitised module, 3 tapered wings, 630 m sky terrace, ~1000 m spire)."""
from common import *
rng=np.random.default_rng(7)
ANG={'A':-90,'B':30,'C':150}
dirv={w:np.array([math.cos(math.radians(a)),math.sin(math.radians(a))]) for w,a in ANG.items()}
nrm={w:np.array([-d[1],d[0]]) for w,d in dirv.items()}
FH,MOD=4.0,1.5
FO=1.2                       # finished floor offset above panel joint
SUITE=(480.,488.)            # double-height sky residence, wing A
def smooth_tab(xs,ys):
    X=np.linspace(0,1000,1001);Y=np.interp(X,xs,ys);k=np.hanning(121);k/=k.sum()
    p=60;slope0=Y[1]-Y[0];slope1=Y[-1]-Y[-2]
    Z=np.r_[Y[0]-slope0*np.arange(p,0,-1),Y,Y[-1]+slope1*np.arange(1,p+1)]
    return X,np.convolve(Z,k,'valid')
VX,VY=smooth_tab([0,700,800,1000],[22,13.0,10,.40])
def L(w,z):
    z=np.asarray(z,float)
    return {'A':55-43*z/790,'B':53.5-39.5*z/655,'C':55-54.25*z/1000}[w]
def W(w,z):
    z=np.asarray(z,float)
    return np.where(z<680,10.5,10.5-10.2*(z-680)/320) if w=='C' else np.full(z.shape,10.5)
def V(z): return np.interp(z,VX,VY)
def bis(w,sg): a=math.radians(ANG[w]+60*sg); return np.array([math.cos(a),math.sin(a)])
_T=np.linspace(0,1,48)
def half_curve(w,sg,z):
    """(N,48,2) plan curve from valley (t=0) to wing corner (t=1)"""
    z=np.atleast_1d(np.asarray(z,float)); d,n,b=dirv[w],nrm[w],bis(w,sg)
    P0=L(w,z)[:,None]*d+sg*W(w,z)[:,None]*n; v=V(z)
    a=(P0@b-v)/(d@b); a=np.minimum(a,L(w,z)*.97)
    P1=P0-a[:,None]*d; Pv=v[:,None]*b
    t=_T[None,:,None]; wt=1.35
    q0,q1,q2=(1-t)**2,2*wt*t*(1-t),t**2
    return (q0*Pv[:,None]+q1*P1[:,None]+q2*P0[:,None])/(q0+q1+q2)
def half_len(w,sg,z):
    c=half_curve(w,sg,z); return np.linalg.norm(np.diff(c,axis=1),axis=2).sum(1)
_zt=np.linspace(0,1000,401)
SLEN={(w,sg):half_len(w,sg,_zt) for w in 'ABC' for sg in (-1,1)}
def S(w,sg,z): return np.interp(z,_zt,SLEN[w,sg])
def half_pos(w,sg,s,z):
    s=np.asarray(s,float);z=np.asarray(z,float);P=np.empty((len(s),2));Nn=np.empty((len(s),2))
    for i in range(0,len(s),30000):
        c=half_curve(w,sg,z[i:i+30000]);seg=np.linalg.norm(np.diff(c,axis=1),axis=2)
        cum=np.concatenate([np.zeros((len(c),1)),np.cumsum(seg,1)],1);ss=np.clip(s[i:i+30000],0,cum[:,-1])
        k=np.clip((cum<=ss[:,None]).sum(1)-1,0,46);r=np.arange(len(c))
        u=(ss-cum[r,k])/np.maximum(seg[r,k],1e-9)
        P[i:i+30000]=c[r,k]+(c[r,k+1]-c[r,k])*u[:,None]
        tg=lambda j:c[r,np.minimum(j+1,47)]-c[r,np.maximum(j-1,0)]
        T=tg(k)*(1-u[:,None])+tg(k+1)*u[:,None]; T/=np.linalg.norm(T,axis=1)[:,None]+1e-12
        Nn[i:i+30000]=np.c_[-T[:,1],T[:,0]]*sg
    return P,Nn
# --- sloped wing tops ------------------------------------------------------
ROOF={'A':(808,2.7,1.4),'B':(690,2.1,1.4)}
def roof_z(w,P):
    if w=='C': return np.full(len(P),1000.0)
    zp,kx,kl=ROOF[w];x=P@nrm[w];l=P@dirv[w];lt=L(w,zp-30)
    return zp-kx*(10.5-x)-kl*(lt-l)
ROOFMIN={'A':725,'B':628,'C':1000}
# --- bays: attach wing carries the balcony blades ---------------------------
BAYS={'CA':(('A',-1),('C',1)),'AB':(('A',1),('B',-1)),'BC':(('C',-1),('B',1))}
GROOVES=[58,150,262,372,482]; GR={'CA':17,'AB':17,'BC':0}
STACK={ # z of first blade, spacing, number of pockets, swoop
 'CA':[(88,17,3,9),(172,17,5,9),(284,16,4,8.5),(393,9.5,8,6),(503,9,5,5.5),(570,9,3,5)],
 'AB':[(80,17,3,9),(180,17,4,9),(282,12,6,7),(390,8.5,9,5.5),(505,9,7,5.5),(585,8,4,5)],
 'BC':[(78,17,4,9),(166,12,7,7),(280,17,4,9),(388,9,9,5.5),(498,9,8,5.5),(585,8,4,5)]}
F1=.64
def frac(bay,half,s,z):
    (aw,asg),(ow,osg)=BAYS[bay];Sa=S(aw,asg,z);So=S(ow,osg,z);t=Sa+So
    return np.where(half==0,(Sa-s)/t,(Sa+s)/t)
def lz(line,f): return line[0]+line[1]*np.maximum(0,1-f/F1)**2.3
def bump(f):
    x=np.clip(f/F1,0,1); return np.where(x<.16,1-(1-x/.16)**2,(np.cos(np.pi*(x-.16)/.84)+1)/2)
def D(z): return np.interp(z,[0,250,640],[5.6,5.0,3.4])
def bay_segments(bay):
    ev=[]
    for g in GROOVES: ev+=[((g,GR[bay]),'groove'),((g+1.5,GR[bay]),'n'),((g+6.5,GR[bay]),'groove'),((g+8,GR[bay]),'n')]
    for z0,dz,n,R in STACK[bay]: ev+=[((z0,R),'pocket'),((z0+dz*n,R),'n')]
    ev.sort(key=lambda e:e[0][0]); segs=[];lo=(0,0);k='n'
    for ln,nk in ev: segs.append((lo,ln,k));lo=ln;k=nk
    segs.append((lo,None,k)); return segs

class Cells:
    def __init__(s): s.r={}
    def add(s,key,a0,a1,zb0,zb1,zt0,zt1,mat,pocket=False): s.r.setdefault((key,mat,pocket),[]).append((a0,a1,zb0,zb1,zt0,zt1))
SPAN=1.6
def fill_column(C,key,a0,a1,segs,flo,ftop,pfun=None):
    """segs: list of (zlo(a0),zlo(a1),zhi(a0),zhi(a1),kind)"""
    for l0,l1,h0,h1,kind in segs:
        h0,h1=min(h0,ftop[0]),min(h1,ftop[1]);l0,l1=max(l0,flo),max(l1,flo)
        if h0<=l0+.02 and h1<=l1+.02: continue
        if kind=='groove': C.add(key,a0,a1,l0,l1,max(h0,l0),max(h1,l1),'Tower_Louver'); continue
        for r in range(int(min(l0,l1)//FH),int(max(h0,h1)//FH)+1):
            z=r*FH
            for q0,q1,m in ((z,z+SPAN,'Tower_SpandrelGlass'),(z+SPAN,z+FH,'Tower_VisionGlass')):
                b0,b1=max(q0,l0),max(q0,l1);t0,t1=min(q1,h0),min(q1,h1);b0,b1=min(b0,h0),min(b1,h1);t0,t1=max(t0,l0),max(t1,l1)
                if t0-b0<.06 and t1-b1<.06: continue
                C.add(key,a0,a1,b0,b1,max(t0,b0),max(t1,b1),m,kind=='pocket')
def build_cells():
    C=Cells()
    for bay,halves in BAYS.items():
        segs=bay_segments(bay)
        for h,(w,sg) in enumerate(halves):
            n=int(np.ceil(SLEN[w,sg].max()/MOD))
            for k in range(n):
                a0,a1=k*MOD,(k+1)*MOD
                # height where the column runs out past the tapering wing corner
                zs=_zt[SLEN[w,sg]>a0+.05]
                if len(zs)==0: continue
                zmax=zs.max()
                pt,_=half_pos(w,sg,[a0,a1],[ROOFMIN[w]]*2)
                top=[min(t,zmax) for t in roof_z(w,pt)]
                out=[]
                for lo,hi,kind in segs:
                    e=[]
                    for ln in (lo,hi):
                        for a in (a0,a1):
                            if ln is None: e.append(1001.); continue
                            f=float(frac(bay,h,min(a,float(S(w,sg,ln[0]))),ln[0])); e.append(float(lz(ln,f)))
                    out.append((e[0],e[1],e[2],e[3],kind))
                fill_column(C,('H',w,sg,bay,h),a0,a1,out,0,top)
    for w in 'ABC':
        for k in range(-7,7):
            a0,a1=k*MOD,(k+1)*MOD
            P=np.array([L(w,ROOFMIN[w])*dirv[w]+a*nrm[w] for a in (a0,a1)]);top=list(roof_z(w,P))
            if w=='C':
                am=min(abs(a0),abs(a1)); top=[min(1000,680+320*(10.5-am)/10.2)-.05]*2
            segs=[];lo=0;corner=abs(a0+a1)/2>7.4
            for g in GROOVES:
                for off in (0,6.5):
                    z=g+off+(17 if w=='A' else 0)
                    if w=='A' and not corner: continue
                    segs+=[(lo,lo,z,z,'n'),(z,z,z+1.5,z+1.5,'groove')];lo=z+1.5
            segs.append((lo,lo,1001,1001,'n'))
            fill_column(C,('E',w),a0,a1,segs,0,top)
    # inner notch walls exposed where a neighbouring wing has terminated
    for w,sg,z0 in (('A',1,ROOFMIN['B']-4),('C',-1,ROOFMIN['B']-4),('C',1,ROOFMIN['A']-4)):
        for k in range(10):
            a0,a1=k*MOD,(k+1)*MOD
            if V(z0)<=a0: break
            P=np.array([a*bis(w,sg) for a in (a0,a1)]);top=list(roof_z(w,P))
            zs=VX[VY>a0+.05];top=[min(t,zs.max()) for t in top]
            fill_column(C,('N',w,sg),a0,a1,[(z0,z0,1001,1001,'n')],z0,top)
    return C
def surf(key,a,z):
    """param -> (xy, outward normal xy)"""
    if key[0]=='H': return half_pos(key[1],key[2],a,z)
    if key[0]=='E':
        w=key[1];x=np.clip(a,-W(w,z),W(w,z));return L(w,z)[:,None]*dirv[w]+x[:,None]*nrm[w],np.tile(dirv[w],(len(a),1))
    w,sg=key[1:];b=bis(w,sg);r=np.minimum(a,V(z));n=np.array([-b[1],b[0]])*sg
    return r[:,None]*b,np.tile(n,(len(a),1))
def flip_key(key): return (key[0]=='H' and key[2]==-1) or (key[0]=='N' and key[2]==1)
def build_facade(col):
    C=build_cells();mb=MB();bl=MB();total=0
    for (key,mat,pocket),rows in C.r.items():
        R=np.array(rows);n=len(R);total+=n
        a=np.stack([R[:,0],R[:,1],R[:,1],R[:,0]],1);z=np.stack([R[:,2],R[:,3],R[:,5],R[:,4]],1)
        if key[0]=='H':
            for j in range(4): a[:,j]=np.minimum(a[:,j],S(key[1],key[2],z[:,j]))
        elif key[0]=='E': a=np.clip(a,-W(key[1],z),W(key[1],z))
        else: a=np.minimum(a,V(z))
        fw=.032; wd=np.maximum(np.abs(a[:,1]-a[:,0]),np.abs(a[:,2]-a[:,3])); ok=wd>.09;a,z=a[ok],z[ok];n=len(a)
        ca,cz=a.mean(1,keepdims=True),z.mean(1,keepdims=True)
        ia=a+np.clip(ca-a,-fw,fw);iz=z+np.clip(cz-z,-fw,fw)
        def P3(A,Z,dep):
            A,Z=A.ravel(),Z.ravel();p,nn=surf(key,A,Z);d=np.full(len(A),0.)+dep
            if pocket: d=d+D(Z)*bump(frac(key[3],key[4],A,Z))
            q=p-nn*d[:,None];return np.c_[q,Z].reshape(-1,4,3)
        O=P3(a,z,0);I=P3(ia,iz,0)
        gd=.9 if mat=='Tower_Louver' else .055
        # hand-set panel tolerance: +-3 mm per corner gives real, broken-up reflections
        jit=0 if mat=='Tower_Louver' else (rng.normal(0,.0028,(n,1))+rng.normal(0,.0028,(n,4))).ravel()
        G=P3(ia,iz,gd+jit)
        fl=flip_key(key);cm=mat;zmid=z.mean(1);insuite=np.zeros(n,bool)
        if key[0] in 'HE' and key[1]=='A': insuite=(zmid>SUITE[0]+1.7)&(zmid<SUITE[1]+1)
        def q(*c):
            X=np.stack(c,1);return X[:,::-1] if fl else X
        for j in range(4):
            k=(j+1)%4
            mb.quads(q(O[:,j],O[:,k],I[:,k],I[:,j]),'Tower_Frame');mb.quads(q(I[:,j],I[:,k],G[:,k],G[:,j]),'Tower_Frame')
        GG=q(*[G[:,j] for j in range(4)])
        if mat=='Tower_SpandrelGlass' and insuite.any(): mb.quads(GG[~insuite],mat);mb.quads(GG[insuite],'Tower_VisionGlass')
        else: mb.quads(GG,mat)
        if mat=='Tower_VisionGlass':
            pick=(rng.random(n)<.30)&~insuite
            if pick.any():
                za=iz[pick].copy();drop=rng.choice([.35,.6,.95],pick.sum())[:,None];h=za[:,2:]-za[:,:2][:,::-1]
                za[:,:2]=(za[:,2:]-h*drop)[:,::-1]
                X=P3(ia[pick],za,.28);bl.quads(X[:,::-1] if fl else X,'Tower_Blind')
    o=mb.obj('Tower_CurtainWall',col);bl.obj('Tower_Blinds',col)
    print('facade cells',total,'faces',len(o.data.polygons));return o
def bay_point(bay,f,z):
    (aw,asg),(ow,osg)=BAYS[bay];f=np.asarray(f,float);z=np.broadcast_to(np.asarray(z,float),f.shape).copy()
    Sa=S(aw,asg,z);So=S(ow,osg,z);d=f*(Sa+So);P=np.empty((len(f),2));Nn=P.copy()
    m=d<=Sa
    if m.any(): P[m],Nn[m]=half_pos(aw,asg,(Sa-d)[m],z[m])
    if (~m).any(): P[~m],Nn[~m]=half_pos(ow,osg,(d-Sa)[~m],z[~m])
    return P,Nn
def build_blades(col):
    mb=MB();gl=MB();g=np.r_[0,np.linspace(.012,1,54)]*F1*1.03
    for bay in STACK:
        rev=BAYS[bay][0][1]==-1
        for z0,dz,n,R in STACK[bay]:
            for k in range(n+1):
                z=lz((z0+k*dz,R),g);P,Nn=bay_point(bay,g,z);b=bump(g);dep=D(z)*b
                out=.95*np.sqrt(b)+.03;th=.16+(1.5 if dz>10 else .95)*b
                p=lambda off,dzv:np.c_[P+Nn*off[:,None],z+dzv]
                inner=-(dep+.5)
                prof=[p(inner,.12*b),p(out-.25,.12*b+.02),p(out-.04,.02*b),p(out,-.09*b-.02),p(out-.05,-.22*b-.05),p(out*.4-dep*.35,-th*.72),p(inner,-th)]
                G=np.stack(prof,1);mb.grid(G[:,:5],'Tower_SilverPanel',flip=rev);mb.grid(G[:,4:],'Tower_BladeSoffit',flip=rev)
                if k<n:
                    m=(b>.12);e=p(out-.22,.12*b)[m];top=e+[0,0,1.15]
                    if len(e)>3:
                        gl.grid(np.stack([e,top],1),'Clear_Glass',flip=rev);gl.tube(top,.03,'Tower_Frame',5)
    mb.obj('Tower_BalconyBlades',col);gl.obj('Tower_BalconyRails',col)
def pocket_depth(bay,f,z):
    d=np.zeros(len(f))
    for z0,dz,n,R in STACK[bay]:
        m=(z>lz((z0,R),f)-.2)&(z<lz((z0+n*dz,R),f)+.2);d=np.where(m,D(z)*bump(f),d)
    return d
KEYBAY={('A',-1):('CA',0),('C',1):('CA',1),('A',1):('AB',0),('B',-1):('AB',1),('C',-1):('BC',0),('B',1):('BC',1)}
def outline(z,inset=.35,wings='ABC',ns=16):
    pts=[]
    for w in 'ABC':
        if w not in wings or z>ROOFMIN[w]: pts.append((0,0)); continue
        for sg in (-1,1):
            s=np.linspace(0,float(S(w,sg,z)),ns);zz=np.full(ns,float(z));P,Nn=half_pos(w,sg,s,zz);bay,h=KEYBAY[w,sg]
            d=pocket_depth(bay,frac(bay,h,s,zz),float(z))+inset;Q=P-Nn*d[:,None]
            x=np.clip(Q@nrm[w],-W(w,z)+inset,W(w,z)-inset);l=np.minimum(Q@dirv[w],L(w,z)-inset);Q=l[:,None]*dirv[w]+x[:,None]*nrm[w]
            pts+=list(map(tuple,Q if sg==-1 else Q[::-1]))
    out=[]
    for p in pts:
        if not out or math.dist(p,out[-1])>.05: out.append(p)
    return out
def build_floors(col):
    sl=MB();co=MB();li=MB()
    for r in range(1,236):
        z=r*FH+FO; wings=[w for w in 'ABC' if z<ROOFMIN[w]]
        void=SUITE[0]+3<z<SUITE[1]-1;sw=[w for w in wings if not(void and w=='A')]
        if z<940: sl.prism(outline(z,wings=sw),z-.32,z,'Tower_Slab','Tower_Slab','Tower_Ceiling')
        zc=z+FH-.36
        for w in wings:
            if w=='A' and SUITE[0]<z<SUITE[1]: continue
            l1=float(L(w,z))-3.2;d,nn=dirv[w],nrm[w];rot=math.radians(ANG[w])
            if l1<6: continue
            for sg in (-1,1):
                c=d*(6+l1)/2+nn*sg*1.9;co.box((c[0],c[1],z+1.85),(l1-6,.4,3.6),'Tower_CoreWall',rot)
            for k,l in enumerate(np.arange(8,l1,9.)):
                for sg in (-1,1):
                    bay,h=KEYBAY[w,sg];att=(h==0);inp=att and any(a-1<z<a+b*n+R for a,b,n,R in STACK[bay])
                    q=3.2 if inp else 4.9;c=d*l+nn*sg*q;co.box((c[0],c[1],z+1.85),(.35,2.4 if inp else 5.6,3.6),'Tower_CoreWall',rot)
                    hu=rng.choice([1.2,2.4,3.2])
                    if rng.random()<.52 and l+4.2+hu<l1+1.5 and float(W(w,z))>8:
                        c=d*(l+4.2)+nn*sg*(3.3 if inp else 6);u,v=d*hu,nn*(.6 if inp else rng.choice([.5,1.2,2.]))
                        li.quads([[[*(c-u-v),zc],[*(c-u+v),zc],[*(c+u+v),zc],[*(c+u-v),zc]]],'Tower_RoomLight')
    sl.obj('Tower_FloorSlabs',col);co.obj('Tower_ShearWalls',col);li.obj('Tower_InteriorLights',col)
def build_roofs(col):
    mb=MB()
    for w in 'AB':
        pts=[(0,0)]+[tuple(p) for p in half_pos(w,-1,np.linspace(0,float(S(w,-1,ROOFMIN[w]+20)),12),np.full(12,ROOFMIN[w]+20.))[0]]
        pts+=[tuple(p) for p in half_pos(w,1,np.linspace(0,float(S(w,1,ROOFMIN[w]+20)),12),np.full(12,ROOFMIN[w]+20.))[0][::-1]]
        P=np.array(pts)
        for _ in range(4):
            z=roof_z(w,P);l=P@dirv[w];x=P@nrm[w];l=np.where(l>8.5,np.minimum(l,0)+L(w,z),l) if False else l
        mb.poly(np.c_[P,roof_z(w,P)-.12],'Tower_SpandrelGlass')
        # coping along the raking edge of the end wall
        xs=np.linspace(-10.5,10.5,30);Q=np.array([L(w,ROOFMIN[w])*dirv[w]+x*nrm[w] for x in xs])
        z=roof_z(w,Q);Q=np.array([float(L(w,zz))*dirv[w]+x*nrm[w] for x,zz in zip(xs,z)]);mb.tube(np.c_[Q,z],.14,'Tower_Frame',6)
    mb.tube([(0,0,985),(*(dirv['C']*.5),1000),(*(dirv['C']*.45),1007)],[.3,.16,.03],'Tower_Frame',8)
    mb.obj('Tower_WingRoofs',col)
# --- sky terrace, level 157, +630 m -----------------------------------------
TZ=630.;TR=15.5;TC=bis('A',-1)*33.0
def terrace_outline(R=TR,neck=7.2,k=9,n=220):
    b=bis('A',-1);p=np.array([-b[1],b[0]]);out=[]
    def sd(q):
        v=q-TC;c=np.linalg.norm(v)-R;l=q@b;x=q@p
        dx,dl=abs(x)-(neck+max(0,(20-l))*.9),abs(l-20)-16
        box=min(max(dx,dl),0)+math.hypot(max(dx,0),max(dl,0))
        h=max(k-abs(c-box),0)/k;return min(c,box)-h*h*k/4
    for a in np.linspace(0,2*np.pi,n,endpoint=False):
        u=np.array([math.cos(a),math.sin(a)]);lo,hi=0,60
        ts=np.linspace(3,42,150);v=[sd(TC+u*t) for t in ts];i=next((i for i,x in enumerate(v) if x>0),149)
        lo,hi=ts[max(i-1,0)],ts[i]
        for _ in range(18):
            m=(lo+hi)/2
            if sd(TC+u*m)>0: hi=m
            else: lo=m
        out.append(TC+u*lo)
    return np.array(out)
def build_terrace(col):
    mb=MB();b=bis('A',-1);p=np.array([-b[1],b[0]]);O=terrace_outline();C=O.mean(0)
    def ring(off,z):
        T=np.roll(O,-1,0)-np.roll(O,1,0);T/=np.linalg.norm(T,axis=1)[:,None];N=np.c_[T[:,1],-T[:,0]]
        return np.c_[O+N*off,np.full(len(O),z)]
    # bull-nosed silver rim
    prof=[(-1.1,TZ-.05),(-1.0,TZ+.75),(-.6,TZ+.95),(-.1,TZ+.72),(.18,TZ+.1),(.05,TZ-.7),(-.6,TZ-1.5),(-1.6,TZ-1.9),(-3.0,TZ-2.0)]
    mb.grid(np.stack([ring(*q) for q in prof],0),'Tower_SilverPanel',closev=True)
    mb.poly(ring(-1.05,TZ),'Terrace_Paving');mb.poly(ring(-2.9,TZ-2.0)[::-1],'Terrace_Soffit')
    # leaning outer balustrade
    a=[i for i in range(len(O)) if (O[i]-TC)@b>-9];a=sorted(a,key=lambda i:math.atan2(*( (O[i]-TC)@np.c_[b,p])[::-1]))
    base,top=ring(-.25,TZ+.9)[a],ring(.75,TZ+2.3)[a]
    mb.grid(np.stack([base,top],1),'Clear_Glass',flip=True);mb.tube(top,.05,'Tower_Frame',6)
    for i in range(0,len(a),4): mb.tube([base[i],top[i]],.035,'Tower_Frame',5)
    # planter ring + inner court
    def arc(r,z,a0,a1,n=80): t=np.linspace(a0,a1,n);return np.c_[TC[0]+r*np.cos(t),TC[1]+r*np.sin(t),np.full(n,z)]
    th=math.atan2(b[1],b[0])
    for a0,a1 in ((th-1.9,th-.35),(th+.35,th+1.9)):
        G=np.stack([arc(12.7,TZ,a0,a1),arc(12.7,TZ+.5,a0,a1),arc(12.5,TZ+.5,a0,a1)],0);mb.grid(G,'Tower_WhiteSoffit',False)
        G=np.stack([arc(11.1,TZ+.5,a0,a1),arc(10.9,TZ+.5,a0,a1),arc(10.9,TZ+.44,a0,a1),arc(10.4,TZ+.42,a0,a1),arc(10.4,TZ,a0,a1)],0);mb.grid(G,'Tower_WhiteSoffit',False)
        mb.grid(np.stack([arc(12.5,TZ+.42,a0,a1),arc(11.1,TZ+.42,a0,a1)],0),'Soil',False)
    # glass floor windows in underside
    for k in range(4):
        for s in (-1,1):
            t0=th+s*(.75+k*.36);t=np.linspace(t0-.14,t0+.14,8)
            q=[(TC[0]+r*math.cos(x),TC[1]+r*math.sin(x)) for r,xs in ((6.9,t),(9.4,t[::-1])) for x in xs]
            mb.prism(q,TZ-2.12,TZ-1.95,'Tower_Frame',None,'Terrace_Window')
    # structural fin: from terrace centre curving down to the valley wall
    zs=np.linspace(0,1,40);v0=float(V(585))
    edge=[]
    for t in zs:
        l=v0-4+(33-v0+10)*(t**3.6);z=TZ-38+34*min(1,t*1.06)**.8;edge.append((l,z))
    E_=np.array(edge);half=.12+1.6*np.sin(np.pi*np.clip(zs*.9,0,1));back=float(V(600))-7
    def fp(l,z,x): q=b*l+p*x;return (q[0],q[1],z)
    G=np.array([[fp(back,z,-h*2.4),fp((back+l)/2,z,-h*1.5),fp(l-.35,z,-h),fp(l,z+.1,-h*.6),fp(l,z+.1,h*.6),fp(l-.35,z,h),fp((back+l)/2,z,h*1.5),fp(back,z,h*2.4)] for (l,z),h in zip(edge,half)])
    mb.grid(G,'Tower_SilverPanel',flip=True)
    mb.obj('SkyTerrace_L157',col)
@mdef('Terrace_Paving')
def _(N,m): N.out(N.tex('large_floor_tiles_02',3.,tint=(.95,.9,.82),rough=(.1,.6)))
@mdef('Terrace_Soffit')
def _(N,m): N.out(N.pbr((.52,.55,.57),.30,.75))
@mdef('Terrace_Window')
def _(N,m): N.out(N.pbr((.45,.6,.7),.04,.3))
@mdef('Soil')
def _(N,m): N.out(N.pbr((.05,.03,.018),.95))
def build(detail=True):
    root=coll('01_TOWER');f=coll('Tower_Facade',root);s=coll('Tower_Structure',root);t=coll('Tower_SkyTerrace',root)
    build_facade(f);build_blades(f);build_roofs(f);build_terrace(t)
    if detail: build_floors(s)
