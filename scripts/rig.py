"""World, sun, cameras and render settings."""
from common import *
_G=[]
def gpu():
    if _G: return
    _G.append(1)
    p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
    for d in p.devices: d.use=(d.type=='METAL')
    bpy.context.scene.cycles.device='GPU'
def put(o,**k):
    """write only what differs: any write tags the whole scene for a ~45 s re-sync"""
    for a,v in k.items():
        c=getattr(o,a)
        if (abs(c-v)>1e-6 if isinstance(v,float) else c!=v): setattr(o,a,v)
def settings(w,h,spp=64,noise=.02):
    s=bpy.context.scene;put(s.render,engine='CYCLES',resolution_x=w,resolution_y=h,resolution_percentage=100,use_persistent_data=True);gpu()
    put(s.cycles,samples=spp,use_adaptive_sampling=True,adaptive_threshold=float(noise),use_denoising=True,denoiser='OPENIMAGEDENOISE',denoising_use_gpu=True,denoising_input_passes='RGB_ALBEDO_NORMAL',
        max_bounces=10,diffuse_bounces=3,glossy_bounces=5,transmission_bounces=6,transparent_max_bounces=24,sample_clamp_indirect=6.0,caustics_reflective=False,caustics_refractive=False,use_light_tree=True)
    put(s.view_settings,view_transform='AgX',look='AgX - Medium High Contrast');put(s.render.image_settings,file_format='PNG')
# file, measured sun azimuth in the panorama, aerial-perspective colour
SKY={'day':('kloofendal_48d_partly_cloudy_puresky',145.7,(.52,.58,.68)),'golden':('table_mountain_2_puresky',130.3,(.56,.58,.52)),'blue':('qwantani_dusk_2_puresky',140.3,(.52,.47,.68)),
     'sunset':('kloppenheim_06_puresky',139.4,(.95,.78,.66)),'dusk':('belfast_sunset_puresky',142.2,(1.5,.95,.85))}
def sky(kind,sun_az=245,strength=1.0,haze=11000,hz=1.0):
    """turn the photographed sky so its sun stands at compass-math azimuth sun_az."""
    rot_deg=SKY[kind][1]-sun_az;g=haze_group();dv=g.nodes['D'].outputs[0];cv=g.nodes['C'].outputs[0];want=(*[c*strength*hz for c in SKY[kind][2]],1)
    if abs(dv.default_value-haze)>.5: dv.default_value=haze
    if max(abs(a-b) for a,b in zip(cv.default_value,want))>1e-4: cv.default_value=want
    f=os.path.join(LIB,'hdri',SKY[kind][0]+'_8k.hdr');w=bpy.data.worlds.get('W_'+kind)
    if w and 'SKYROT' in w.node_tree.nodes: # already built: just turn it
        r=w.node_tree.nodes['SKYROT'].inputs['Rotation'];v=(0,0,math.radians(rot_deg))
        if abs(r.default_value[2]-v[2])>1e-5: r.default_value=v
        b=w.node_tree.nodes['Background'].inputs[1]
        if b.default_value!=strength: b.default_value=strength
        if bpy.context.scene.world!=w: bpy.context.scene.world=w
        return w
    w=w or bpy.data.worlds.new('W_'+kind)
    w.use_nodes=True;w.node_tree.nodes.clear();N=NT(w.node_tree)
    v=N.mapping(N.n('ShaderNodeTexCoord').outputs['Generated'],rot=(0,0,math.radians(rot_deg)))
    v.node.name='SKYROT'
    e=N.n('ShaderNodeTexEnvironment',image=bpy.data.images.load(f,check_existing=True));N.set(e.inputs[0],v)
    b=N.n('ShaderNodeBackground',{'Color':e.outputs[0],'Strength':strength});o=N.n('ShaderNodeOutputWorld');N.set(o.inputs[0],b)
    bpy.context.scene.world=w;w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=2048;return w
def haze_group():
    g=bpy.data.node_groups.get('Aerial_Perspective')
    if g: return g
    g=bpy.data.node_groups.new('Aerial_Perspective','ShaderNodeTree');g.interface.new_socket('Shader',in_out='INPUT',socket_type='NodeSocketShader');g.interface.new_socket('Shader',in_out='OUTPUT',socket_type='NodeSocketShader');N=NT(g)
    i=N.n('NodeGroupInput');o=N.n('NodeGroupOutput');d=N.n('ShaderNodeValue',name='D');d.outputs[0].default_value=11000;c=N.n('ShaderNodeRGB',name='C');c.outputs[0].default_value=(.5,.6,.7,1)
    lp=N.n('ShaderNodeLightPath');f=N.math('MULTIPLY',N.math('SUBTRACT',1,N.math('EXPONENT',N.math('MULTIPLY',N.math('POWER',N.math('DIVIDE',N.n('ShaderNodeCameraData').outputs[2],d.outputs[0]),1.6),-1))),lp.outputs[0])
    N.set(o.inputs[0],N.n('ShaderNodeMixShader',{0:f,1:i.outputs[0],2:N.n('ShaderNodeEmission',{'Color':c.outputs[0],'Strength':1.0}).outputs[0]}));return g
HAZED=('Ground','Road_Lamp','Water','Sand','Asphalt','Sidewalk','Lawn','Block_','City_','Bldg_','Tower_','Palm_','Mall_','Promenade','Garden_','Flower_','Deck_','PodiumStone','SeaWall','Canopy_','Curb','RoadPaint','Deck_')
def apply_haze():
    """distance haze as a shared node group on every exterior material"""
    g=haze_group()
    for m in bpy.data.materials:
        if not m.name.startswith(HAZED) or not m.node_tree or 'HAZE' in m.node_tree.nodes: continue
        t=m.node_tree;o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]
        if not o.inputs[0].links: continue
        src=o.inputs[0].links[0].from_socket;h=t.nodes.new('ShaderNodeGroup');h.name='HAZE';h.node_tree=g;t.links.new(src,h.inputs[0]);t.links.new(h.outputs[0],o.inputs[0])
def compact_images():
    """store the props' float EXR maps as 8-bit PNG siblings (4x less GPU memory, no visible change on props)"""
    for i in list(bpy.data.images):
        f=bpy.path.abspath(i.filepath)
        if not f.lower().endswith('.exr'): continue
        q=f[:-4]+'_8b.png'
        if not os.path.exists(q):
            n=bpy.data.images.new('tmp',i.size[0],i.size[1],alpha=False,float_buffer=False);n.colorspace_settings.name='Non-Color';a=np.empty(len(i.pixels),np.float32);i.pixels.foreach_get(a);a=a.reshape(-1,i.channels)
            b=np.ones((len(a),4),np.float32);b[:,:min(3,i.channels)]=a[:,:3]
            if i.channels<3: b[:,1]=b[:,2]=b[:,0]
            n.pixels.foreach_set(b.ravel());n.filepath_raw=q;n.file_format='PNG';n.save();bpy.data.images.remove(n)
        cs=i.colorspace_settings.name;i.filepath=q;i.reload();i.colorspace_settings.name='Non-Color' if cs!='sRGB' else cs
def cloud_sea(z0=300.,z1=455.,R=22000.):
    """volumetric marine-layer cloud deck for the above-the-clouds view (own collection, render-hidden by default)"""
    c=coll('06_CLOUD_SEA');mb=MB();mb.box((0,0,(z0+z1)/2),(2*R,2*R,z1-z0),'Cloud_Volume');o=mb.obj('Cloud_Sea',c);c.hide_render=True;c.hide_viewport=True;return c
@mdef('Cloud_Volume')
def _(N,m):
    p=N.pos();s=N.n('ShaderNodeSeparateXYZ',{0:p});big=N.noise(p,.0011,2,.5);mid=N.noise(p,.0052,5,.60)
    n=N.math('ADD',N.math('MULTIPLY',big,.75),N.math('MULTIPLY',mid,.60)) # ~.35-1.0
    top=N.math('MULTIPLY_ADD',N.math('SUBTRACT',n,.42),330.,300.) # local cloud-top height
    d=N.math('MULTIPLY',N.math('SUBTRACT',top,s.outputs[2]),.022,clamp=True)
    v=N.n('ShaderNodeVolumePrincipled',{'Color':(.99,.99,1),'Density':N.math('MULTIPLY',d,.045),'Anisotropy':.55})
    o=N.n('ShaderNodeOutputMaterial');N.set(o.inputs['Volume'],v)
LIGHTING={'Shop_Strip','Light_Warm','Light_Down','Suite_Cove','Ring_Light','Fire','Light_Lamp','Lamp_Shade'}
def light_sampling():
    """only real light fittings are sampled as lamps; signs, bulbs, windows and car lights still glow"""
    for m in bpy.data.materials: m.cycles.emission_sampling='AUTO' if m.name in LIGHTING else 'NONE'
def cam(name,loc,target,lens=35,shift=(0,0),fstop=None,focus=None,sensor=36):
    c=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,c);coll('00_CAMERAS').objects.link(o)
    o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    c.lens=lens;c.sensor_width=sensor;c.shift_x,c.shift_y=shift;c.clip_start=.05;c.clip_end=60000
    if fstop: c.dof.use_dof=True;c.dof.aperture_fstop=fstop;c.dof.focus_distance=focus or (Vector(target)-Vector(loc)).length
    return o
def render(camobj,path):
    s=bpy.context.scene;s.camera=camobj;s.render.filepath=path;bpy.ops.render.render(write_still=True)
