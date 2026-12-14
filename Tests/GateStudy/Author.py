"""Author a metric, free-camera courtyard with UE Geometry Script. No screen-space UVs."""
from pathlib import Path
from math import sin, cos, pi, sqrt, hypot, dist, floor, radians, atan2
import random
import unreal as u

BASE = '/Game/BenRenZaiChang/GateStudy'
LEVEL = BASE+'/Lvl_RongpuRain'
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'Verification'/'GateStudy'
source = out/'Sources'
assets = u.EditorAssetLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
levels = u.EditorLoadingAndSavingUtils
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
me = u.MaterialEditingLibrary
V = u.Vector
rng = random.Random(19841214)
rand = rng.uniform

def setp(obj, **kwargs):
    for key,value in kwargs.items():
        obj.set_editor_property(key,value)
    return obj

def load(path):
    return u.load_asset(path) if assets.does_asset_exist(path) else None

def require(ok, msg):
    if not ok:
        raise RuntimeError(str(msg))

def fetch_textures():
    maps={}
    for code,name in dict(Stone='damaged_concrete_floor', Aggregate='concrete_floor_01',
                         Tile='interior_tiles',Iron='rusty_metal_sheet',Moss='concrete_moss',
                         Bark='bark_willow_02',Wood='wood_planks',Sky='qwantani_dusk_1_puresky').items():
        for channel in (['hdri'] if code=='Sky' else ['Diffuse','nor_dx','arm']):
            tag='T1_' if code in ['Stone','Wood'] else 'T_'
            filename=tag+name+'_'+channel+('.hdr' if code=='Sky' else '.jpg')
            target=BASE+'/Textures/'+Path(filename).stem
            tex=load(target)
            if not tex:
                require((source/filename).is_file(),filename)
                task=setp(u.AssetImportTask(),filename=str(source/filename),destination_path=BASE+'/Textures',
                          automated=True,save=True)
                tools.import_asset_tasks([task])
                tex=load(target)
                require(tex, target)
            if channel=='nor_dx':
                setp(tex,compression_settings=u.TextureCompressionSettings.TC_NORMALMAP,srgb=False)
            if channel=='arm':
                setp(tex,compression_settings=u.TextureCompressionSettings.TC_MASKS,srgb=False)
            if channel=='hdri':
                require(isinstance(tex,u.TextureCube),'Sky must import as a cube')
            assets.save_loaded_asset(tex,True)
            maps[code,channel]=tex
    u.log('GATESTUDY mapped channels '+str(len(maps)))
    return maps



cache={}
def material(key):
    if key in cache:
        return cache[key]
    folder=BASE+'/Materials'
    name='M_GS_'+key
    m=load(folder+'/'+name)
    if m:
        cache[key]=m
        return m
    m=tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    require(m,name)
    setp(m,two_sided=key in ['Leaves','Sky','Grass','Bark'])
    def node(kind,x,y,**props):
        return setp(me.create_material_expression(m,getattr(u,'MaterialExpression'+kind),x,y),**props)
    def wire(src,dst,pin,channel=''):
        require(me.connect_material_expressions(src,channel,dst,pin),(key,channel,pin))
    def outp(src,prop,channel=''):
        require(me.connect_material_property(src,channel,getattr(u.MaterialProperty,'MP_'+prop)),prop)
    def mul(src,factor,y,chan='',x=-300):
        target=node('Multiply',x,y,const_b=factor)
        wire(src,target,'A',chan)
        return target
    def sample(channel,kind,y,x=-930):
        return node('TextureSample',x,y,texture=textures[base,channel],
                    sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
    def surface(primary,key):
        # Independent metric coordinates for aggregate, runoff and damp staining.
        # All modifiers act on reflectance. They never contribute emitted light.
        ground=key in ['Wet','Gravel']
        coords=('float2 p = W.xy;' if ground else
                'float isHorizontal = step(.7,abs(Nrm.z)); float2 p = lerp(float2(W.x + W.y, W.z + .019 * (W.x-W.y)),W.xy,isHorizontal);')
        weather=coords+"""
float blot = saturate((Texture2DSample(Soil, SoilSampler, p/377.).r - .034) * 17.);
float chips = saturate((Texture2DSample(Grain, GrainSampler, p/127.).r - .06)*5.);
float coat = saturate((Texture2DSample(Dirt, DirtSampler, p/271.).r - .052) * 11.);
float3 tone = Primary.rgb;
"""
        if ground:
            weather+="""
float mottling = (0.48 + .52*blot) * (.4 + 1.2*chips) * (.75 + .49*coat);
float d = min(abs(W.y+652.),abs(W.y-820.));
d = min(d, max(abs(W.y)-260.,0.)<1. ? 999. : abs(W.x-489.));
d = min(d, max(0.,length(W.xy-float2(1830.,555.))-72.));
float underBench=1.-saturate(length((W.xy-float2(1590.,517.))/float2(71.,137.)));
float damp = saturate(1.-d/96. + (coat-.58)*.7);
return tone*(1.-underBench*.74)*mottling*lerp(float3(1.16,.97,.83),float3(.4,.43,.19),damp);
"""
        elif key=='Iron' or key=='Paint':
            weather+="""
float loss = saturate((.42-blot)*3.8 + (.5-chips)*1.8 + (.44-coat)*.7);
return lerp(tone*float3(1.13,1.,.81),float3(.115,.045,.018),loss)*(.46+chips*.79);
"""
        elif key=='Leaves':
            weather+="""
float canopy = saturate((length(W.xy-float2(1700.,500.))-980.)/690.);
float3 mulch = tone*float3(1.02,.88,.61)*(.29+.73*chips+.27*coat);
return lerp(mulch, float3(.046,.071,.049)*(.19+1.43*chips)*(.39+.95*blot)*(.32+coat),canopy);
"""
        elif key=='Glass':
            weather+="""
float streak = Texture2DSample(Grain,GrainSampler,p*float2(.009,.0011)).r;
return tone*float3(1.2,1.,.73)*(.32+blot*.50+chips*.38+streak*.83);
"""
        else:
            weather+="""
float streak = saturate((Texture2DSample(Dirt, DirtSampler, p*float2(.015,.0016)).r-.043)*10.);
float grain = saturate((Texture2DSample(Grain, GrainSampler, p*float2(.028,.0023)).r-.082)*6.);
float h = W.z;
float sill = (W.x>3290. ? 288.-fmod(h+219.,288.) : 375.-h);
float drip = saturate(1.-abs(sill)/106.) + saturate(1.-abs(sill-213.)/56.)*.68*step(3290.,W.x);
float soil = saturate(1.-h/109.);
float dirt = saturate((.57-blot)*1.55+(.43-coat)*.83+(.49-chips)*.98+soil*.58);
float run = saturate((drip+.13)*((.72-streak)*1.29+(.51-grain)*1.38+.32));
float pit = saturate((dirt-.72)*6. + .55*run);
float3 color = lerp(tone, float3(.12,.068,.039)*(.52+chips), pit*.77);
color *= lerp(float3(1.05,.99,.94),float3(.31,.26,.18),max(dirt,run*.9));
return lerp(color*(1.-.71*run)*(1.-.53*soil),tone*(.41+chips*.57+blot*.25),isHorizontal);
"""
        names=['Primary','W','Soil','Grain','Dirt','Nrm']
        code=node('Custom',-180,-560,code=weather,description='Metric weathering',
                  inputs=[setp(u.CustomInput(),input_name=u.Name(n)) for n in names],
                  output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
        wire(primary,code,'Primary')
        wire(node('WorldPosition',-600,-1110),code,'W')
        wire(node('PixelNormalWS',-610,-1340),code,'Nrm')
        for j,(name,mat) in enumerate(zip(names[2:],['Stone','Aggregate','Moss'])):
            obj=node('TextureObject',-948+292*j,-880,texture=textures[mat,'Diffuse'])
            wire(obj,code,name)
        return code
    base={'Wet':'Stone','Porcelain':'Tile','Paint':'Iron','Gravel':'Aggregate',
          'Fibre':'Wood','Grass':'Moss','Leaves':'Moss','Patina':'Moss'}.get(key,key)
    if key=='Sky':
        setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT,is_sky=True)
        tex=sample('hdri','LINEAR_COLOR',0,-600)
        vec=mul(node('CameraVectorWS',-1180,0),-1.,0,x=-930)
        wire(vec,tex,'UVs')
        clouds=node('TextureObject',-620,-290,texture=textures['Stone','Diffuse'])
        horizon=node('Custom',-240,-80,description='Evening cloud layer',
                     output_type=u.CustomMaterialOutputType.CMOT_FLOAT3,
                     inputs=[setp(u.CustomInput(),input_name=u.Name(n)) for n in ['Dome','Dir','NoiseTex']],
                     code="""
float3 ray=normalize(Dir.xyz);
float2 q = ray.xy/(.45+max(0.,ray.z));
float f=Texture2DSample(NoiseTex,NoiseTexSampler,q*.72).r;
float m=Texture2DSample(NoiseTex,NoiseTexSampler,q*2.43).r;
float cloud=smoothstep(.037,.096,f*.75+m*.25);
float low=exp(-13.*abs(ray.z-.29));
float glow=pow(saturate(dot(ray,normalize(float3(.87,-.46,.3)))),15.);
float3 dusk=lerp(float3(.085,.1,.16),float3(.36,.31,.32),low);
float3 light=float3(1.,.46,.21)*low*glow;
return dusk*(.38+.78*cloud)+light*(.37+.94*cloud)+Dome.rgb*.047;
""")
        wire(tex,horizon,'Dome','RGB')
        wire(vec,horizon,'Dir')
        wire(clouds,horizon,'NoiseTex')
        outp(horizon,'EMISSIVE_COLOR')
    elif key in ['Water','Glass','Rubber']:
        v=node('VertexColor',-430,-20)
        outp(surface(v,key) if key=='Glass' else v,'BASE_COLOR')
        outp(node('Constant',-270,240,r={'Water':.143,'Glass':.315,'Rubber':.87}[key]),'ROUGHNESS')
        outp(node('Constant',-270,400,r=.23 if key=='Water' else .235),'SPECULAR')
    else:
        col=sample('Diffuse','COLOR',-520)
        normal=sample('nor_dx','NORMAL',350)
        mask=sample('arm','MASKS',0)
        tint=node('VertexColor',-930,-200)
        var=node('Multiply',-610,-390)
        wire(col,var,'A','RGB')
        wire(tint,var,'B')
        boost={'Tile':1.7,'Porcelain':1.38,'Wet':2.1,'Paint':2.8,'Leaves':2.55,
               'Wood':1.5,'Grass':1.9,'Stone':4.3,'Gravel':1.2}.get(key,1.)
        rgb=mul(var,boost,-390)
        if key in ('Leaves','Wet','Gravel','Tile','Porcelain','Paint','Iron','Stone'):
            rgb=surface(rgb,key)
        outp(rgb,'BASE_COLOR')
        wet={'Wet':.71,'Tile':.94,'Porcelain':.7,'Paint':.91,'Iron':.78,'Gravel':.78,'Leaves':.74}.get(key,1.)
        outp(mul(mask,wet,-120,'G'),'ROUGHNESS')
        if key=='Iron':
            outp(mask,'METALLIC','B')
        outp(mask,'AMBIENT_OCCLUSION','R')
        outp(normal,'NORMAL','RGB')
    require(assets.save_loaded_asset(m),name)
    cache[key]=m
    return m

def spawn(cls,label,folder,pos,rot=None):
    a=actors.spawn_actor_from_class(cls,V(*pos),rot or u.Rotator())
    a.set_actor_label(label)
    a.set_folder_path(u.Name(folder))
    return a

def view(name,pos,pitch,yaw,fov):
    a=spawn(u.CameraActor,'GS_'+name,'Cameras',pos,u.Rotator(pitch=pitch,yaw=yaw))
    c=a.get_component_by_class(u.CameraComponent)
    c.set_field_of_view(fov)
    setp(c,constrain_aspect_ratio=True,aspect_ratio=16/9)


def setup():
    global world
    world=levels.new_blank_map(False)
    require(world,'world')
    spawn(u.PlayerStart,'Outside gate','Views',(182,25,102),u.Rotator(yaw=0))
    view('Front',(0,0,166),6.15,0,75)
    view('Footing',(385,-125,79),-19,39,76)
    view('Porch',(960,-821,154),1.0,10,79)
    view('Back',(2090,-390,160),1.5,165,81)
    view('Bench',(1180,-60,143),-1.5,42,67)
    pp=spawn(u.PostProcessVolume,'Evening exposure','Lighting',(0,0,0))
    cfg=pp.get_editor_property('settings')
    for key,val in dict(auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,
            auto_exposure_apply_physical_camera_exposure=False,auto_exposure_bias=0.,
            motion_blur_amount=0.,bloom_intensity=.1,vignette_intensity=.26,
            screen_space_reflection_intensity=85.,screen_space_reflection_quality=75.).items():
        setp(cfg,**{'override_'+key:True,key:val})
    setp(pp,settings=cfg,unbound=True)
    dome=spawn(u.StaticMeshActor,'Dusk sky','Lighting',(0,0,0))
    c=dome.static_mesh_component
    c.set_static_mesh(u.load_asset('/Engine/BasicShapes/Sphere'))
    c.set_material(0,material('Sky'))
    c.set_collision_profile_name(u.Name('NoCollision'))
    setp(c,cast_shadow=False)
    dome.set_actor_scale3d(V(1800,1800,1800))
    sun=spawn(u.DirectionalLight,'Sunset','Lighting',(0,0,1400),u.Rotator(pitch=-32,yaw=46))
    c=sun.get_component_by_class(u.DirectionalLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    setp(c,intensity=2.7,light_color=u.Color(r=255,g=209,b=182,a=255),light_source_angle=9.0)
    sky=spawn(u.SkyLight,'Overcast skylight','Lighting',(0,0,1500))
    c=sky.get_component_by_class(u.SkyLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    setp(c,source_type=u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP,cubemap=textures['Sky','hdri'],
         intensity=1.06,lower_hemisphere_is_black=True,lower_hemisphere_color=u.LinearColor(.095,.08,.068,1.),
         light_color=u.Color(r=255,g=231,b=212,a=255))
    fog=spawn(u.ExponentialHeightFog,'Hill mist','Lighting',(0,0,0))
    c=fog.get_component_by_class(u.ExponentialHeightFogComponent)
    setp(c,fog_density=.03,fog_height_falloff=.09,start_distance=1800.)


# Local metric mapping, centimeters per UV repeat. A group is one editable UE actor.
batches={}
scale={'Tile':35,'Porcelain':38,'Stone':310,'Wet':260,'Gravel':120,'Iron':98,'Wood':160,
       'Moss':135,'Bark':110,'Paint':142,'Leaves':25,'Grass':46}

def shade(t,f):
    return tuple(max(.001,min(1.,v*f)) for v in t)

def mix(a,b,t):
    return tuple(v+(w-v)*t for v,w in zip(a,b))

def face(name,key,points,color,solid=True,uv=None,colors=None):
    tag=(name+'_'+key+('' if solid else '_Detail'),solid,key)
    pts,tex,cols,tri=batches.setdefault(tag,([],[],[],[]))
    n=len(pts)
    pts.extend(points)
    if uv is None:
        a,b,c,d=points
        U=dist(a,b)/scale.get(key,140)
        W=dist(a,d)/scale.get(key,140)
        u0,v0=rand(0,1),rand(0,1)
        if key in ('Tile','Porcelain'):
            u0=v0=0
        uv=[(u0,v0),(u0+U,v0),(u0+U,v0+W),(u0,v0+W)]
        if key in ('Tile','Porcelain'):
            uv=[((u+v)*.707107,(v-u)*.707107) for u,v in uv]
    tex.extend(uv)
    cols.extend(colors or [color]*len(points))
    tri.append((n,n+1,n+2))
    if len(points)==4:
        tri.append((n,n+2,n+3))

def box(name,key,p,size,tint,solid=True,angle=0):
    x,y,z=p
    l,w,h=size
    assert min(size)>0,(p,size)
    ca,sa=cos(angle),sin(angle)
    q=[(x+(i*l*ca-j*w*sa)/2,y+(i*l*sa+j*w*ca)/2,z+k*h/2)
       for k in (1,-1) for i,j in ((-1,-1),(-1,1),(1,1),(1,-1))]
    for inds,f in [((0,1,2,3),1.),((7,6,5,4),.45),((4,5,1,0),.96),
                   ((5,6,2,1),.92),((6,7,3,2),.95),((7,4,0,3),.9)]:
        face(name,key,[q[i] for i in inds],shade(tint,f),solid)

def rod(name,key,a,b,r,tint,solid=False,end=None,N=8):
    L=dist(a,b)
    x,y,z=[(k-j)/L for j,k in zip(a,b)]
    D=hypot(x,y)
    U=(-y/D,x/D,0) if D>.0001 else (1,0,0)
    W=(-z*U[1],z*U[0],x*U[1]-y*U[0])
    def ring(p,size,i):
        th=i*2*pi/N
        return tuple(v+size*(u*cos(th)+w*sin(th)) for v,u,w in zip(p,U,W))
    step=scale.get(key,120)
    du,dv=2*pi*r/(step*N),L/step
    u0,v0=rand(0,1),rand(0,1)
    for i in range(N):
        u1=u0+du
        vs=[ring(a,r,i),ring(b,end or r,i),ring(b,end or r,i+1),ring(a,r,i+1)]
        face(name,key,vs,tint,solid,[(u0,v0+dv),(u0,v0),(u1,v0),(u1,v0+dv)])
        u0=u1

def finish():
    total=0
    for (name,solid,key),(pts,uvs,cols,ids) in sorted(batches.items()):
        lo=[min(axis) for axis in zip(*pts)]
        hi=[max(axis) for axis in zip(*pts)]
        pivot=mix(lo,hi,.5)
        path=BASE+'/Meshes/SM_GS_'+name
        mat=material(key)
        require(not assets.does_asset_exist(path),'Destination occupied '+path)
        meshbuf=u.GeometryScriptSimpleMeshBuffers()
        meshbuf.vertices=[V(x-pivot[0],y-pivot[1],z-pivot[2]) for x,y,z in pts]
        meshbuf.uv0=[u.Vector2D(*p) for p in uvs]
        meshbuf.vertex_colors=[u.LinearColor(*col,1.) for col in cols]
        meshbuf.triangles=[u.IntVector(*t) for t in ids]
        dm=u.DynamicMesh()
        dm.append_buffers_to_mesh(meshbuf)
        opts=setp(u.GeometryScriptCreateNewStaticMeshAssetOptions(),enable_collision=solid,
              collision_mode=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE,enable_nanite=False,
              enable_recompute_normals=True,enable_recompute_tangents=True)
        mesh,result=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,path,opts)
        require(mesh,(name,result))
        mesh.set_material(0,mat)
        require(assets.save_loaded_asset(mesh),name)
        actor=spawn(u.StaticMeshActor,name,name.split('_')[0],pivot)
        c=actor.static_mesh_component
        c.set_static_mesh(mesh)
        c.set_material(0,mat)
        c.set_collision_profile_name(u.Name('BlockAll' if solid else 'NoCollision'))
        if key in ['Glass','Water']:
            setp(c,cast_shadow=False)
        total+=len(ids)
    require(levels.save_map(world,LEVEL),'save level')
    u.log('GATESTUDY SAVED '+str((LEVEL,len(batches),total)))


ivory=(.82,.85,.85)
mint=(.22,.48,.42)
trim=(.29,.35,.32)
dark=(.032,.022,.018)
metal=(.36,.22,.16)
iron=(.16,.125,.09)
base=(.22,.23,.16)
def elevation(x,y):
    # Broad dishing, broken by smaller ripples. The water is a separate level plane.
    s=.22*sin(.051*x+.046*y)+.14*sin(.096*y-.051*x)+.11*cos(.153*x+.131*y)
    shape=.43*cos(.021*y+.013*x+.93*sin(.017*x))+.35*sin(.033*x-.023*y-.54*cos(.039*y))
    centers=[(155,-255,79,116),(233,207,133,66),(807,45,213,139),
             (1179,-307,87,114),(1422,235,116,177),(1820,-114,215,151),
             (2283,329,152,85),(2486,-138,226,121),(2833,102,119,70)]
    low=max(0.,max(1.2-((x-a)/u)**2-((y-b)/v)**2 for a,b,u,v in centers))
    return .88+s+shape-1.31*low+max(0,abs(y)-580)*.003

def pavement():
    box('Yard_Foundation','Rubber',(1100,0,-14),(5580,3600,23),(.024,.021,.019))
    box('Yard_Pools','Water',(1150,0,-.6),(5400,2660,1.2),(.022,.019,.014),False)
    # The rainwater is below the lip of the drain.
    seams=[]
    edges=[-1550+i*200 for i in range(11)]+[485,525]+[525+i*200 for i in range(1,17)]
    for row,(x0,x1) in enumerate(zip(edges,edges[1:])):
        if x0==485:
            continue
        for j in range(-9,9):
            y1=155*(j+1)
            y0=155*j
            near=abs(y0)<1050 and -550<x0<3300
            if near and x1-x0>120:
                seams.append((x0,y0))
            group='Yard_Bay%02d'%(row//5)
            key='Wet' if rng.random()<.83 else 'Gravel'
            hue=(.64,.69,.7) if key=='Wet' else (.42,.42,.41)
            mult=rand(.84,1.12)
            hue=shade(hue,mult)
            N,M=(15,12) if near else (4,4)
            if x1-x0<80:
                N=3
            angle=rand(0,pi*2)
            a,b=cos(angle)/scale[key],sin(angle)/scale[key]
            ox,oy=rand(0,1),rand(0,1)
            g=[]
            for i in range(N+1):
                u=(x0+.48)+(x1-x0-.96)*i/N
                line=[]
                for k in range(M+1):
                    v=(y0+.48)+(y1-y0-.96)*k/M
                    border=i in (0,N) or k in (0,M)
                    x=u+rand(-.31,.31) if border else u+rand(-3,3)
                    y=v+rand(-.31,.31) if border else v+rand(-3,3)
                    z=elevation(x,y)+rand(-.16,.16)-(.25 if border else 0.)
                    edge=min(abs(y+640),abs(y-780),abs(x-495)+max(0,290-abs(y)),
                             max(0,hypot(x-1800,y-535)-75))
                    f=rand(.84,1.08)*(.85+.08*sin(x*.029+y*.033)+.06*cos(y*.027-x*.041))
                    if border:
                        f*=rand(.4,.8)
                    color=shade(mix((.23,.29,.12),hue,min(1,edge/120)),f*max(.47,min(1,(z+1.2)*.63)))
                    line.append(((x,y,z),(a*x-b*y+ox,b*x+a*y+oy),color))
                g.append(line)
            for i in range(N):
                for k in range(M):
                    q=[g[i][k],g[i][k+1],g[i+1][k+1],g[i+1][k]]
                    pts,uv,cols=zip(*q)
                    face(group,key,pts,hue,True,uv,cols)
    for sign in [-1,1]:
        box('Drain_Sill','Moss',(505,sign*856,0),(41,1100,6),base)
    box('Drain_Inset','Rubber',(505,0,.1),(39,607,.5),(.008,.007,.004))
    for x in [487,505,523]:
        box('Drain_Rails','Iron',(x,0,1),(3,605,3),iron)
    for i in range(-54,55):
        box('Drain_Lattice','Iron',(505,i*5.5,1.26),(36,2.45,2.8),shade(metal,rand(.55,1.2)))
    for x0,y0 in seams:
        if rng.random()<.18:
            for _ in range(rng.randint(1,4)):
                grass(x0+rand(-3,3),y0+rand(0,155),rand(4,13))
        if rng.random()>.32:
            continue
        x,y=x0,y0+rand(0,150)
        th=rand(-1,1)
        for i in range(rng.randint(4,14)):
            th+=rand(-.77,.77)
            X=x+rand(3,11)*cos(th)
            Y=y+rand(3,11)*sin(th)
            z,Z=elevation(x,y)+.21,elevation(X,Y)+.21
            t=rand(.12,.7)
            face('Yard_Fractures','Rubber',[(x,y-t,z),(x,y+t,z),(X,Y+t,Z),(X,Y-t,Z)],dark,False)
            x,y=X,Y
    for i in range(1830):
        x,y=rand(-260,3160),rand(-630,790)
        if i>870:
            x,y=rng.gauss(1760,160),rng.gauss(507,113)
        if i>1460:
            x,y=rand(360,800),rng.choice([-1,1])*rand(225,305)
        if 482<x<528 or abs(y)>765:
            continue
        col=rng.choice([(.87,.45,.11),(.87,.33,.1),(.91,.61,.17),(.29,.22,.17),(.36,.36,.15)])
        blade('Yard_Litter','Wood',(x,y,max(0.,elevation(x,y))+.48),rand(0,2*pi),
              rand(5.7,13),rand(1.2,3.1),rand(.05,1.8),col)

def blade(name,key,p,angle,L,w,rise,tint):
    x,y,z=p
    a,b=cos(angle),sin(angle)
    def q(d,s,h):
        return (x+d*L*a-b*s*w,y+d*L*b+a*s*w,z+rise*d+h)
    start=q(0,0,0)
    tip=q(1,0,.18*w)
    mid=q(.46,0,.38*w)
    for sign in [-1,1]:
        side=q(.46,sign,0)
        pts=[start,side,tip,mid] if sign==1 else [start,mid,tip,side]
        face(name,key,pts,shade(tint,1. if sign==1 else .78),False)

def grass(x,y,h):
    z=elevation(x,y)-.43
    for j in range(rng.randint(6,16)):
        a=rand(0,pi*2)
        s=rand(.41,1.2)*h
        p=(x+rand(-2,2),y+rand(-2,2),z)
        t=(p[0]+cos(a)*s*.28,p[1]+sin(a)*s*.28,z+s*.61)
        w=rand(.24,.86)
        pts=[p,(t[0]-w*sin(a),t[1]+w*cos(a),t[2]),(t[0]+cos(a)*s*.42,t[1]+sin(a)*s*.42,z+s*.94),
             (t[0]+w*sin(a),t[1]-w*cos(a),t[2])]
        face('Garden_Weeds','Grass',pts,shade((.51,.68,.33),rand(.45,1)),False,
             [(0,0),(.1,.6),(.2,1),(.3,.6)])


def gate():
    for side in [-1,1]:
        name='Gate_'+('West' if side<0 else 'East')
        def part(key,x,y,z,l,w,h,col=ivory,solid=True):
            box(name,key,(x,y*side,z),(l,w,h),col,solid)
        part('Tile',485,330,212,83,82,330)
        part('Moss',485,330,25,86,86,51,(.57,.52,.53))
        part('Stone',485,330,380,88,89,16,(.68,.71,.7))
        part('Stone',485,330,392,96,97,10,(.58,.58,.56))
        part('Moss',485,330,399,91,92,5,(.44,.42,.51))
        part('Tile',493,915,153,37,1090,305,(.69,.7,.68))
        part('Moss',493,915,15,39,1090,32,(.34,.3,.34))
        part('Stone',493,915,310,44,1092,11)
        for y in range(420,1440,310):
            part('Tile',493,y,163,55,43,326)
            part('Stone',493,y,328,63,55,10,(.45,.46,.47))
        # Individual torn strips, grime and chips on both returns.
        for i in range(12):
            y,z=rand(292,366),rand(24,375)
            h=rand(4,19)
            if i<7:
                z=373-h/2
            if i>8:
                z=50+h/2
            w=rand(.9,5)
            pts=[(443.25,side*v,k) for v,k in [(y,z+h*.5),(y+w,z+h*.45),(y+w*.46,z-h*.45),(y+.1,z-h*.5)]]
            face(name+'Wear','Moss',pts if side<0 else pts[::-1],(.32,.3,.36),False)
        for k in range(9):
            z=317-11*k
            w=rand(7,14)
            part('Stone',443.05-rand(.1,.65),323+rand(-2,2),z,.66,w,rand(9,14),
                 shade((.86,.26,.19) if k<=4 else (.88,.66,.45),rand(.62,1)),False)
        th=side*.19
        def local(d,z,off=0):
            return (488+cos(th)*d-sin(th)*off,side*275+sin(th)*d+cos(th)*off,z)
        def beam(d,z,l,w,h,col=iron,off=0,solid=True):
            box(name+'Leaf','Iron',local(d,z,off),(l,w,h),col,solid,th)
        beam(135,53,264,4.1,89,(.58,.77,.62))
        for z in [11,94,106,302,326]:
            beam(135,z,274,7,7,metal)
        for d in [1,270]:
            beam(d,167,8,9,325)
            beam(d,330,10,10,4)
        for i in range(1,20):
            d=i*13.5
            beam(d,212,3.7,4.7,227,shade(metal,rand(.53,1.12)))
            beam(d,315,5,6,7,iron)
            for z in [19,89,107,302]:
                beam(d,z,2.7,11,2.7,metal,solid=False)
            if i%2==0:
                beam(d,51,2,5.8,70,shade(metal,1.1))
        for z in [33,147,293]:
            part('Iron',486,283,z,17,14,9,metal)
            rod(name+'Hinge','Iron',(487,side*279,z-13),(487,side*279,z+13),6,metal,N=12)
            for zz in [z-9,z+9]:
                rod(name+'Hinge','Iron',(487,side*279,zz-2),(487,side*279,zz+2),7,iron,N=12)
        beam(250,99,38,12,4,iron,-side*6,False)
        for z in [90,107]:
            beam(250,z,4,14,4,metal,-side*7,False)
        beam(250,99,4,4,20,metal,-side*13,False)
        for i in range(46):
            grass(rand(419,542),side*rand(298,580),rand(6,22))


def frontage():
    # Local depth points into the building. Positive U follows the facade.
    def build(name,origin,theta,n,span,stories,porch):
        def pt(t,u,z):
            return origin[0]+t*cos(theta)-u*sin(theta),origin[1]+t*sin(theta)+u*cos(theta),z
        def B(key,t,y,z,l,w,h,col=ivory,solid=True,extra='',turn=0):
            box(name+extra,key,pt(t,y,z),(l,w,h),col,solid,theta+turn)
        L=span*n
        H=327 if stories==1 else 288
        z0=18 if stories==1 else 69
        top=z0+H*stories
        B('Stone',255,0,z0*.5,520,L,z0,(.42,.42,.41))
        B('Rubber',452,0,top*.5,20,L,top,(.009,.008,.007))
        for sy in [-1,1]:
            B('Tile',252,sy*L/2,top/2,508,23,top,(.65,.68,.72))
        B('Stone',255,0,top+7,588,L+38,21,(.71,.72,.75))
        B('Moss',-33,0,top+15,22,L+40,12,(.46,.45,.62))
        for k in range(stories):
            z=z0+k*H
            B('Stone',226,0,z+H-7,494,L+27,17,(.65,.65,.64))
            B('Tile',0,0,z+H-30,38,L,52,(.73,.77,.77))
            B('Stone',-18,0,z+H-55,23,L+3,5,(.59,.58,.62))
            for i in range(n):
                y=(i+.5)*span-L/2
                door=k==0 and ((stories>1 and abs(y)<240) or (stories==1 and i in [1,5,8]))
                if door and stories>1:
                    # Clear the two central ground-floor bays behind the stair tower.
                    B('Tile',0,y+(95 if y>0 else -95),z+116,38,51,232,ivory)
                    continue
                w=(122 if stories==1 else 193) if door else span-52
                h=H-62 if door else H-141
                lower=z+H-60-h
                zc=lower+h/2
                for s in [-1,1]:
                    B('Tile',0,y+s*(span+w)/4,z+(H-57)/2,39,(span-w)/2,H-57,shade(ivory,rand(.81,1.07)))
                if not door:
                    B('Tile',0,y,lower-41,39,w,82,shade(ivory,rand(.76,1)))
                    B('Stone',-6,y,lower-3,52,w+11,8,(.58,.6,.59))
                    B('Moss',-23,y,lower-11,6,w+8,5,(.58,.48,.43))
                    glass=shade((.058,.073,.067),rand(.38,1.28))
                    B('Glass',10,y,zc,3,w,h,glass)
                    B('Rubber',17,y,zc,4,w,h,(.017,.022,.019))
                    for j in range(5):
                        B('Paint',-2,y+(j-2)*w/4,zc,10,3 if j in [1,3] else 5,h,trim)
                    for t in [lower+3,lower+h-3,lower+h*.69]:
                        B('Paint',-2,y,t,10,w,4,trim)
                    if stories==1:
                        for j in range(1,15):
                            B('Iron',-20,y-w/2+w/15*j,zc,1.7,1.7,h,metal,False,'Grille')
                        B('Iron',-20,y,zc,4,w,3,metal,False,'Grille')
                else:
                    B('Rubber',191,y,zc,23,w+66,h+13,(.008,.009,.007))
                    B('Glass',2,y,z+H-88,6,w,54,(.03,.04,.044))
                    B('Paint',-2,y,z+H-116,11,w,8,trim)
                    for s in [-1,1]:
                        B('Paint',-2,y+s*(w/2-4),zc,11,8,h,trim)
                        if stories==1:
                            B('Paint',-37,y+s*(w/2-12),z+103,6,w/2-5,205,
                              (.19,.38,.32),True,'Door',s*1.33)
                    if stories==1:
                        B('Wood',149,y-30,z+57,48,91,114,(.57,.43,.32))
                for j in range(2):
                    t=y+rand(-span*.47,span*.47)
                    r=rand(4,41)
                    P=[pt(-19.8,b,c) for b,c in [(t,z+H-15),(t+rand(.9,6),z+H-15),(t+1,z+H-14-r),(t,z+H-13-r*.87)]]
                    face(name+'Runoff','Moss',P[::-1],(.48,.49,.58),False)
        for j in range(0,n+1,4):
            y=(j-n/2)*span
            rod(name+'Downpipe','Iron',pt(-39,y,19),pt(-39,y,top+18),5.4,trim,N=10)
            for z in range(43,top,131):
                B('Iron',-32,y,z,29,14,4,iron,False,'Clips')
        if stories>1:
            return
        ledge=395 if porch else 109
        B('Stone',-ledge/2,0,8,ledge,L,16,(.67,.71,.76))
        B('Moss',-ledge+4,0,6,9,L,12,(.49,.43,.44))
        for i in range(n):
            if i not in [1,5,8]:
                B('Tile',-21,(i+.5)*span-L/2,46,4,span,58,(.51,.69,.59) if porch else (.54,.54,.52))
        if not porch:
            return
        B('Stone',-200,0,358,457,L+6,20,(.86,.87,.88))
        B('Stone',-411,0,352,34,L+11,43,(.59,.57,.56))
        B('Moss',-429,0,371,5,L+14,12,(.46,.44,.5))
        for i in range(n+1):
            y=(i-n/2)*span
            B('Stone',-355,y,190,36,35,330)
            B('Tile',-355,y,234,37,36,211)
            B('Porcelain',-355,y,78,37.5,36.5,113,mint)
            B('Moss',-355,y,29,40,39,24,(.42,.41,.49))
            B('Stone',-355,y,335,51,46,19)
            B('Stone',-208,y,329,411,33,30)
            if i<n:
                B('Iron',-189,y+span/2,343,34,34,9,iron,False,'Light')
                B('Porcelain',-189,y+span/2,337,25,25,7,ivory,False,'Light')
    build('Ward',(3630,-80),0,12,242,6,False)
    build('Arcade',(2300,-1020),-pi/2,9,300,1,True)
    build('Annex',(2300,920),pi/2,9,300,1,False)
    mid=-100
    def tower(key,x,y,z,l,w,h,t=ivory,solid=True):
        box('Stairwell',key,(x,mid+y,z),(l,w,h),t,solid)
    tower('Stone',3410,0,49,410,816,56)
    for s in [-1,1]:
        tower('Tile',3450,s*184,1147,288,115,1526)
        tower('Porcelain',3216,s*342,205,55,65,280,mint)
        tower('Tile',3216,s*342,310,56,66,160)
        tower('Moss',3216,s*342,92,58,67,47,(.44,.43,.53))
        tower('Tile',3530,s*340,223,167,175,311)
        tower('Glass',3300,s*209,218,5,166,294,(.028,.06,.052))
        for j in range(4):
            tower('Paint',3295,s*(128+j*55),222,9,5,288,trim)
        for z in [86,172,300,354]:
            tower('Paint',3294,s*206,z,9,163,6,trim)
    tower('Glass',3339,0,1130,13,265,1510,(.061,.092,.104))
    for k in range(13):
        tower('Paint',3324,0,406+k*121,19,268,9 if k%2==0 else 4,trim)
    for y in [-126,-63,0,63,126]:
        tower('Paint',3324,y,1130,21,5,1502,trim)
    tower('Stone',3465,0,1912,342,497,26,(.57,.59,.61))
    tower('Stone',3690,0,1817,435,1130,73,(.67,.69,.73))
    tower('Stone',3290,0,395,412,897,41,(.73,.73,.75))
    tower('Moss',3091,0,418,26,900,13,(.43,.4,.41))
    tower('Glass',3298,0,343,6,270,64,(.028,.043,.033))
    for y in range(-120,121,60):
        tower('Paint',3291,y,344,8,6,67,trim)
    tower('Paint',3291,0,311,13,256,9,trim)
    for s in [-1,1]:
        tower('Paint',3293,124*s,200,15,10,252,trim)
        tower('Stone',3323,304*s,215,155,60,298,ivory)
        tower('Tile',3523,179*s,224,352,69,292,(.24,.25,.22))
        tower('Porcelain',3496,142*s,130,333,9,105,(.095,.2,.154))
        tower('Wood',3391,130*s,192,161,9,229,(.14,.092,.043))
        tower('Paint',3360,124*s,196,16,6,26,metal)
    tower('Rubber',3790,0,218,7,520,317,(.003,.003,.003))
    tower('Stone',3510,0,71,545,259,12)
    for i in range(5):
        h=(i+1)*15
        tower('Stone',3040+37*i,0,h/2,38,794,h,(.75,.71,.66))
        tower('Moss',3021+37*i,0,h-9,2,794,8,(.45,.38,.4))
    for s in [-1,1]:
        for i in range(58):
            grass(rand(854,3293),s*(rand(628,669) if s<0 else rand(732,811)),rand(7,21))


def bench():
    X,Y=1590,517
    def B(key,x,y,z,l,w,h,t,col=True):
        box('Bench',key,(X+x,Y+y,z),(l,w,h),t,col)
    for i in range(5):
        B('Wood',-18+i*9.1,0,46,8.2,183,4.8,shade((.6,.45,.29),rand(.62,1.04)))
    for i in range(4):
        B('Wood',25+i*2.2,0,58+11.5*i,4.3,183,10.6,shade((.59,.41,.28),rand(.73,1.16)))
    for s in [-1,1]:
        y=Y+s*66
        for x in [-18,18]:
            rod('BenchLegs','Iron',(X+x*1.37,y,3),(X+x,y,44),3.4,iron,True)
            B('Iron',x*1.37,s*66,3,15,8,4,iron)
        rod('BenchLegs','Iron',(X-26,y,41),(X+27,y,41),4,iron,True)
        rod('BenchLegs','Iron',(X+22,y,37),(X+36,y,96),3.3,iron,True)
        rod('BenchLegs','Iron',(X-16,y,44),(X-16,y,68),2.5,iron,True)
        rod('BenchLegs','Iron',(X-16,y,68),(X+27,y,68),2.7,iron,True)
        for j in range(4):
            B('Iron',22+j*2.2,s*66,58+11.5*j,2,2.3,2.3,metal,False)
    B('Iron',0,0,36,7,149,7,iron)

def tree():
    x0,y0=1830,555
    def branch(a,b,r,q,solid=False):
        rod('Fig_Trunk' if solid else 'Fig_Boughs','Bark',a,b,r,
            shade((.49,.42,.31),rand(.72,1.07)),solid,q,16 if solid else 7)
    for j in range(14):
        a=j*2*pi/14
        length=rand(113,218)
        x,y=cos(a),sin(a)
        A=(x0+10*x,y0+10*y,rand(42,100))
        B=(x0+68*x,y0+68*y,11)
        C=(x0+length*x,y0+length*y,-4)
        branch(A,B,rand(17,29),14,True)
        branch(B,C,15,2,True)
        for i in range(7):
            grass(x0+x*rand(80,148),y0+y*rand(80,148),rand(9,27))
    A=(x0,y0,-14)
    B=(1811,534,250)
    C=(1856,552,461)
    branch(A,B,66,41,True)
    branch((1812,535,223),C,44,32,True)
    for q in range(9):
        th=q*2*pi/9
        branch((x0+48*cos(th),y0+48*sin(th),0),(1811+35*cos(th),534+35*sin(th),250),15,7,True)
    def crown(p,R,index):
        for j in range(76):
            a=rand(0,2*pi)
            r=R*sqrt(rand(0,1))
            x,y,z=p[0]+cos(a)*r,p[1]+sin(a)*r,p[2]+rand(-.6,.75)*sqrt(R*R-r*r)
            tint=shade(rng.choice([(.42,.47,.21),(.31,.36,.16),(.55,.59,.14)]),
                       rand(.34,1)*(.8+.32*(z-p[2])/R))
            for k in range(3):
                blade('Fig_Crown%02d'%(index//3),'Leaves',(x,y,z),a+2.1*k,rand(10,27),rand(3.8,9.1),rand(-15,14),tint)
    for i in range(12):
        a=i*2.4
        s=rand(154,413)
        base=B if i%3==0 else C
        A=(base[0]+cos(a)*s*.41,base[1]+sin(a)*s*.41,base[2]+rand(89,198))
        D=(A[0]+cos(a+.23)*s*.65,A[1]+sin(a+.23)*s*.65,A[2]+rand(52,214))
        branch(base,A,rand(17,27),15)
        branch(A,D,16,10)
        for k in range(4):
            b=rand(-1.86,1.86)+a
            E=(D[0]+cos(b)*rand(61,160),D[1]+sin(b)*rand(61,160),D[2]+rand(-61,155))
            branch(D,E,9,4)
            for j in range(3):
                c=b+rand(-2.4,2.4)
                F=(E[0]+cos(c)*rand(41,107),E[1]+sin(c)*rand(41,107),E[2]+rand(-61,91))
                branch(E,F,3.7,.72)
                crown(F,rand(43,95),i)
    # Smaller hanging shoots soften the underside of the canopy.
    for i in range(7):
        a=i*.93
        p=(1823,544,344+rand(-52,41))
        for k in range(4):
            a+=rand(-.48,.48)
            q=(p[0]+cos(a)*77,p[1]+sin(a)*77,p[2]+rand(-27,91))
            branch(p,q,11-2*k,9-2*k)
            if k>1:
                crown(q,rand(51,87),i)
            p=q
    # Forested ridges beyond the perimeter, with parallax between ranges.
    for j in range(4):
        r=5500+j*3300
        pts=[]
        for k in range(181):
            a=pi*k/90
            h=900+j*730+240*sin(8*a+j)+140*cos(16*a-j)+rand(-83,89)
            pts.append((1850+r*cos(a),r*sin(a),h))
        for a,b in zip(pts,pts[1:]):
            face('Hill_Range','Leaves',[(a[0],a[1],-1100),a,b,(b[0],b[1],-1100)],
                 shade((.15,.32,.41),rand(.67,.84)),False)
    def cluster(x,y,z,r,tint):
        rings=[]
        for j in range(6):
            phi=pi*(j/5-.5)*.997
            row=[]
            for k in range(9):
                a=k*2*pi/9+rand(-.11,.11)
                scale=cos(phi)*r*rand(.81,1.21)
                row.append((x+cos(a)*scale,y+sin(a)*scale,z+(sin(phi)+rand(-.09,.09))*r*.9))
            rings.append(row)
        for j in range(5):
            for k in range(9):
                face('Hill_Foliage'+str(int((x+3500)//1550)+1),'Leaves',[rings[j][k-1],rings[j+1][k-1],rings[j+1][k],rings[j][k]],
                     shade(tint,rand(.74,1.23)),False)
    for i in range(81):
        a=i*2*pi/81
        r=rand(3350,4610)
        x,y=1350+cos(a)*r,sin(a)*r
        z=rand(381,1010)
        rod('Hill_Trunks','Bark',(x,y,-180),(x,y,z),34,(.35,.29,.23),False,13,7)
        for k in range(10):
            xx,yy=x+rand(-285,285),y+rand(-270,270)
            t=shade((.12,.19,.13),rand(.46,1.0))
            h=z+rand(-179,159) if k<7 else rand(72,306)
            radius=rand(131,255)
            cluster(xx,yy,h,radius,t)
            if (i%3==0 or x<0 or abs(y)<2320) and k<5:
                for b in range(4):
                    angle=rand(0,2*pi)
                    a1=cos(angle)*.82*radius
                    a2=sin(angle)*.82*radius
                    cluster(xx+a1,yy+a2,h+rand(0,.82)*radius,rand(.25,.47)*radius,t)
    # Opposite verge and service lines frame the return view.
    box('Road_Verge','Stone',(-990,0,36),(41,3320,94),(.57,.54,.49))
    box('Road_Hedge','Moss',(-1530,0,-38),(1010,3900,58),(.31,.32,.23))
    for i in range(63):
        cluster(rand(-1515,-1204),rand(-1650,1650),rand(21,152),rand(74,158),(.17,.26,.11))
    for y in [-955,624]:
        rod('Road_Utility','Stone',(-905,y,-25),(-905,y,809),17,(.57,.61,.56),True,10,12)
        for z in [647,739]:
            box('Road_Spars','Wood',(-905,y,z),(147,13,12),(.39,.31,.23))
            for x in [-963,-851]:
                rod('Road_Isolators','Porcelain',(x,y,z+1),(x,y,z+21),6,trim,N=8)
    for x,z in [(-963,760),(-851,760),(-851,667)]:
        for j in range(20):
            def cable(i):
                return (x,-955+(1579*i/20),z-73*sin(pi*i/20))
            rod('Road_Cable','Rubber',cable(j),cable(j+1),1.1,dark,N=5)

def main():
    global textures
    require(not assets.does_asset_exist(LEVEL),'Refusing to overwrite '+LEVEL)
    textures=fetch_textures()
    setup()
    pavement()
    gate()
    frontage()
    bench()
    tree()
    finish()

main()
