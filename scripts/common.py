"""Shared helpers: numpy mesh builder, collections, materials, asset import."""
import bpy, numpy as np, math, os, random
from mathutils import Matrix, Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB=os.path.join(ROOT,'library')

# ------------------------------------------------------------------ scene utils
def coll(name,parent=None):
    c=bpy.data.collections.get(name)
    if not c:
        c=bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c

class MB:
    """Batched mesh builder (tri/quad/ngon) with per-face material + uv."""
    def __init__(s): s.v=[];s.n=0;s.li=[];s.lt=[];s.mi=[];s.uv=[];s.mats=[];s.sm=[]
    def mat(s,m):
        if isinstance(m,str): m=M(m)
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def quads(s,P,m,uv=None,smooth=False):
        """P: (N,4,3)"""
        P=np.asarray(P,float).reshape(-1,4,3); N=len(P)
        if N==0: return
        s.v.append(P.reshape(-1,3)); s.li.append(np.arange(N*4)+s.n); s.n+=N*4
        s.lt.append(np.full(N,4)); s.mi.append(np.full(N,s.mat(m))); s.sm.append(np.full(N,smooth))
        s.uv.append(np.tile([[0,0],[1,0],[1,1],[0,1]],(N,1)) if uv is None else np.asarray(uv,float).reshape(-1,2))
    def poly(s,pts,m,uvscale=1.0):
        P=np.asarray(pts,float); N=len(P)
        s.v.append(P); s.li.append(np.arange(N)+s.n); s.n+=N
        s.lt.append(np.array([N])); s.mi.append(np.array([s.mat(m)])); s.uv.append(P[:,:2]*uvscale); s.sm.append(np.array([False]))
    def grid(s,P,m,smooth=True,closeu=False,closev=False,uv=None,flip=False):
        """shared-vertex grid (nu,nv,3)"""
        P=np.asarray(P,float); nu,nv=P.shape[:2]
        idx=np.arange(nu*nv).reshape(nu,nv)+s.n
        s.v.append(P.reshape(-1,3)); s.n+=nu*nv
        if closeu: idx=np.vstack([idx,idx[:1]])
        if closev: idx=np.hstack([idx,idx[:,:1]])
        a=idx[:-1,:-1];b=idx[1:,:-1];c=idx[1:,1:];d=idx[:-1,1:]
        f=np.stack([a,b,c,d],-1).reshape(-1,4)
        if flip: f=f[:,::-1]
        N=len(f)
        s.li.append(f.reshape(-1)); s.lt.append(np.full(N,4)); s.mi.append(np.full(N,s.mat(m))); s.sm.append(np.full(N,smooth))
        U,V=np.meshgrid(np.linspace(0,1,idx.shape[0]),np.linspace(0,1,idx.shape[1]),indexing='ij')
        if uv is not None: U=U*uv[0];V=V*uv[1]
        UV=np.stack([U,V],-1)
        q=np.stack([UV[:-1,:-1],UV[1:,:-1],UV[1:,1:],UV[:-1,1:]],2).reshape(-1,4,2)
        if flip: q=q[:,::-1]
        s.uv.append(q.reshape(-1,2))
    def box(s,c,d,m,rot=0,taper=1):
        """axis box centre c, dims d, z rotation rot"""
        x,y,z=[k/2 for k in d]; cs,sn=math.cos(rot),math.sin(rot)
        q=[]
        for (sx,sy,sz) in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]:
            t=taper if sz>0 else 1
            px,py=sx*x*t,sy*y*t; q.append((c[0]+px*cs-py*sn,c[1]+px*sn+py*cs,c[2]+sz*z))
        q=np.array(q); F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        dims=[(d[0],d[1]),(d[0],d[1]),(d[0],d[2]),(d[1],d[2]),(d[0],d[2]),(d[1],d[2])]
        uv=np.concatenate([np.array([[0,0],[a,0],[a,b],[0,b]]) for a,b in dims])
        s.quads(q[np.array(F)],m,uv)
    def cushion(s,c,d,m,rot=0,e=.28,tilt=0,nu=28,nv=14):
        """soft rounded block (superellipsoid): centre c, dims d, tilt about local x"""
        f=lambda t,k:np.sign(t)*np.abs(t)**k
        u=np.linspace(0,2*np.pi,nu,endpoint=False);v=np.linspace(-np.pi/2,np.pi/2,nv);U,V=np.meshgrid(u,v,indexing='ij')
        x=f(np.cos(V),e)*f(np.cos(U),e)*d[0]/2;y=f(np.cos(V),e)*f(np.sin(U),e)*d[1]/2;z=f(np.sin(V),e)*d[2]/2
        y,z=y*math.cos(tilt)-z*math.sin(tilt),y*math.sin(tilt)+z*math.cos(tilt)
        s.grid(np.stack([c[0]+x*math.cos(rot)-y*math.sin(rot),c[1]+x*math.sin(rot)+y*math.cos(rot),c[2]+z],-1),m,True,closeu=True,uv=(d[0]*2,d[2]*2))
    def prism(s,pts,z0,z1,mside,mtop=None,mbot=None,uvs=1.0):
        P=np.asarray(pts,float)[:,:2]
        ar=np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1])
        if ar<0: P=P[::-1]
        n=len(P); Q=np.roll(P,-1,0)
        a=np.c_[P,np.full(n,z0)];b=np.c_[Q,np.full(n,z0)];c=np.c_[Q,np.full(n,z1)];d=np.c_[P,np.full(n,z1)]
        L=np.r_[0,np.cumsum(np.linalg.norm(Q-P,axis=1))]
        uv=np.stack([np.c_[L[:-1],np.full(n,z0)],np.c_[L[1:],np.full(n,z0)],np.c_[L[1:],np.full(n,z1)],np.c_[L[:-1],np.full(n,z1)]],1)*uvs
        s.quads(np.stack([a,b,c,d],1),mside,uv)
        if mtop: s.poly(d,mtop,uvs)
        if mbot: s.poly(a[::-1],mbot,uvs)
    def tube(s,path,r,m,seg=8,closed=False,smooth=True):
        P=np.asarray(path,float); T=np.gradient(P,axis=0) if not closed else np.roll(P,-1,0)-np.roll(P,1,0)
        T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
        up=np.where(np.abs(T[:,2:3])>.95,[[1,0,0]],[[0,0,1]])
        A=np.cross(T,up);A/=np.linalg.norm(A,axis=1)[:,None]+1e-9;B=np.cross(T,A)
        r=np.broadcast_to(np.asarray(r,float),(len(P),))
        a=np.linspace(0,2*np.pi,seg,endpoint=False)
        G=P[:,None]+r[:,None,None]*(A[:,None]*np.cos(a)[None,:,None]+B[:,None]*np.sin(a)[None,:,None])
        s.grid(G,m,smooth,closeu=closed,closev=True)
    def lathe(s,prof,m,c=(0,0,0),seg=24,sx=1,sy=1,smooth=True):
        a=np.linspace(0,2*np.pi,seg,endpoint=False); p=np.asarray(prof,float)
        G=np.stack([c[0]+p[:,0:1]*np.cos(a)*sx,c[1]+p[:,0:1]*np.sin(a)*sy,c[2]+np.repeat(p[:,1:2],seg,1)],-1)
        s.grid(G,m,smooth,closev=True,flip=True)
    def cyl(s,c,r,h,m,seg=20,cap=True):
        s.lathe([(r,0),(r,h)],m,c,seg)
        if cap:
            a=np.linspace(0,2*np.pi,seg,endpoint=False)
            s.poly(np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a),np.full(seg,c[2]+h)],m)
    def obj(s,name,col=None):
        me=bpy.data.meshes.new(name)
        if s.n:
            V=np.concatenate(s.v);LI=np.concatenate(s.li);LT=np.concatenate(s.lt)
            me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype(np.float32).ravel())
            me.loops.add(len(LI));me.loops.foreach_set('vertex_index',LI.astype(np.int32))
            me.polygons.add(len(LT));me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(LT)[:-1]].astype(np.int32))
            for m in s.mats: me.materials.append(m)
            me.polygons.foreach_set('material_index',np.concatenate(s.mi).astype(np.int32))
            me.polygons.foreach_set('use_smooth',np.concatenate(s.sm).astype(bool))
            ul=me.uv_layers.new(name='UVMap');ul.uv.foreach_set('vector',np.concatenate(s.uv).astype(np.float32).ravel())
            me.update(calc_edges=True);me.validate()
        o=bpy.data.objects.new(name,me)
        if col is not None: (col if not isinstance(col,str) else coll(col)).objects.link(o)
        return o

def inst(src,loc,rot=0,scale=1,col=None,name=None):
    """linked-data instance; src may be an object or a collection."""
    if isinstance(src,bpy.types.Collection):
        o=bpy.data.objects.new(name or src.name+'_i',None);o.instance_type='COLLECTION';o.instance_collection=src;o.empty_display_size=.2
    else: o=bpy.data.objects.new(name or src.name+'_i',src.data)
    o.location=loc;o.rotation_euler=(0,0,rot) if not hasattr(rot,'__len__') else rot
    o.scale=(scale,)*3 if not hasattr(scale,'__len__') else scale
    (coll(col) if isinstance(col,str) else col).objects.link(o); return o

# ------------------------------------------------------------------ materials
_defs={}
def mdef(name):
    def d(f): _defs[name]=f; return f
    return d
def M(name):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True
    m.node_tree.nodes.clear(); N=NT(m.node_tree)
    if name in _defs: _defs[name](N,m)
    elif name.startswith('flat_'):
        h=name.split('_')[1]; r=float(name.split('_')[2])/100 if name.count('_')>1 else .5
        met=1.0 if name.endswith('_metal') else 0.0
        c=[srgb(int(h[i:i+2],16)/255) for i in (0,2,4)]
        N.out(N.pbr(c,r,met)); m.diffuse_color=(*c,1)
    else: raise KeyError(name)
    return m
def srgb(c): return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def hexc(h): return tuple(srgb(int(h[i:i+2],16)/255) for i in (0,2,4))
class NT:
    def __init__(s,t): s.t=t
    def n(s,typ,_in=None,**k):
        x=s.t.nodes.new(typ)
        for a,b in k.items(): setattr(x,a,b)
        for a,b in (_in or {}).items(): s.set(x.inputs[a],b)
        return x
    def set(s,sock,v):
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,sock)
        elif isinstance(v,bpy.types.Node): s.t.links.new(v.outputs[0],sock)
        else:
            if hasattr(v,'__len__') and sock.type=='RGBA' and len(v)==3: v=(*v,1)
            sock.default_value=v
    def math(s,op,a,b=0,c=None,clamp=False):
        x=s.t.nodes.new('ShaderNodeMath');x.operation=op;x.use_clamp=clamp
        s.set(x.inputs[0],a);s.set(x.inputs[1],b)
        if c is not None: s.set(x.inputs[2],c)
        return x.outputs[0]
    def mix(s,f,a,b,blend='MIX'):
        x=s.t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type=blend
        s.set(x.inputs[0],f);s.set(x.inputs[6],a);s.set(x.inputs[7],b);return x.outputs[2]
    def ramp(s,f,stops,interp='LINEAR'):
        x=s.t.nodes.new('ShaderNodeValToRGB');s.set(x.inputs[0],f);r=x.color_ramp;r.interpolation=interp
        while len(r.elements)<len(stops): r.elements.new(.5)
        for e,(p,c) in zip(r.elements,stops): e.position=p;e.color=(*c,1) if hasattr(c,'__len__') else (c,c,c,1)
        return x.outputs[0]
    def pbr(s,col,rough=.5,metal=0,normal=None,**k):
        x=s.t.nodes.new('ShaderNodeBsdfPrincipled')
        s.set(x.inputs['Base Color'],col);s.set(x.inputs['Roughness'],rough);s.set(x.inputs['Metallic'],metal)
        if normal is not None: s.set(x.inputs['Normal'],normal)
        for a,b in k.items(): s.set(x.inputs[a.replace('_',' ')],b)
        return x
    def obj(s): return s.n('ShaderNodeTexCoord').outputs['Object']
    def uv(s): return s.n('ShaderNodeTexCoord').outputs['UV']
    def pos(s): return s.n('ShaderNodeNewGeometry').outputs['Position']
    def mapping(s,v,scale=(1,1,1),rot=(0,0,0)): return s.n('ShaderNodeMapping',{'Vector':v,'Scale':scale,'Rotation':rot}).outputs[0]
    def noise(s,v,scale,detail=3,rough=.5,out=0): return s.n('ShaderNodeTexNoise',{'Vector':v,'Scale':scale,'Detail':detail,'Roughness':rough}).outputs[out]
    def bump(s,h,st=.3,d=.02,normal=None):
        x=s.n('ShaderNodeBump',{'Height':h,'Strength':st,'Distance':d})
        if normal is not None: s.set(x.inputs['Normal'],normal)
        return x.outputs[0]
    def out(s,sh,disp=None):
        o=s.n('ShaderNodeOutputMaterial');s.set(o.inputs[0],sh)
        return o
    def img(s,f,vec,noncolor=False,box=False):
        im=bpy.data.images.load(f,check_existing=True)
        if noncolor: im.colorspace_settings.name='Non-Color'
        x=s.n('ShaderNodeTexImage',image=im)
        if box: x.projection='BOX';x.projection_blend=.2
        s.set(x.inputs[0],vec);return x.outputs[0]
    def tex(s,name,scale,vec=None,box=True,tint=None,rough=None,nst=1.0,val=1.0,sat=1.0,metal=0,rot=0,**k):
        """scanned pbr texture, world/box mapped. scale = metres per tile"""
        v=vec if vec is not None else s.pos()
        v=s.mapping(v,(1/scale,)*3,(0,0,rot))
        p=os.path.join(LIB,'textures',name)
        c=s.img(p+'_diff.jpg',v,box=box)
        if sat!=1 or val!=1: c=s.n('ShaderNodeHueSaturation',{'Color':c,'Saturation':sat,'Value':val}).outputs[0]
        if tint is not None: c=s.mix(1.0,c,tint,'MULTIPLY')
        r=s.img(p+'_rough.jpg',v,True,box)
        if rough is not None: r=s.math('MULTIPLY_ADD',r,rough[1],rough[0],clamp=True)
        nm=s.n('ShaderNodeNormalMap',{'Strength':nst,'Color':s.img(p+'_nor.jpg',v,True,box)}).outputs[0]
        if box: # tangent maps are invalid on box mapping: derive bump instead
            nm=s.bump(s.n('ShaderNodeRGBToBW',{'Color':s.img(p+('_disp.jpg' if os.path.exists(p+'_disp.jpg') else '_diff.jpg'),v,True,box)}).outputs[0],.35*nst,.03)
        return s.pbr(c,r,metal,nm,**k)

def coated_glass(N,tint=(.30,.40,.46),refl=(.86,.94,1.0),ior=3.0,rough=.004,opaque=None):
    f=N.n('ShaderNodeFresnel',{'IOR':ior}).outputs[0]
    g=N.n('ShaderNodeBsdfAnisotropic',{'Color':refl,'Roughness':rough})
    b=N.n('ShaderNodeBsdfTransparent',{'Color':tint}) if opaque is None else N.pbr(opaque,.35)
    return N.n('ShaderNodeMixShader',{0:f,1:b,2:g}).outputs[0]

@mdef('Tower_VisionGlass')
def _(N,m): N.out(coated_glass(N,(.34,.45,.50),(.84,.93,1.0),2.9))
@mdef('Tower_SpandrelGlass')
def _(N,m): N.out(coated_glass(N,refl=(.80,.90,.98),ior=2.9,rough=.012,opaque=(.045,.065,.085)))
@mdef('Tower_Frame')
def _(N,m): N.out(N.pbr((.42,.45,.48),.28,1.0))
@mdef('Tower_SilverPanel')
def _(N,m):
    n=N.noise(N.pos(),.35,2); N.out(N.pbr((.74,.76,.78),N.math('MULTIPLY_ADD',n,.12,.20),.92))
@mdef('Tower_WhiteSoffit')
def _(N,m): N.out(N.pbr((.80,.79,.76),.35))
@mdef('Tower_BladeSoffit')
def _(N,m): N.out(N.pbr((.80,.79,.76),.35,0,Emission_Color=(1,.80,.55,1),Emission_Strength=N.n('ShaderNodeValue',name='BLADE').outputs[0]))
@mdef('Tower_Louver')
def _(N,m): 
    z=N.n('ShaderNodeSeparateXYZ',{0:N.pos()}).outputs[2]
    w=N.math('PINGPONG',z,.12); c=N.ramp(N.math('MULTIPLY',w,8.3),[(0,.004),(1,.045)])
    N.out(N.pbr(c,.4,.6))
@mdef('Tower_Slab')
def _(N,m): N.out(N.pbr((.45,.43,.40),.6))
@mdef('Tower_Ceiling')
def _(N,m): N.out(N.pbr((.72,.71,.68),.7))
@mdef('Tower_CoreWall')
def _(N,m): N.out(N.pbr((.50,.45,.38),.55))
@mdef('Tower_Blind')
def _(N,m): N.out(N.pbr((.72,.70,.66),.8))
@mdef('Tower_RoomLight')
def _(N,m):
    r=N.n('ShaderNodeNewGeometry').outputs['Random Per Island']
    c=N.ramp(r,[(0,hexc('ffc98a')),(.5,hexc('ffdcb0')),(1,hexc('fff1dc'))])
    st=N.n('ShaderNodeValue',name='STRENGTH',label='STRENGTH');st.outputs[0].default_value=1.5
    v=N.math('MULTIPLY',st.outputs[0],N.math('MULTIPLY_ADD',N.math('FRACT',N.math('MULTIPLY',r,37.7)),.9,.35))
    N.out(N.n('ShaderNodeEmission',{'Color':c,'Strength':v}))
@mdef('Clear_Glass')
def _(N,m): N.out(coated_glass(N,(.93,.96,.95),(1,1,1),1.5,0.0))
@mdef('Shop_Glass')
def _(N,m): N.out(coated_glass(N,(.92,.95,.94),(1,1,1),1.45,0.0))

def set_value(node,val):
    for m in bpy.data.materials:
        if m.node_tree and node in m.node_tree.nodes:
            o=m.node_tree.nodes[node].outputs[0]
            if abs(o.default_value-val)>1e-6: o.default_value=val

# ------------------------------------------------------------------ library
def lib(name,pick=None,lod=None):
    """append a Poly Haven blend, join into one collection asset at origin. pick: name filter fn"""
    key='LIB_'+name+(('_'+pick.__name__) if pick else '')
    c=bpy.data.collections.get(key)
    if c: return c
    with bpy.data.libraries.load(os.path.join(LIB,'models',name,name+'.blend')) as (a,b): b.objects=list(a.objects)
    c=bpy.data.collections.new(key)
    for o in b.objects:
        if o is None: continue
        if o.type!='MESH' or (pick and not pick(o)): bpy.data.objects.remove(o); continue
        c.objects.link(o)
        for m in o.data.materials:
            if m: shrink(m)
    return c
def shrink(m): pass
