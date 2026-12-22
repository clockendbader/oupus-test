"""Planting, people, traffic, boats and street furniture placement."""
from common import *
import retail as R_
import site_ as SI, city as CI, nature as NA, life as LI, tower as T
rg=np.random.default_rng(77)
def free(p,m=2.):
    r=np.linalg.norm(p)
    if r<125+m or not SI.on_land(p,m+2): return False
    a=math.degrees(math.atan2(p[1],p[0]))%360
    if 55<a<125 and 128<r<366+m: return False
    if np.min(np.linalg.norm(ROADPTS[:,:2]-p,axis=1)-ROADPTS[:,2])<m: return False
    if np.linalg.norm((p-np.array([-118,-58]))@np.array([[.53,.85],[-.85,.53]])/np.array([36,15]))<1.05: return False
    for q,c,rr in PRE:
        if np.linalg.norm(p-c)<rr+m and (SI.in_poly(p,q) or np.min(np.linalg.norm(q-p,axis=1))<m+3): return False
    return True
BLV=((158.5,186.5),(3.5,21.5))
def boulevard_zone(p):
    r=np.linalg.norm(p);a=(math.degrees(math.atan2(p[1],p[0]))+90)%360-90
    return 147<r<197 and any(a0-1.4<a<a1+1.4 for a0,a1 in BLV)
def boulevard(mb,A,S,pal,sh,fu,ppl,rg):
    """two curved shopping streets between the office towers: furnished shops face each other across a palm-lined walk"""
    col=bpy.data.collections['Retail'];Zc=SI.CITY;arc=SI.arcp;SEQ=[0,3,1,6,0,2,5,4,7,0];k=0
    for wi,(a0,a1) in enumerate(BLV):
        for r,sg in ((160.,1),(184.,-1)):
            n=max(3,round(r*math.radians(a1-a0)/12.));rb=r-sg*9.6
            for i in range(n):
                t0,t1=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n
                if sg<0: t0,t1=t1,t0
                P=arc(r,t0,0,1)[0];Q=arc(r,t1,0,1)[0];m,rot,L_=R_.frontage(P,Q);inst(R_.shop(SEQ[(k+wi*3)%10]),(m[0],m[1],Zc),rot,(L_/12.,1,1),col,'Boulevard_%s_%02d'%('NS'[wi],k+1));k+=1
            # floating timber-lined roof and stone enclosure
            e=math.degrees(1.3/r);ra,rb2=sorted((r+sg*2.6,rb-sg*.9));RO=np.vstack([arc(ra,a1+e,a0-e,40),arc(rb2,a0-e,a1+e,40)])[::-1]
            if True: mb.prism(CI.ccw(RO),Zc+5.75,Zc+6.15,'Tower_SilverPanel','Lawn','Lobby_Timber')
            rr=sorted((rb,r));BW=np.vstack([arc(rb-.2,a0,a1,40),arc(rb+.2,a1,a0,40)]);mb.prism(CI.ccw(BW),Zc,Zc+5.75,'PodiumStone')
            for a in (a0,a1):
                c=arc((r+rb)/2,a,0,1)[0];mb.box((*c,Zc+2.87),(9.8,.4,5.75),'PodiumStone',math.radians(a))
            for a in np.linspace(a0,a1,n*2+1): c=arc(r+sg*1.6,a,0,1)[0];mb.cyl((*c,Zc+5.72),.07,.03,'Light_Down',12)
        L=172*math.radians(a1-a0)
        for f in (np.arange(4,L-2,9.5))/L:
            a=a0+(a1-a0)*f;c=arc(172,a,0,1)[0];mb.lathe([(1.15,Zc),(1.15,Zc+.5),(1.0,Zc+.5),(1.0,Zc+.42),(.001,Zc+.42)],'PodiumStone',(*c,0),24,smooth=False);S('palm',[(*c,Zc+.4)],pal,.8,.95,seed=int(a*31)%991);S('small',[(*(c+rg.normal(0,.45,2)),Zc+.42) for _ in range(6)],sh,1.4,2.2,seed=int(a*9)%997)
            c=arc(172,a+(a1-a0)*4.7/L,0,1)[0];inst(A['bench'][0],(*c,Zc),math.radians(a)+math.pi/2,1,fu);c=arc(169.6,a+(a1-a0)*2.2/L,0,1)[0];inst(A['lamp'][0],(*c,Zc),0,1,fu)
        for _ in range(48):
            a,r=rg.uniform(a0-2,a1+2),rg.choice([rg.uniform(164.5,169),rg.uniform(174.5,179.5)]);c=arc(r,a,0,1)[0];h=math.radians(a+(90 if rg.random()<.5 else -90))+rg.normal(0,.3)
            for g in range(rg.integers(1,3)): inst((A['man']+A['woman'][:3])[rg.integers(9)],(c[0]+.8*g*math.cos(math.radians(a)),c[1]+.8*g*math.sin(math.radians(a)),Zc),h,rg.uniform(.95,1.04),ppl)
def clear_cameras(ppl,r=7.5):
    """keep figures out of the immediate foreground of every saved view"""
    import shots
    C=[shots.spec(n)[0] for n in shots.SH];k=0
    for o in list(ppl.objects):
        if any((o.location-c).length<r for c in C): bpy.data.objects.remove(o);k+=1
    print('cleared figures near cameras',k)
def build(density=1.0):
    global ROADPTS,PRE
    ROADPTS=np.vstack([np.c_[SI.resample(p[:,:2],6),np.full(len(SI.resample(p[:,:2],6)),w/2+6)] for p,w,_,_ in SI.ROADS]);PRE=[(np.vstack([SI.resample(np.vstack([P,P[:1]]),3)]),P.mean(0),np.max(np.linalg.norm(P-P.mean(0),axis=1))) for _,P,*_ in CI.PRECINCT]
    root=coll('05_LANDSCAPE_LIFE');pal=coll('Palms',root);tr=coll('Trees',root);sh=coll('Shrubs',root);ppl=coll('People',root);ca=coll('Vehicles',root);bo=coll('Boats',root);fu=coll('Street_Furniture',root)
    A=LI.assets();S=NA.scatter;arc=SI.arcp
    mb=MB()
    # promenade: double allee of date palms around the tower point, single along both precincts
    for r,o in ((151.5,0),(163,1.3)): S('palm',[(*p,SI.PROM+.55) for p in arc(r,215+o,325+o,int(110/2.95/2)*2)[::2]],pal,.9,1.1,seed=int(r))
    for r in (151.5,163):
        for p in arc(r,215+(1.3 if r>160 else 0),325+(1.3 if r>160 else 0),int(110/2.95/2)*2)[::2]: mb.lathe([(1.15,SI.PROM),(1.15,SI.PROM+.5),(1.0,SI.PROM+.5),(1.0,SI.PROM+.42),(.001,SI.PROM+.42)],'PodiumStone',(*p,0),20,smooth=False);S('small',[(*(p+rg.normal(0,.45,2)),SI.PROM+.42) for _ in range(5)],sh,1.6,2.4,seed=int(abs(p[0])*9))
    I=SI.INNER;M=SI.MAIN;N=SI.normals(M);dist=np.linalg.norm(M,axis=1)
    k=[i for i in range(0,len(M),2) if (abs(M[i,0])<900 and dist[i]<1500) and not (dist[i]<174 and M[i,1]<-85)]
    S('palm',[(*(M[i]+N[i]*7),SI.PROM) for i in k if dist[i]<520],pal,.85,1.15,seed=5);S('palm_lo',[(*(M[i]+N[i]*7),SI.PROM) for i in k if dist[i]>=520],pal,.85,1.2,seed=6)
    for i in range(0,len(M),4):
        if dist[i]<520: inst(A['lamp'][0],(*(M[i]+N[i]*3.2),SI.PROM),0,1,fu)
        if dist[i]<420 and i%8==0: q=M[i]+N[i]*5.0;inst(A['bench'][0],(*q,SI.PROM),math.atan2(N[i][1],N[i][0])+math.pi/2,1,fu)
    # hedge planters under the retaining wall + on the L2 terrace edge and plaza rim
    P=SI.resample(I,1.6);d=np.linalg.norm(P,axis=1);nn=SI.normals(P);w=[np.r_[P[i]-nn[i]*1.5,SI.PROM+.6] for i in range(len(P)) if d[i]<430 and not any(np.min(np.linalg.norm(r_[2]-P[i],axis=1))<7.5 for r_ in SI.RUNS) and not(d[i]<150 and P[i,1]<-60)];S('shrub',w,sh,.8,1.3,seed=9)
    for r,z,a0,a1,mat in ((134.6,SI.CITY,211,329,0),(122.6,0,212,328,0)):
        for a in np.arange(a0,a1,5.0 if r>130 else 5.45):
            p=arc(r,a+2,a+2,1)[0];inst(A['planter'][0],(*p,z),math.radians(a+92),1,fu);S('shrub',[(*(p+t),z+.5) for t in np.array([[-math.sin(math.radians(a+2)),math.cos(math.radians(a+2))]])*np.array([[-.9],[0],[.9]])],sh,.7,1.0,seed=int(a*10+r))
    # raised plaza: palms and olive trees in the forecourt between canopy noses
    for a0 in (-30,90,210):
        S('palm',[(*p,.4) for p in np.vstack([arc(100,a0-24,a0-9,4),arc(100,a0+9,a0+24,4)])],pal,.95,1.1,seed=a0+99)
        for p in np.vstack([arc(100,a0-24,a0-9,4),arc(100,a0+9,a0+24,4)]):
            mb.lathe([(1.7,0),(1.7,.45),(1.5,.45),(1.5,.36),(.001,.36)],'Plaza_DarkGranite',(*p,0),28,smooth=False);S('small',[(*(p+rg.normal(0,.65,2)),.36) for _ in range(9)],sh,1.6,2.6,seed=int(abs(p[0]*7)))
    # ring road / avenue medians and verges
    for path,wd,md,ln in SI.ROADS:
        if not md: continue
        Q=SI.resample(path,11 if md>5 else 15);Nn=SI.normals(Q)
        for i in range(2,len(Q)-2):
            r=np.linalg.norm(Q[i,:2]);
            if r>1500: continue
            if md>5: S('palm' if r<560 else 'palm_lo',[(*Q[i,:2],Q[i,2]+.25)],pal,.9,1.15,seed=i)
            for s in (-1,1):
                q=Q[i,:2]+Nn[i]*s*(wd/2+3.4)
                if SI.on_land(q,8) and (r<820 or i%2) and np.min(np.linalg.norm(ROADPTS[:,:2]-q,axis=1)-ROADPTS[:,2])>-6.5: S('palm_lo' if r>520 else 'tree',[(*q,Q[i,2]+.1)],tr if r<=520 else pal,.9,1.25 if r>520 else 1.8,seed=i*3+s)
    # precinct gardens: concentric planted bands centred on the tower
    G=0;Zc=SI.CITY;FR=[]
    def street(a): a=(a+180)%360-180;return a
    for r0 in np.arange(139,430,18.5):
        step=math.degrees(26.5/(r0+6));dp=12.8
        SL=[]
        for a0 in np.arange(-38+rg.uniform(0,3),218,step):
            w_=math.degrees(21.5/(r0+6))
            for f0,f1 in ((0,1),(0,.47),(.53,1)):
                b0,b1=a0+w_*f0,a0+w_*f1;C=np.vstack([arc(r0,b0,b1,4),arc(r0+dp,b1,b0,4)]);m_=arc(r0+dp/2,(b0+b1)/2,0,1)[0]
                if any(boulevard_zone(q) for q in C) or not all(free(q,.6) for q in np.vstack([C,m_[None]])): continue
                SL.append((b0,b1,C,m_))
                if f1-f0==1: break
        for a0,a1,C,m_ in SL:
            u=rg.random();G+=1;kind='lawn' if u<.58 else 'flowers' if u<.74 else 'grove' if u<.93 else 'pool'
            if kind=='grove': mat='Garden_Gravel'
            else: mat={'lawn':'Lawn','flowers':'Flower_Bed','pool':'Pool_Water'}[kind]
            In=m_+(C-m_)*[.965,.965];hk=.42;mb.prism(C,Zc,Zc+hk,'PodiumStone');mb.poly(np.c_[In,np.full(len(In),Zc+hk+.012)],mat)
            pt=lambda f,g_:arc(r0+dp*g_,a0+(a1-a0)*f,0,1)[0]
            if kind in('lawn','flowers'):
                S('tree',[(*pt(f+rg.normal(0,.03),g_),Zc+hk) for f in (.18,.5,.82) for g_ in ((.3,.72) if kind=='lawn' and rg.random()<.45 else (rg.uniform(.35,.65),))],tr,.75,1.15,seed=G)
                S('shrub',[(*pt(f,.10),Zc+hk) for f in np.linspace(.04,.96,14)]+[(*pt(f,.90),Zc+hk) for f in np.linspace(.04,.96,14)],sh,.75,1.15,seed=G+500)
            if kind=='grove': S('palm' if r0<330 else 'palm_lo',[(*pt(f,g_),Zc+hk) for f in (.14,.5,.86) for g_ in (.25,.75)],pal,.85,1.1,seed=G)
            q=pt(-.12,.5);inst(A['lamp'][0],(*q,Zc),0,1,fu)
            q=arc(r0-1.0,(a0+a1)/2,0,1)[0];inst(A['bench'][0],(*q,Zc),math.radians((a0+a1)/2)+math.pi/2+math.pi,1,fu)
    boulevard(mb,A,S,pal,sh,fu,ppl,rg)
    FR=[]
    while len(FR)<230:
        r=rg.uniform(132,330);a=rg.choice([rg.uniform(-30,52),rg.uniform(128,212)]);q=arc(r,a,0,1)[0]
        if free(q,.6) and ((r-139)%18.5)>13.2: FR.append((*q,a))
    for x,y,a in FR:
        for g in range(rg.integers(1,4)): inst((A['man']+A['woman'][:3])[rg.integers(9)],(x+g*.8*math.cos(a),y+g*.8*math.sin(a),Zc),rg.uniform(0,6.28),rg.uniform(.95,1.04),ppl)
    # garden petals between plaza and mall
    for a in np.r_[np.arange(35,56,4.),np.arange(125,146,4.)]:
        for r in (134,144,156,170,186): 
            p=arc(r,a+rg.uniform(-1,1),0,1)[0]
            if np.min(np.linalg.norm(ROADPTS[:,:2]-p,axis=1)-ROADPTS[:,2])>1.5: S('tree',[(*p,SI.CITY)],tr,.8,1.25,seed=int(r+a))
    # island grove and mall roof edge
    isl=np.array([-247,-289]);S('palm',[(*(isl+[rg.uniform(-38,38),rg.uniform(-24,24)]),SI.PROM+.55) for _ in range(34)],pal,.8,1.15,seed=31);S('tree',[(*(isl+[rg.uniform(-32,32),rg.uniform(-20,20)]),SI.PROM+.6) for _ in range(20)],tr,.8,1.2,seed=32)
    # sky terrace planting + visitors
    b=math.degrees(math.atan2(T.TC[1],T.TC[0]))
    for a in np.r_[np.arange(b-105,b-22,3.2),np.arange(b+22,b+106,3.2)]: p=T.TC+arc(11.8,a,0,1)[0];S('shrub',[(*p,T.TZ+.42)],sh,1.5,2.1,seed=int(a*7)%997)
    for k_,(a,r) in enumerate(((b-75,6.6),(b-38,7.4),(b+5,7.8),(b+42,7.2),(b+80,6.4))):
        q=T.TC+arc(r,a,0,1)[0];inst(A['umb'][0],(*q,T.TZ),0,1,fu);R_.prop(fu,'outdoor_table_chair_set_01',(q[0],q[1],T.TZ),k_*1.3)
    for _ in range(26):
        a,r=rg.uniform(0,360),rg.uniform(2,9.5) if rg.random()<.5 else rg.uniform(13.2,14.0);inst((A['man']+A['woman'])[rg.integers(9)],(*(T.TC+arc(r,a,0,1)[0]),T.TZ),math.radians(a+90 if r>10 else rg.uniform(0,360)),1,ppl)
    # people
    def crowd(n,f,z,run=None):
        for _ in range(n):
            p=f();K=rg.random();grp=1 if K<.4 else 2 if K<.85 else 3;h=rg.uniform(0,6.28)
            for g in range(grp): inst((A['man']+A['woman'][:3])[rg.integers(9)],(p[0]+g*.8*math.cos(h),p[1]+g*.8*math.sin(h),z),h+rg.normal(0,.2)+(0 if rg.random()<.8 else 1.5),rg.uniform(.95,1.04),ppl)
    crowd(120,lambda:arc(rg.choice([rg.uniform(141,149),rg.uniform(154,161),rg.uniform(165,170)]),rg.uniform(212,328),0,1)[0],SI.PROM)
    crowd(45,lambda:arc(rg.uniform(127,132.5),rg.uniform(212,328),0,1)[0],SI.CITY)
    crowd(70,lambda:arc(rg.uniform(56,98),rg.choice([-30,90,210])+rg.uniform(-26,26),0,1)[0],.01)
    crowd(40,lambda:arc(rg.uniform(119.3,121.5),rg.uniform(205,335),0,1)[0],.01)
    for _,_,P in SI.RUNS:
        for q,nv in zip(SI.resample(P,7),SI.normals(SI.resample(P,7))): inst((A['man']+A['woman'])[rg.integers(9)],(*(q-nv*rg.uniform(4,15)),SI.PROM),rg.uniform(0,6.28),1,ppl)
    # vehicles: drop-off loop, avenues
    H=LI.hero_cars();n=0
    for a in (-60,-51,-29,-21,-12,80,97,104,196,204,222,231,246,300): p=arc(111.5,a,0,1)[0];inst(H[n%len(H)] if n%3 else A['car'][2],(*p,.03),math.radians(a+90)+(0 if n%3==0 else -math.pi/2+math.pi),1,ca);n+=1
    for path,wd,md,ln in SI.ROADS[1:]:
        Q=SI.resample(path,4.);Nn=SI.normals(Q);lw=(wd/2-md/2)/ln
        for s in (-1,1):
            for l in range(ln):
                i=int(rg.integers(2,10))
                while i<len(Q)-2:
                    r=np.linalg.norm(Q[i,:2])
                    if r<1500 or (r<2600 and rg.random()<.35):
                        q=Q[i,:2]+Nn[i]*s*(md/2+lw*(l+.5));t=math.atan2(-Nn[i][0],Nn[i][1]);inst(A['car'][rg.integers(10)],(*q,Q[i,2]+.01),t+(0 if s>0 else math.pi),1,ca);n+=1
                    i+=int(rg.exponential(9)+3)
    # street lighting: twin-arm columns on medians, single columns on verges
    lm=MB()
    for path,wd,md,ln in SI.ROADS[1:]: # the drop-off loop is lit by the canopy
        Q=SI.resample(path,32);Nn=SI.normals(Q)
        for i in range(1,len(Q)-1):
            q,nv,z=Q[i,:2],Nn[i],Q[i,2]
            r_=np.linalg.norm(q)
            if r_>5200 or rg.random()<(r_-1500)/3000: continue
            for s in ((-1,1) if md else (0,)):
                b=q if md else q+nv*(wd/2+.6);d=nv*s if md else -nv
                if s<=0: lm.tube([(*b,z),(*b,z+9.5)],.09,'Bldg_Alu',5)
                e=b+d*2.4;lm.tube([(*b,z+9.4),(*e,z+9.9)],.05,'Bldg_Alu',4);lm.box((*e,z+9.88),(.9,.34,.10),'Road_Lamp',math.atan2(d[1],d[0]))
    lm.obj('Road_Lighting',fu)
    # boats
    for x,y,k,h in ((-62,-232,0,.3),(48,-262,0,2.9),(102,-205,0,-.5),(-128,-330,0,1.2),(18,-395,0,.1),(168,-300,0,2.2),(-300,-560,1,.8),(210,-520,1,-.6),(-520,-240,1,1.0),(-40,-640,1,.2),(-660,-560,1,.7),(-10,-205,0,-.2)): inst((A['dhow'] if k==0 else A['yacht'])[0],(x,y,SI.WATER+.12),h,1,bo)
    # marina pontoons
    for j in range(7):
        x=-420+j*0;p=SI.MAIN[np.argmin(np.linalg.norm(SI.MAIN-np.array([-345+j*-14,75+j*17]),axis=1))];nv=-SI.normals(SI.MAIN)[np.argmin(np.linalg.norm(SI.MAIN-p,axis=1))];c=p+nv*14;rot=math.atan2(nv[1],nv[0]);mb.box((*c,SI.WATER+.7),(26,2.2,.25),'Deck_Timber',rot)
        for s in (-1,1): q=p+nv*18+np.array([-nv[1],nv[0]])*s*4.;inst(A['yacht'][0],(*q,SI.WATER+.1),rot,.85,bo)
    clear_cameras(ppl);mb.obj('Planters_Lawns_Pontoons',fu);print('layout: vehicles',n,'garden panels',G,'objects',len(bpy.data.objects))
