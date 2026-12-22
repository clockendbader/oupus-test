"""Three sculpted entrance canopies, cable-glass lobby walls and lobby cladding."""
from common import *
import tower as T
WINGS='ABC'
def bez(P0,P1,P2,w,t):
    t=t[:,None];a,b,c=(1-t)**2,2*w*t*(1-t),t**2;return (a*P0+b*P1+c*P2)/(a+b+c)
NS=44
def ring_pairs():
    """matching inner (tower) / outer (canopy edge) plan curves, ccw. returns inner,outer,u,wing-signed coordinate"""
    I=[];O=[];U=[]
    for w in WINGS:
        d,n=T.dirv[w],T.nrm[w]
        for sg in (-1,1):
            b=T.bis(w,sg);z=np.full(NS,18.);t=np.linspace(0,1,NS) # 0 valley ->1 corner
            Sg=float(T.S(w,sg,18));inn=T.half_pos(w,sg,(t**.8)*Sg,z)[0]
            c=d*107+sg*n*7.5;p1=d*84+sg*n*10;out=bez(b*51,p1,c,1.35,t)
            i2=np.array([T.L(w,18)*d+n*sg*x for x in np.linspace(10.5,0,8)[1:]]);o2=np.array([d*(107+2.2*(1-(x/7.5)**2))+n*sg*x for x in np.linspace(7.5,0,8)[1:]])
            ii,oo,uu=np.r_[inn,i2],np.r_[out,o2],np.r_[t,1+np.linspace(0,1,8)[1:]]
            if sg==1: ii,oo,uu=ii[::-1],oo[::-1],uu[::-1]
            if sg==1: ii,oo,uu=ii[1:],oo[1:],uu[1:]
            else: pass
            I.append(ii[:-1] if sg==1 else ii);O.append(oo[:-1] if sg==1 else oo);U.append(uu[:-1] if sg==1 else uu)
    return np.concatenate(I),np.concatenate(O),np.concatenate(U)
def sst(x): x=np.clip(x,0,1);return x*x*(3-2*x)
def top_z(u,t):
    ze=6.6+8.2*sst((1-np.minimum(u,1))*1.35);zi=21-3.5*np.minimum(u,1)**2-1.0*np.clip(u-1,0,1)
    return ze+(zi-ze)*(1-t)**2.1+1.1*np.sin(np.pi*t)*(1-np.minimum(u,1)*.4)
def thick(u,t): return .28+1.9*np.sin(np.pi*np.clip((1-t)*.62,0,1))
def surf_pt(I,O,U,i,t,bottom=False):
    p=I[i]+(O[i]-I[i])*t;z=top_z(U[i],t);return np.r_[p,z-(thick(U[i],t) if bottom else 0)]
def build(colname='Tower_Canopy'):
    col=coll(colname,coll('01_TOWER'));I,O,U=ring_pairs();n=len(I)
    ts=np.r_[np.linspace(-.12,.9,26),.95,.985]
    def lay(t,dz): return np.c_[I+(O-I)*t,top_z(U,max(t,0))+dz(t)]
    top=[lay(t,lambda t:0*U) for t in ts];bot=[lay(t,lambda t:-thick(U,max(t,0))) for t in ts]
    nose=[np.c_[I+(O-I)*1.0,top_z(U,1)-.10],np.c_[I+(O-I)*.999,top_z(U,1)-.26]]
    mb=MB();G=np.stack(top+nose+bot[::-1],0);k=len(ts)+1
    mb.grid(G[:k+1],'Canopy_Metal',closev=True);mb.grid(G[k:],'Canopy_Soffit',closev=True)
    mb.grid(np.stack([G[-1],G[0]],0),'Canopy_Soffit',closev=True)
    o=mb.obj('Canopy_Shell',col)
    import bmesh
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0008);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    # skylight slots
    cut=MB()
    # indices by wing side: valley->corner runs have U in [0,1]
    runs=[];i=0;m1=NS+7
    for w in range(3):
        base=w*(m1+m1-2);a=np.arange(base,base+NS);b=np.r_[base+2*m1-2,np.arange(base+2*m1-3,base+m1+5,-1)]
        runs+=[a,b]
    for r in runs:
        r=r%n;us=U[r]
        def at(u,t):
            k=np.interp(u,us[np.argsort(us)],np.argsort(us));k0=int(np.floor(k));k1=min(k0+1,len(r)-1);f=k-k0
            p=(I[r[k0]]+(O[r[k0]]-I[r[k0]])*t)*(1-f)+(I[r[k1]]+(O[r[k1]]-I[r[k1]])*t)*f;return np.r_[p,top_z(u,t)]
        for j in range(5):
            u0=.50+j*.085;w_=.058;t0,t1=.38+.03*j,.74-.045*j
            q=[(u0,t0),(u0+w_,t0+.02),(u0+w_+.012,t1),(u0+.012,t1-.03)]
            P=np.array([at(*x) for x in q]);c=P.mean(0);pts=[]
            for a_ in range(4): # rounded corners
                A,B,C=P[a_-1],P[a_],P[(a_+1)%4];r1=min(.9,np.linalg.norm(A-B)*.35);r2=min(.9,np.linalg.norm(C-B)*.35)
                s=B+(A-B)/np.linalg.norm(A-B)*r1;e=B+(C-B)/np.linalg.norm(C-B)*r2
                for t in np.linspace(0,1,5): pts.append((1-t)**2*s+2*t*(1-t)*B+t*t*e)
            pts=np.array(pts);cut.prism(pts,c[2]-6,c[2]+5,'Canopy_Soffit','Canopy_Soffit','Canopy_Soffit')
    co=cut.obj('cutter',col);bm=bmesh.new();bm.from_mesh(co.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.001);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(co.data);bm.free()
    mod=o.modifiers.new('slots','BOOLEAN');mod.operation='DIFFERENCE';mod.object=co;mod.solver='EXACT';mod.use_self=True
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me;bpy.data.objects.remove(co)
    me.shade_smooth()
    try: me.set_sharp_from_angle(angle=math.radians(38))
    except Exception as e: print('sharp',e)
    print('canopy faces',len(me.polygons))
    # glazed tongues that run off each wing end, louvres, sculpted legs
    mb=MB();dl=MB()
    for w in WINGS:
        d,nn=T.dirv[w],T.nrm[w];ls=np.linspace(54.2,94,28);zz=[]
        for l in ls:
            t=(l-54.2)/(107-54.2);zz.append(float(top_z(1.5,t))+.9*(1-t)+.35+5.5*np.clip(1-t*3.2,0,1)**2.2)
        zz=np.array(zz);hw=np.linspace(8.2,5.2,28)
        X=np.linspace(-1,1,9)
        G=np.array([[np.r_[d*l+nn*x*h,z-.25*x*x] for x in X] for l,h,z in zip(ls,hw,zz)])
        mb.grid(G,'Canopy_TongueGlass',flip=True,smooth=False)
        for k in range(28): mb.tube(G[k]+[0,0,.03],.05,'Tower_Frame',5)
        for j in (0,4,8): mb.tube(G[:,j]+[0,0,.03],.09,'Tower_Frame',6)
        for sgn in (0,8):
            sk=G[:,sgn];dn=sk-[0,0,2.2];mb.grid(np.stack([sk,dn],1),'Tower_Frame',flip=(sgn==0))
        for j in range(4):
            z=22+j*1.9;L=float(T.L(w,z))+.25
            c=d*L;mb.box((c[0],c[1],z),(.5,15.5,.7),'Tower_SilverPanel',math.radians(T.ANG[w]))
        # leg: two blades leaning out from ground to nose
        for sg in (-1,1):
            A=[(86,2.2,0),(88.5,2.9,2.2),(92,4.0,4.6),(97,5.4,6.05)];G=[]
            for (l,x,z),(a,b) in zip(A,[(1.6,.45),(1.5,.4),(1.9,.4),(3.2,.35)]):
                G.append([np.r_[d*(l+da)+nn*sg*(x+dx),z] for da,dx in ((-a,-b),(a,-b),(a+.2,0),(a,b),(-a,b),(-a-.2,0))])
            mb.grid(np.array(G),'Canopy_Soffit',closev=True)
    mb.obj('Canopy_Tongues_Legs',col)
    build_lobby(col,I,O,U,runs)
    # downlights in the soffit
    rs=np.random.default_rng(3)
    for r in runs:
        for u in np.linspace(.02,.95,12):
            for t in (.28,.62,.86):
                i=r[int(u*(len(r)-1))]%n;p=surf_pt(I,O,U,i,t,True);dl.cyl((p[0],p[1],p[2]-.05),.16,.04,'Light_Down',10);a=np.linspace(0,2*np.pi,10,endpoint=False);dl.poly(np.c_[p[0]+.13*np.cos(-a),p[1]+.13*np.sin(-a),np.full(10,p[2]-.055)],'Light_Down')
    dl.obj('Canopy_Downlights',col)
def lobby_line(I,O,U,r,t): return I[r]+(O[r]-I[r])*t
def build_lobby(col,I,O,U,runs):
    gl=MB();fr=MB();st=MB();n=len(I)
    for bi,(r1,r2) in enumerate(((1,2),(3,4),(5,0))): # pairs meeting at a valley
        a,b=runs[r1]%n,runs[r2]%n;seq=np.r_[a[::-1],b[1:]] # corner..valley..corner
        seq=seq[8:-8];Ub=U[seq]
        # resample to 1.5 m
        def res(t):
            P=I[seq]+(O[seq]-I[seq])*t;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return P,s
        P0,s0=res(.50);P1,s1=res(.60);N=int(s0[-1]/1.6)
        q=np.linspace(0,1,N+1);lp=lambda P,s:np.stack([np.interp(q*s[-1],s,P[:,j]) for j in (0,1)],1)
        B,Tt=lp(P0,s0),lp(P1,s1);Uq=np.interp(q*s0[-1],s0,Ub);H=np.array([top_z(u,.6)-thick(u,.6) for u in Uq])
        rows=8;Z=np.linspace(0,1,rows+1);G=np.array([[np.r_[B[i]+(Tt[i]-B[i])*z,H[i]*z] for z in Z] for i in range(N+1)])
        mid=N//2
        for i in range(N):
            for k in range(rows):
                if k<2 and abs(i-mid)<=3: continue
                c=G[[i,i+1,i+1,i],[k,k,k+1,k+1]];m=c.mean(0);gl.quads([m+(c-m)*.985],'Lobby_Glass')
        for i in range(N+1):
            if i%2==0:
                fr.tube(G[i]+[0,0,0],.045,'Tower_Frame',5)
                inn=(I[seq].mean(0)-B[i]);inn/=np.linalg.norm(inn);g2=G[i].copy();g2[:,:2]+=inn*.5
                gl.quads([[G[i][k],g2[k],g2[k+1],G[i][k+1]] for k in range(rows)],'Lobby_Glass')
        for k in range(1,rows): fr.tube(G[:,k],.022,'Tower_Frame',4)
        for i in range(0,N+1):
            for k in range(1,rows): fr.cyl((G[i,k,0],G[i,k,1],G[i,k,2]-.05),.06,.1,'Tower_Frame',6)
        # bronze entrance portal with sliding doors
        e0,e1=B[mid-3],B[mid+4];ax=(e1-e0);ln=np.linalg.norm(ax);ax/=ln;out=np.array([ax[1],-ax[0]]);c=(e0+e1)/2
        if out@c<0: out=-out
        rot=math.atan2(ax[1],ax[0]);hh=H[mid]*2/rows
        fr.box((*(c+out*.6),hh+.1),(ln+.6,3.4,.35),'Bronze',rot)
        for x in (-ln/2,ln/2): p=c+ax*x+out*.6;fr.box((*p,hh/2),(.3,3.4,hh),'Bronze',rot)
        for x in np.linspace(-ln/2,ln/2,7)[1:-1]: p=c+ax*x;fr.box((*p,hh/2),(.08,.1,hh),'Bronze',rot)
        gl.box((*(c-ax*ln*.3),hh/2),(ln*.36,.04,hh-.2),'Lobby_Glass',rot);gl.box((*(c+ax*ln*.3),hh/2),(ln*.36,.04,hh-.2),'Lobby_Glass',rot)
        fr.box((*(c+out*.6),hh-.12),(ln*.8,.5,.04),'Light_Warm',rot)
        # stone + timber cladding on tower base inside lobby
        ii=I[seq];ctr=np.zeros(2)
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ii,axis=0),axis=1))];M_=int(s[-1]/1.2);ps=np.linspace(0,s[-1],M_+1);J=np.stack([np.interp(ps,s,ii[:,j]) for j in (0,1)],1)
        for i in range(M_):
            p,qv=J[i],J[i+1];t=(qv-p)/np.linalg.norm(qv-p);o=np.array([t[1],-t[0]]); 
            if o@(p-np.zeros(2))<0:o=-o
            mt='Lobby_Travertine' if (i//4)%3 else 'Lobby_Timber';off=.55 if mt=='Lobby_Timber' else .75
            c=(p+qv)/2+o*off;st.box((*c,9.5),(1.19,.25,19),mt,math.atan2(t[1],t[0]))
            if (i//4)%3==0 and i%4==0:
                for z in (3.4,): st.box((*(c+t*1.8+o*.16),z),(4.6,.05,.08),'Light_Warm',math.atan2(t[1],t[0]))
    gl.obj('Lobby_CableGlass',col);fr.obj('Lobby_Steel',col);st.obj('Lobby_Cladding',col)
    # lobby floor: polished stone under the canopy
    fl=MB();P=I+(O-I)*.62;fl.poly(np.c_[P,np.full(n,.06)],'Lobby_Floor');fl.obj('Lobby_Floor',col)
@mdef('Canopy_Metal')
def _(N,m):
    p=N.pos();n=N.noise(p,.25,2)
    v=N.n('ShaderNodeSeparateXYZ',{0:p});r=N.math('SQRT',N.math('ADD',N.math('POWER',v.outputs[0],2),N.math('POWER',v.outputs[1],2)))
    a=N.math('MULTIPLY',N.math('ARCTAN2',v.outputs[1],v.outputs[0]),180/math.pi)
    j=N.math('MINIMUM',N.math('MULTIPLY',N.math('PINGPONG',r,1.5),.8),N.math('MULTIPLY',N.math('PINGPONG',a,1.5),1.0))
    s=N.math('SMOOTH_MIN',N.math('MULTIPLY',j,60),1,0);seam=N.math('MINIMUM',s,1.0)
    c=N.mix(seam,(.22,.23,.24),(.80,.815,.83));N.out(N.pbr(c,N.math('MULTIPLY_ADD',n,.12,.22),.88))
@mdef('Canopy_Soffit')
def _(N,m): N.out(N.pbr((.82,.79,.73),.32,0,Coat_Weight=.25,Coat_Roughness=.15))
@mdef('Canopy_TongueGlass')
def _(N,m): N.out(coated_glass(N,(.28,.40,.44),(.85,.95,1),2.2,.01))
@mdef('Lobby_Glass')
def _(N,m): N.out(coated_glass(N,(.93,.96,.94),(1,1,1),1.5,0))
@mdef('Bronze')
def _(N,m): N.out(N.pbr((.36,.22,.11),.28,1.0))
@mdef('Light_Down')
def _(N,m): N.out(N.n('ShaderNodeEmission',{'Color':hexc('ffdfb5'),'Strength':14}))
@mdef('Light_Warm')
def _(N,m): N.out(N.n('ShaderNodeEmission',{'Color':hexc('ffd09a'),'Strength':7}))
@mdef('Lobby_Travertine')
def _(N,m):
    p=N.pos();w=N.noise(N.mapping(p,(.35,.35,3.2)),1.6,6,.62);c=N.ramp(w,[(.25,hexc('b39a78')),(.5,hexc('d6c4a6')),(.75,hexc('e9dcc6'))])
    N.out(N.pbr(c,.24,0,N.bump(w,.08,.01)))
@mdef('Lobby_Timber')
def _(N,m): N.out(N.tex('walnut_veneer',2.2,val=.62,rough=(.12,.5)))
@mdef('Lobby_Floor')
def _(N,m): N.out(N.tex('marble_01',6.,rough=(.02,.18),nst=0.0,tint=(1,.965,.9),val=1.1))
