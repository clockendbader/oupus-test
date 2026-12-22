"""Eight furnished shop units with bilingual signage, placed along the podium and promenade."""
from common import *
from common import _defs
import site_ as SI, unicodedata, nature, life
# ---- Arabic shaping: Blender lays glyphs out left-to-right without joining, so
# convert to presentation forms and reverse into visual order.
FORMS={}
for cp in range(0xFE70,0xFEFD):
    d=unicodedata.decomposition(chr(cp)).split()
    if len(d)==2: FORMS.setdefault(chr(int(d[1],16)),{})[d[0][1:-1]]=chr(cp)
def ar(t):
    out=[];t=t.replace('لا','\ue000');F=dict(FORMS);F['\ue000']={'isolated':'\ufefb','final':'\ufefc'}
    for i,c in enumerate(t):
        f=F.get(c)
        if not f: out.append(c);continue
        p=F.get(t[i-1]) if i else None;n=F.get(t[i+1]) if i+1<len(t) else None
        a=bool(p and 'initial' in p and 'final' in f);b=bool(n and 'initial' in f and 'final' in n)
        out.append(f.get('medial' if a and b else 'final' if a else 'initial' if b else 'isolated') or c)
    return ''.join(out[::-1])
FONT={'ar':'/System/Library/Fonts/GeezaPro.ttc','didot':'/System/Library/Fonts/Supplemental/Didot.ttc','futura':'/System/Library/Fonts/Supplemental/Futura.ttc','avenir':'/System/Library/Fonts/Avenir Next.ttc','optima':'/System/Library/Fonts/Optima.ttc'}
def text(s,font,size,loc,mat,col,depth=.02,align='CENTER',rot=(math.pi/2,0,0),name='Sign'):
    c=bpy.data.curves.new(name,'FONT');c.body=ar(s) if font=='ar' else s;c.font=bpy.data.fonts.load(FONT[font],check_existing=True);c.size=size;c.extrude=depth;c.align_x=align;c.resolution_u=4
    o=bpy.data.objects.new(name,c);bpy.context.scene.collection.objects.link(o);me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);bpy.data.curves.remove(c)
    me.materials.clear();me.materials.append(M(mat));o=bpy.data.objects.new(name,me);o.location=loc;o.rotation_euler=rot;col.objects.link(o);return o
def prop(col,model,loc,rot=0,scale=1,objs=None):
    """link shared-mesh copies of a library model into a collection"""
    src=lib(model);T=Matrix.Translation(loc)@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(scale,4)
    if objs: # scanned variants sit side by side in the source file: recentre on the stem
        b=[o for o in src.objects if o.name.split('.')[0] in objs];b=next((o for o in b if 'bark' in o.name),b[0]);v=np.array([(o_:=b.matrix_basis@x.co)[:] for x in b.data.vertices]);lo=v[v[:,2]<v[:,2].min()+.04*np.ptp(v[:,2])+1e-4].mean(0);T=T@Matrix.Translation((-lo[0],-lo[1],-v[:,2].min()))
    for o in src.objects:
        nm=o.name.split('.')[0]
        if objs and nm not in objs: continue
        n=o.copy();n.parent=None;n.matrix_world=T@o.matrix_basis;col.objects.link(n)
W,Dp,Ht=12.,9.5,5.6
def shell(mb,gl,frame,floor,wall,ceil='Shop_Ceiling',door=0,stall=.35):
    mb.box((0,Dp/2,-.05),(W,Dp,.1),floor);mb.box((0,Dp,Ht/2),(W,.2,Ht),wall)
    for x in (-W/2+.1,W/2-.1): mb.box((x,Dp/2,Ht/2),(.2,Dp,Ht),wall)
    mb.box((0,Dp/2,4.35),(W,Dp,.1),ceil)
    for x in (-W/2,W/2): mb.box((x,-.12,Ht/2),(1.0,.85,Ht),'PodiumStone')
    mb.box((0,-.08,Ht-.6),(W,.7,1.2),'PodiumStone');mb.box((0,-.02,4.36),(W-1,.5,.10),frame)
    xs=np.linspace(-W/2+.5,W/2-.5,9)
    for i in range(8):
        a,b=xs[i],xs[i+1];mb.box((a,.02,2.2),(.055,.12,4.4),frame)
        d=door in (i-3,i-4) if door is not None else False
        z0=0.02 if d else stall
        gl.quads([[[a+.03,.02,z0],[b-.03,.02,z0],[b-.03,.02,4.3],[a+.03,.02,4.3]]],'Shop_Glass')
        if not d: mb.box(((a+b)/2,.02,stall/2),(b-a,.14,stall),frame)
        else:
            for x in ((b-.12) if i-3==door else (a+.12),): mb.tube([(x,-.07,.85),(x,-.07,1.75)],.02,frame,6)
        mb.box(((a+b)/2,.02,3.05),(b-a,.07,.05),frame)
    mb.box((W/2-.5,.02,2.2),(.055,.12,4.4),frame)
    for y in (2.2,4.6,7.): mb.box((0,y,4.27),(W-1.6,.10,.05),'Shop_Strip')
def shelf(mb,x,y,w,h,n,mat,rot=0,d=.38,lit=True):
    c,s=math.cos(rot),math.sin(rot);R=lambda a,b:(x+a*c-b*s,y+a*s+b*c);mb.box((*R(0,.02),h/2),(w,.03,h),mat,rot)
    for a in (-w/2,w/2): mb.box((*R(a,-d/2),h/2),(.035,d,h),mat,rot)
    for i in range(n+1):
        z=.12+(h-.16)*i/n;mb.box((*R(0,-d/2),z),(w,d,.03),mat,rot)
        if lit and i>0: mb.box((*R(0,-d+.03),z-.025),(w-.08,.015,.012),'Shop_Strip',rot)
    return [(.135+(h-.16)*i/n) for i in range(n)],R
def books(mb,rg,x,y,w,h,n,rot=0):
    zs,R=shelf(mb,x,y,w,h,n,'Shop_Walnut',rot);gap=(h-.16)/n
    for z in zs:
        a=-w/2+.05
        while a<w/2-.08:
            t=rg.uniform(.018,.05);hh=min(gap-.06,rg.uniform(.2,.31));
            if rg.random()<.93: mb.box((*R(a+t/2,-.16),z+hh/2),(t*.94,.2,hh),'Book_%d'%rg.integers(6),rot)
            a+=t
def bottles(mb,rg,x,y,w,h,n,rot=0,mat='Shop_Brass'):
    zs,R=shelf(mb,x,y,w,h,n,mat,rot,.32)
    for z in zs:
        for a in np.arange(-w/2+.12,w/2-.08,.15):
            if rg.random()<.12: continue
            r=rg.uniform(.028,.05);hh=rg.uniform(.10,.2);q=R(a,-.16);m='Perfume_%d'%rg.integers(4)
            if rg.random()<.5: mb.cyl((*q,z),r,hh,m,10)
            else: mb.box((*q,z+hh/2),(r*2,r*1.3,hh),m,rot)
            mb.cyl((*q,z+hh),r*.4,.045,'Shop_Brass',8)
def pendant(mb,x,y,z,r=.22,mat='Shop_Brass'): mb.tube([(x,y,4.3),(x,y,z+.2)],.008,'Car_Trim',4);mb.lathe([(.03,.2),(r*.6,.16),(r,.0),(r*.93,.0),(r*.5,.13)],mat,(x,y,z),20);mb.lathe([(.001,-.05),(.055,-.02),(.055,.04),(.001,.07)],'Shop_Bulb',(x,y,z+.02),10)
def garments(mb,rg,x,y,w,rot,pal):
    c,s=math.cos(rot),math.sin(rot);R=lambda a,b:(x+a*c-b*s,y+a*s+b*c);mb.tube([(*R(-w/2,0),0),(*R(-w/2,0),1.65),(*R(w/2,0),1.65),(*R(w/2,0),0)],.014,'Shop_Brass',6)
    for a in np.arange(-w/2+.08,w/2-.06,.065):
        L=rg.uniform(.75,1.25);q=R(a,0);th=rg.uniform(.02,.035);P=[(.05,1.6),(.21,1.54),(.23,1.54-L*.5),(.27,1.54-L)]
        G=np.array([[(*R(a+k*th+.008*math.sin(9*z),b),z) for b in (-h_,0,h_)] for h_,z in P for k in (0,)]);mb.grid(G,pal[rg.integers(len(pal))],True)
def mannequin(mb,x,y,cl,rot=0):
    mb.cyl((x,y,.32),.26,.03,'Shop_Brass',20);mb.tube([(x,y,.33),(x,y,1.2)],.015,'Shop_Brass',6);n=24;a=np.linspace(0,2*np.pi,n,endpoint=False);S=[(.55,.27,.2),(.8,.23,.17),(1.15,.17,.125),(1.32,.135,.10),(1.5,.17,.12),(1.66,.185,.11),(1.74,.14,.09),(1.78,.06,.055)]
    mb.grid(np.array([np.c_[x+w*np.cos(a)*(1+.05*np.sin(8*a)*(z<1.1)),y+d*np.sin(a),np.full(n,z+.05)] for z,w,d in S]),cl,closev=True,flip=True);mb.lathe([(.05,0),(.045,.1),(.07,.18),(.078,.27),(.05,.36),(.001,.38)],'Shop_White',(x,y,1.82),16,1,1.15)
def table_set(col,x,y,rg,model='outdoor_table_chair_set_01',n=2):
    s=lib(model);prop(col,model,(x,y,0),rg.uniform(-.25,.25))
def shop(i):
    key='Shop_%d'%i
    if key in bpy.data.collections: return bpy.data.collections[key]
    c=bpy.data.collections.new(key);mb=MB();gl=MB();rg=np.random.default_rng(100+i);sg=lambda en,a,f,mat='Sign_Glow',s=.52:(text(en,f,s,(-1.9,-.46,Ht-.78),mat,c),text(a,'ar',s*1.5,(3.1,-.46,Ht-.80),mat,c))
    if i==0: # ---------------------------------------------------- speciality coffee
        shell(mb,gl,'Bronze','Shop_Terrazzo','Shop_Plaster',door=1);sg('QAHWA  BAHR','قهوة البحر','futura')
        mb.box((1.6,6.3,.52),(6.4,.75,1.04),'Shop_Timberslat');mb.box((1.6,6.25,1.07),(6.6,.9,.06),'Lobby_Floor');mb.box((1.6,5.9,.06),(6.4,.02,.1),'Shop_Strip')
        for x in np.arange(-1.55,4.8,.09): mb.box((x,5.905,.55),(.045,.03,.95),'Shop_Walnut')
        gl.box((-.4,6.05,1.32),(1.7,.55,.42),'Clear_Glass');mb.box((-.4,6.05,1.53),(1.7,.55,.02),'Shop_Brass')
        for x,mo,s in ((-1.0,'croissant',1),(-.75,'croissant',1),(-.5,'croissant',1),(-.1,'carrot_cake',1),(.25,'strawberry_chocolate_cake',1)): prop(c,mo,(x,6.0,1.11),rg.uniform(0,3),s)
        mb.box((2.3,6.35,1.36),(1.05,.5,.42),'Shop_Steel');mb.box((2.3,6.35,1.60),(1.1,.55,.05),'Car_Trim')
        for x in (1.95,2.3,2.65): mb.cyl((x,6.05,1.27),.035,.1,'Car_Trim',10);mb.tube([(x,6.05,1.28),(x,5.9,1.26)],.013,'Shop_Walnut',6)
        for k in range(18): mb.lathe([(.022,0),(.036,.08),(.034,.08),(.02,.01)],'Shop_White',(2.0+(k%6)*.11,6.3+(k//6)*.1,1.625),10)
        for x in (3.3,3.65): mb.cyl((x,6.35,1.1),.09,.25,'Car_Trim',14);mb.lathe([(.05,0),(.12,.25),(.001,.26)],'Shop_Amber',(x,6.35,1.35),14)
        prop(c,'CashRegister_01',(.95,6.3,1.1),math.pi,.6)
        for z in (2.0,2.5,3.0):
            mb.box((1.6,9.2,z),(6.2,.3,.045),'Shop_Walnut');mb.box((1.6,9.07,z-.03),(6.2,.015,.012),'Shop_Strip')
            for x in np.arange(-1.3,4.6,.17):
                if rg.random()<.8: r=rg.uniform(.04,.06);mb.cyl((x,9.2,z+.022),r,rg.uniform(.1,.24),('Shop_White','Shop_Amber','Shop_Brass','Book_2')[rg.integers(4)],10)
        for k in range(3): mb.box((-.2+k*1.9,9.08,3.65),(1.7,.05,.75),'Car_Trim');[text(t,'avenir',.085,(-.95+k*1.9,9.04,3.86-j*.115),'Shop_White',c,.001,'LEFT') for j,t in enumerate((('ESPRESSO        12','CORTADO        16','FLAT WHITE      18','V60 YIRGACHEFFE 24'),('SAUDI COFFEE   20','KARAK CHAI     10','ICED HIBISCUS   18','COLD BREW       22'),('CROISSANT      14','DATE CAKE       22','MUHALABIA       20','KNAFEH ROLL     24'))[k])]
        for k in range(5): pendant(mb,-1+k*1.3,6.0,2.75)
        for x,y in ((-4.2,2.2),(-1.6,1.9),(-4.2,4.9),(3.4,2.3)): table_set(c,x,y,rg)
        prop(c,'potted_plant_01',(-5.2,.9,0),0,1.35);prop(c,'pachira_aquatica_01',(5.1,1.2,0),0,1.1,('pachira_aquatica_01_leaves_d','pachira_aquatica_01_bark_d'))
        prop(c,'standing_chalkboard_01',(3.4,-1.0,0),.3)
        for x,y in ((-4.3,-2.6),(.3,-2.6),(4.7,-2.6)): prop(c,'outdoor_table_chair_set_01',(x,y,0),rg.uniform(0,3));u=bpy.data.objects.new('umb',life.assets()['umb'][1].objects[0].data);u.location=(x,y,0);c.objects.link(u)
    elif i==1: # ------------------------------------------------- fashion
        shell(mb,gl,'Shop_Brass','Lobby_Floor','Shop_White',door=0);sg('ZAHRA','زهرة','didot',s=.6);pal=['Cloth_Black','Cloth_Cream','Cloth_White','Cloth_Rose','Cloth_Sage','Cloth_Brown']
        for x in (-4.6,-3.6,3.6,4.6): mb.box((x,1.0,.16),(.9,.9,.32),'Shop_White');mannequin(mb,x,1.0,pal[rg.integers(1,6)])
        for x,y,w,r in ((-5.3,5,5.5,math.pi/2),(5.3,5,5.5,math.pi/2),(-2.4,8.8,3.4,0),(2.4,8.8,3.4,0),(0,4.0,2.2,0),(-2.6,4.8,2.2,math.pi/2),(2.6,4.8,2.2,math.pi/2)): garments(mb,rg,x,y,w,r,pal)
        prop(c,'Ottoman_01',(0,6.2,0),0,1.2);[pendant(mb,x,3,3.0,.3) for x in (-2,0,2)]
        for k in (-1,1): mb.box((k*.75,9.3,1.4),(1.0,.05,2.4),'Shop_Mirror')
    elif i==2: # ------------------------------------------------- bookshop
        shell(mb,gl,'Car_Trim','Shop_Parquet','Shop_Green',door=0);sg('BAHR BOOKS','كتب البحر','optima')
        for x in (-4.3,-2.15,0,2.15,4.3): books(mb,rg,x,9.3,2.1,3.3,9)
        for y in (3.2,5.3,7.4): books(mb,rg,-5.75,y,2.05,3.3,9,math.pi/2);books(mb,rg,5.75,y,2.05,3.3,9,-math.pi/2)
        for x,y in ((-2.4,2.6),(2.4,2.6),(-2.4,5.4),(2.4,5.4)):
            mb.box((x,y,.42),(2.0,1.0,.84),'Shop_Walnut')
            for q in range(34): z=.84+.035*rg.integers(0,5);mb.box((x+rg.uniform(-.85,.85),y+rg.uniform(-.38,.38),z+.016),(.17,.24,.032),'Book_%d'%rg.integers(6),rg.uniform(-.12,.12))
        prop(c,'mid_century_lounge_chair',(0,7.2,0),.4);prop(c,'side_table_01',(1.0,7.4,0));[pendant(mb,x,y,2.9,.26,'Shop_Green') for x in (-2.4,2.4) for y in (2.6,5.4)]
    elif i==3: # ------------------------------------------------- oud & perfume
        shell(mb,gl,'Shop_Brass','Plaza_DarkGranite','Shop_Walnut',door=1);sg('OUD  HOUSE','بيت العود','didot')
        for x in (-4.2,-1.4,1.4,4.2): bottles(mb,rg,x,9.3,2.6,3.2,7)
        for y in (3.4,6.4): bottles(mb,rg,-5.75,y,2.7,3.2,7,math.pi/2);bottles(mb,rg,5.75,y,2.7,3.2,7,-math.pi/2)
        mb.box((0,5.2,.5),(4.2,1.2,1.0),'Lobby_Travertine');mb.box((0,5.2,1.02),(4.3,1.3,.05),'Shop_Brass')
        for q in range(16): r=.05;x,y=rg.uniform(-1.9,1.9),5.2+rg.uniform(-.45,.45);mb.cyl((x,y,1.05),r,rg.uniform(.12,.3),'Perfume_%d'%rg.integers(4),12)
        for x in (-4,-1.8,4.2): mb.box((x,1.0,.55),(1.0,.6,1.1),'Lobby_Travertine');prop(c,'brass_vase_01',(x,1.0,1.1),0,.8)
        prop(c,'brass_vase_03',(1.3,5.2,1.05),0,1.2);prop(c,'modern_ceiling_lamp_01',(0,5.2,3.3))
    elif i==4: # ------------------------------------------------- jewellery
        shell(mb,gl,'Shop_Brass','Shop_Carpet','Shop_Cream',door=0);sg("LU'LU'  FINE JEWELLERY",'لؤلؤ','didot',s=.42)
        for x,y in ((-3.6,3.2),(3.6,3.2),(-3.6,6.4),(3.6,6.4),(0,7.4)):
            mb.box((x,y,.42),(2.4,.8,.84),'Shop_White');gl.box((x,y,1.02),(2.4,.8,.34),'Clear_Glass');mb.box((x,y,.85),(2.3,.7,.02),'Cloth_Black');mb.box((x,y+.36,1.18),(2.3,.02,.02),'Shop_Strip')
            for q in range(16): mb.lathe([(.022,0),(.03,.008),(.03,.018),(.022,.018)],('Shop_Gold','Shop_Steel')[rg.integers(2)],(x+rg.uniform(-1.05,1.05),y+rg.uniform(-.28,.28),.865),14)
        for x in (-4.5,-2.7,2.7,4.5): mb.box((x,.75,.55),(.5,.5,1.1),'Shop_White');gl.box((x,.75,1.35),(.5,.5,.5),'Clear_Glass');mb.lathe([(.12,0),(.09,.10),(.06,.24),(.03,.27)],'Cloth_Black',(x,.75,1.1),16);t=np.linspace(0,6.28,30,endpoint=False);mb.tube(np.c_[x+.095*np.cos(t),.75+.095*np.sin(t)-.01,1.2+.03*np.sin(t)],.011,'Shop_Gold',6,True)
        prop(c,'Chandelier_01',(0,4.6,3.2),0,1) if os.path.exists(LIB+'/models/Chandelier_01') else [pendant(mb,x,4.6,3.0,.3) for x in (-.6,0,.6)]
        for x in (-1.5,1.5): prop(c,'dining_chair_02',(x*.4,6.4,0),math.pi)
    elif i==5: # ------------------------------------------------- seafood restaurant
        shell(mb,gl,'Bronze','Shop_Parquet','Shop_Plaster',door=1);sg('SAMAK','سمك','futura',s=.6)
        for x in (-4.1,-1.4,1.4,4.1):
            for y in (2.4,5.0):
                prop(c,'round_wooden_table_01',(x,y,-.02),0,.78)
                for a in (0,1.57,3.14,4.71): prop(c,'dining_chair_02',(x+.95*math.sin(a),y-.95*math.cos(a),0),a+math.pi)
                pendant(mb,x,y,2.2,.3,'Shop_White');mb.lathe([(.05,0),(.03,.02),(.012,.05),(.012,.12),(.045,.2),(.04,.27)],'Shop_Steel',(x+.18,y+.1,.77),12);mb.lathe([(.001,0),(.13,.012),(.14,.022)],'Shop_White',(x-.2,y-.12,.77),18)
        mb.box((0,7.9,.55),(9,.7,1.1),'Shop_Green');mb.box((0,7.85,1.13),(9.2,.85,.06),'Lobby_Floor');[bottles(mb,rg,x,9.3,2.8,2.2,3,0,'Shop_Walnut') for x in (-3.,0,3.)];[prop(c,'bar_chair_round_01',(x,7.1,0)) for x in (-3.6,-2.4,-1.2,0,1.2,2.4,3.6)]
        for x in (-4.4,.1,4.6): prop(c,'outdoor_table_chair_set_01',(x,-2.5,0),rg.uniform(0,3));u=bpy.data.objects.new('umb',life.assets()['umb'][0].objects[0].data);u.location=(x,-2.5,0);c.objects.link(u)
    elif i==6: # ------------------------------------------------- dates & patisserie
        shell(mb,gl,'Shop_Brass','Shop_Terrazzo','Shop_Rose',door=0);sg('TAMR  PATISSERIE','تمر','optima')
        for x in (-3.4,3.4):
            mb.box((x,3.6,.45),(3.6,.9,.9),'Lobby_Travertine');gl.box((x,3.6,1.15),(3.6,.9,.5),'Clear_Glass');mb.box((x,3.6,1.41),(3.62,.92,.02),'Shop_Brass');mb.box((x,3.2,1.38),(3.5,.02,.015),'Shop_Strip')
            for q in range(9): prop(c,('carrot_cake','strawberry_chocolate_cake','croissant')[q%3],(x-1.5+q*.37,3.6+rg.uniform(-.15,.15),.91),rg.uniform(0,3))
        for x in (-4.2,-1.4,1.4,4.2): bottles(mb,rg,x,9.3,2.6,3.0,6)
        prop(c,'coffee_table_round_01',(0,5.8,0));prop(c,'tea_set_01',(0,5.8,.49));prop(c,'modern_arm_chair_01',(-1.6,6.2,0),1.2);prop(c,'modern_arm_chair_01',(1.6,6.2,0),-1.2);[pendant(mb,x,3.6,2.7,.2) for x in np.linspace(-4.8,4.8,8)]
    else: # ------------------------------------------------------- technology store
        shell(mb,gl,'Shop_Steel','Lobby_Floor','Shop_White',door=0,stall=.02);sg('MADAR','مدار','avenir',s=.6)
        for x in (-3.4,0,3.4):
            for y in (2.8,5.8):
                mb.box((x,y,.86),(2.4,1.1,.06),'Deck_Timber');[mb.box((x+a,y+b,.42),(.08,.08,.84),'Deck_Timber') for a in (-1.1,1.1) for b in (-.45,.45)]
                for q in range(4): qx=x-.9+q*.6;mb.box((qx,y-.2,.90),(.32,.22,.012),'Shop_Steel');mb.box((qx,y-.08,1.02),(.32,.012,.21),'Screen',0);mb.box((qx,y+.32,.93),(.08,.16,.01),'Screen')
        mb.box((0,9.25,2.3),(6.4,.08,2.6),'Screen');[mb.box((s*4.4,9.25,2.2),(1.2,.06,2.0),'Screen') for s in (-1,1)]
        for x in np.linspace(-5,5,11): mb.box((x,4.6,4.28),(.06,8.6,.03),'Shop_Strip')
    if i in (1,4,6): # fabric awnings
        G=np.array([[(x,y,z) for x in np.linspace(-W/2+.6,W/2-.6,12)] for y,z in ((-.45,4.25),(-1.9,3.55),(-1.92,3.25))]);m={1:'Cloth_Black',4:'Cloth_Cream',6:'Cloth_Terracotta'}[i];mb.grid(G,m,False,flip=True);mb.grid(G-[0,0,.02],m,False)
    mb.obj(key+'_Fitout',c);gl.obj(key+'_Glass',c);return c
def frontage(P,Q):
    P,Q=np.asarray(P[:2]),np.asarray(Q[:2]);d=Q-P;return (P+Q)/2,math.atan2(d[1],d[0]),np.linalg.norm(d)
def build():
    col=coll('Retail',coll('02_SITE'));SEQ=[0,2,5,1,3,6,4,7];k=0
    # podium: lower promenade frontage (r=137) and upper terrace frontage (r=125)
    for r,z,n,off in ((136.75,SI.PROM,24,0),(124.75,SI.CITY,22,3)):
        for i in range(n):
            a0,a1=[math.radians(210+120*(j/n)) for j in (i,i+1)];P=(r*math.cos(a0),r*math.sin(a0));Q=(r*math.cos(a1),r*math.sin(a1));m,rot,L_=frontage(P,Q)
            inst(shop(SEQ[(i+off)%8]),(m[0],m[1],z),rot,(L_/12.,1,1.0),col,'Unit_%s_%02d'%('L1' if z<-10 else 'L2',i+1))
    for ri,(_,_,P) in enumerate(SI.RUNS):
        for i in range(len(P)-1):
            m,rot,L_=frontage(P[i],P[i+1]);inst(shop(SEQ[(i*3+ri)%8]),(m[0],m[1],SI.PROM),rot,(L_/12.,1,1.04),col,'Promenade_%s_%02d'%('WE'[ri],i+1))
_c=lambda c,r=.5,m=0,**k:(lambda N,mt:N.out(N.pbr(c,r,m,**k)))
def emis(c,s): return lambda N,m:N.out(N.n('ShaderNodeEmission',{'Color':c,'Strength':s}))
for k,h in enumerate(('7a2f22','243b4a','b88a3e','2e4a38','d8cdb8','151515')): _defs['Book_%d'%k]=_c(hexc(h),.6)
for k,h in enumerate(('b5722a','7d3b18','d9b36a','4a2436')): _defs['Perfume_%d'%k]=_c(hexc(h),.06,.25)
_defs.update({'Shop_Ceiling':_c((.55,.53,.50),.7),'Shop_Strip':emis(hexc('ffe2bd'),26),'Shop_Bulb':emis(hexc('ffcf94'),40),'Sign_Glow':emis(hexc('ffe7c4'),5),'Shop_Plaster':_c(hexc('cbb99e'),.8),'Shop_White':_c((.75,.74,.72),.35),'Shop_Cream':_c(hexc('d9cbb3'),.6),'Shop_Green':_c(hexc('24392f'),.45),'Shop_Rose':_c(hexc('c79c88'),.7),
 'Shop_Brass':_c((.60,.40,.17),.24,1),'Shop_Gold':_c((1,.62,.2),.12,1),'Shop_Steel':_c((.6,.61,.62),.22,1),'Shop_Amber':_c(hexc('5c3216'),.2),'Shop_Mirror':_c((.9,.9,.9),.0,1),'Cloth_Rose':_c(hexc('b98078'),.8),'Cloth_Sage':_c(hexc('7e8b70'),.8),
 'Shop_Walnut':lambda N,m:N.out(N.tex('walnut_veneer',1.6,N.obj(),val=.9)),'Shop_Timberslat':lambda N,m:N.out(N.tex('oak_veneer_01',1.5,N.obj(),val=.8)),'Shop_Parquet':lambda N,m:N.out(N.tex('herringbone_parquet',2.4,N.obj(),val=1.1,rough=(.05,.6))),'Shop_Terrazzo':lambda N,m:N.out(N.tex('terrazzo_tiles',2.4,N.obj(),val=1.3,rough=(.02,.4))),'Shop_Carpet':lambda N,m:N.out(N.tex('poly_wool_herringbone',.6,N.obj(),tint=(.75,.62,.5)))})
@mdef('Screen')
def _(N,m): p=N.obj();a=N.noise(p,1.7,1);N.out(N.pbr((.01,.01,.01),.08,0,Emission_Color=N.ramp(a,[(.3,hexc('0b2a5c')),(.5,hexc('c4602f')),(.7,hexc('f1c27a'))]),Emission_Strength=3.))
