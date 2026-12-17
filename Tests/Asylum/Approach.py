"""One-time art and staging pass for L_Asylum_Arrival_01. UE Editor with D3D12."""
from pathlib import Path
import runpy
import unreal as u

kit=runpy.run_path(str(Path(__file__).resolve().parents[1]/'GateStudy'/'Interior'/'Build.py'),
                   init_globals={'RAIN_IMPORT_ONLY':True})
globals().update({k:v for k,v in kit.items() if not k.startswith('_')})
LEVEL='/Game/Maps/Asylum/L_Asylum_Arrival_01'
DEST='/Game/BenRenZaiChang/Arrival/Gate'
world=levels.load_map(LEVEL)
require(world and world.get_path_name().startswith(LEVEL+'.'),'Wrong level')
existing={a.get_actor_label():a for a in actors.get_all_level_actors()}
require('Opening_Report' in existing and not any(x.startswith('GateArt_') for x in existing),'Expected the opening pass without gate art')
rng.seed(19841107)
ink=(.021,.033,.028)
verdigris=(.063,.147,.118)
mint=(.185,.323,.231)
bone=(.54,.54,.414)
def tube(a,c,r,col=iron,k='Patina',N=9,end=None):
    rod('Fittings',k,a,c,r,col,False,end=end,N=N)


def finish(key):
    name='M_Entry_'+key
    m=load(DEST+'/'+name)
    if m:return m
    m=tools.create_asset(name,DEST,u.Material,u.MaterialFactoryNew())
    def node(kind,x,y,**props):
        return setp(me.create_material_expression(m,getattr(u,'MaterialExpression'+kind),x,y),**props)
    def link(a,b,to,output=''):
        require(me.connect_material_expressions(a,output,b,to),[key,to])
    def emit(a,target,pin=''):
        require(me.connect_material_property(a,pin,getattr(u.MaterialProperty,'MP_'+target)),target)
    def custom(code,inputs,y=-240,scalar=False):
        kind=u.CustomMaterialOutputType.CMOT_FLOAT1 if scalar else u.CustomMaterialOutputType.CMOT_FLOAT3
        c=node('Custom',-250,y,description='Arrival '+key,code=code,
            inputs=[setp(u.CustomInput(),input_name=u.Name(k)) for k in inputs],output_type=kind)
        for k,item in inputs.items():
            link(item,c,k)
        return c
    def constant(t,Y):
        return node('Constant',-230,Y,r=t)
    if key=='Print':
        tex=load(DEST+'/T_EntryPrint')
        if not tex:
            path=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'Verification'/'Arrival'/'T_EntryPrint.png'
            require(path.exists(),'Run EntryPrint.ps1')
            task=setp(u.AssetImportTask(),filename=str(path),destination_path=DEST,automated=True,save=True)
            tools.import_asset_tasks([task])
            tex=load(DEST+'/T_EntryPrint')
        require(tex,'Print atlas')
        # Keep the single 2K evidence sheet resident, including the first frame after spawn.
        setp(tex,never_stream=True)
        require(assets.save_loaded_asset(tex,False),'Save the streaming override')
        setp(m,two_sided=True)
        sample=node('TextureSample',-800,-310,texture=tex)
        emit(sample,'BASE_COLOR','RGB')
        emit(constant(.57,215),'ROUGHNESS')
    else:
        # Patchy damp stone. One shared continuous water mask for albedo, gloss and normals.
        tx=BASE+'/Textures/'
        stain=node('TextureObject',-1250,-410,texture=load(tx+'T1_damaged_concrete_floor_Diffuse'))
        worldpos=node('WorldPosition',-1250,-620)
        mask=custom("""
float2 p=W.xy/304.;
float grit=Texture2DSample(Grain,GrainSampler,p).r;
float2 noise=Texture2DSample(Grain,GrainSampler,p*.48).rg;
float2 q=p+float2(.06,.11)*sin(p.yx*13.)+float2(.43,-.71)*grit;
q+=.37*sin(p.yx*2.63+p.xx*.92)+.28*sin(p.xy*1.23+p.yy*2.62)+.71*noise;
float pool=.35*sin(3.72*q.x+1.9*q.y)+.38*cos(4.6*q.y)+.29*sin(2.6*q.x-6.3*q.y);
return smoothstep(.24,.67,pool+.53*grit);
""",{'W':worldpos,'Grain':stain},-560,True)
        stone=node('TextureSample',-970,0,texture=load(tx+'T_concrete_floor_01_Diffuse'))
        nor=node('TextureSample',-970,360,texture=load(tx+'T_concrete_floor_01_nor_dx'),
                 sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        emit(custom("""
float2 q=W.y<-1900.? (W.xy+float2(396.,6120.))/80.:(W.xy+float2(2392.,1850.))/104.;
float crack=frac(sin(dot(floor(q),float2(37.4,13.1)))*873.);
float3 rock=float3(.195,.183,.146)*(.51+1.48*Base.r)*(.85+.27*crack);
return lerp(rock,rock*float3(.49,.55,.55),Pool);
""",{'W':worldpos,'Pool':mask,'Base':stone},-180),'BASE_COLOR')
        emit(custom('return lerp(.53-.18*saturate(Base.r*3.),.153,Pool);',
                    {'Base':stone,'Pool':mask},90,True),'ROUGHNESS')
        emit(custom('return normalize(float3(Nor.xy*lerp(.58,.035,Pool),Nor.z));',
                    {'Nor':nor,'Pool':mask},380),'NORMAL')
    me.recompile_material(m)
    require(assets.save_loaded_asset(m),name)
    return m

mats={'Ink':load('/Game/BenRenZaiChang/Arrival/Materials/M_Arrival_Ink'),'Print':finish('Print')}
existing['Campus_Ground_Terrazzo'].static_mesh_component.set_material(0,finish('Paving'))
for label in ('Arrival_Shallow_Rain_Detail','Arrival_Seal_Ink_Detail','Arrival_Seals_Ink_Detail',
              'Arrival_Chain_Iron_Detail','Arrival_Seals_Letters_Detail','Opening_Vine_Ink_Detail','Opening_Fittings_Bark_Detail'):
    a=existing[label]
    require(str(a.static_mesh_component.get_collision_profile_name())=='NoCollision',label)
    a.static_mesh_component.set_visibility(False,True)
    a.set_actor_hidden_in_game(True)

gilt=(.52,.308,.105)
rust=(.268,.099,.039)
def plate(x,y,z,w,h,uv):
    l,t,r,bottom=uv
    face('Lettering','Print',[(x+w/2,y,z-h/2),(x-w/2,y,z-h/2),
                              (x-w/2,y,z+h/2),(x+w/2,y,z+h/2)],bone,False,
         [(l,bottom),(r,bottom),(r,t),(l,t)])

def paper(x,y,z,a,year=False):
    # Strips curl away from their adhesive bed. Unequal tears leave exposed fibres.
    w,h=17,69
    left=.079 if year else .002
    def point(i,f,depth):
        return (x+i*w*cos(a)-h*f*sin(a),y-depth,z-i*w*sin(a)-h*f*cos(a))
    def edge(i,f):
        return point(i,f,max(0,f-.54)**2*42+1.1*sin(f*pi)+.4*cos(i*5+f*9))
    for j in range(12):
        l=j/12-.5
        r=l+1/12
        for k in range(9):
            def strip(t,d):
                return edge(t,d/9*(.92+.041*sin(41*t)+.034*cos(9*t)))
            vs=[strip(l,k),strip(r,k),strip(r,k+1),strip(l,k+1)]
            uv=[(left+.073*(.5-i),.441+.553*f/9) for i,f in [(l,k),(r,k),(r,k+1),(l,k+1)]]
            face('Lettering','Print',vs,bone,False,uv)
        x0,y0,z0=vs[2]
        tube((x0,y0,z0),(x0+rand(-.6,.6),y0-.25,z0-rand(.3,2.2)),.12,bone,'Ink',4,.022)

def entry():
    area('Foundry')
    d(0,-6256,398,436,12,91,ink)
    plate(0,-6262.6,398,418,85,(.002,.002,.998,.411))
    for s in (-1,1):
        d(0,-6263,398+s*44,441,5,4,gilt)
        d(s*216,-6263,398,6,5,87,gilt)
        d(s*307,-6252,398,170,7,61,(.081,.093,.066))
        for z in [369,426]:
            d(s*307,-6259,z,165,5,3,gilt)
            for x in range(227,390,19):
                tube((s*x,-6260,z),(s*x,-6264,z),1.85,shade(gilt,rand(.6,1.5)),N=6)
        for x in [195,237,366]:
            tube((s*x,-6259,398),(s*x,-6267,398),4.2,rust,N=8)
            tube((s*x,-6267,398),(s*x,-6269,398),2.57,gilt,N=6)
        for j in range(6):
            tube((s*(258+17*j),-6257,397),(s*(265+17*j),-6259,397),9-j*.68,verdigris,N=7)
        for j in range(66):
            x=s*rand(226,377)
            h=rand(2,26)
            d(x,-6256,425-h/2,rand(.34,2.2),.8,h,shade(rust,rand(.55,1.22)))
        x=s*348
        d(x,-6254,150,77,5,27,ink)
        plate(x,-6257,150,76,25,(.17,.442,.998,.999))
        paper(x+19,-6254,243,.38)
        paper(x-16,-6257,235,-.42,True)
        # Riveted keeper, a real link chain under tension and a loose end in the mud.
        d(s*311,-6251,128,15,9,40,rust)
        for z in (114,142):
            tube((s*311,-6254,z),(s*311,-6259,z),2.83,gilt,N=6)
        for k in range(34):
            height=max(3.25,129-k*5.44)
            travel=max(0,k-23)
            pos=(s*(311-min(k,23)*1.15-travel*4.6),-6258-7*sin(k*.21)-travel*3.05,height)
            def link(j):
                a=j*pi/6
                i=2.43*cos(a)
                f=3.72*sin(a)
                if travel:
                    return pos[0]+s*(f-.48*i),pos[1]+.61*f+.83*i,pos[2]+(k%2)*i
                t=k*1.42
                return pos[0]+i*cos(t)-s*f*.21,pos[1]+i*sin(t),pos[2]+f
            c=shade(rust if k%4 else gilt,rand(.48,.99))
            for j in range(12):tube(link(j),link(j+1),.72,c,N=6)
        d(s*229,-6291,3.1,14,9,5.7,gilt,'Patina',.6*s)
        tube((s*229,-6291,5.8),(s*229,-6291,6.4),1.3,ink)
        # A remnant of the seal between the two handles, seen from the evidence prompt.
        paper(s*164,-6043,154,.13*s,s>0)
    for j in range(45):
        x=18*(j-22)
        tube((x,-6265,441),(x,-6140,441),9,shade(verdigris,rand(.43,.92)),N=12)
        tube((x,-6267,441),(x,-6264,441),7,ink)
        tube((x,-6268,441),(x,-6266,441),3,gilt)

def banyan():
    area('Garden')
    def radial(r,a,z):
        return r*cos(a),r*sin(a),z
    # Radial voussoirs sitting directly on the collision ring.
    for i in range(32):
        a=i*pi/16
        d(*radial(299,a,38),40,57.7,4,shade(ash,rand(.58,1.01)),'Lime',a)
        for j in range(9):
            b1=a+rand(-.09,.09)
            r=rand(282,312)
            d(*radial(r,b1,40.2),rand(2,12),rand(1,6),.6,shade((.085,.12,.032),rand(.4,1.2)),'Ink',b1)
        face('Garden','Lime',[(0,0,19),radial(284,a+pi/16,19),radial(284,a,19)],(.116,.074,.037),False,
             [(0,0),(2*cos(a+pi/16),2*sin(a+pi/16)),(2*cos(a),2*sin(a))])
    for i in range(30):
        a=i*2*pi/30
        start=radial(rand(24,53),a,rand(122,320))
        w=rand(5,17)
        for j in range(12):
            t=(j+1)/12
            end=radial(39+197*t*t,a+.13*sin(t*7+i),18+(start[2]-18)*(1-t)**4)
            tube(start,end,w,shade((.118,.068,.039),rand(.7,1.18)),'Lime',7,w*.87)
            start=end
            w*=.87
    for i in range(21):
        a=rand(0,2*pi)
        r=rand(86,258)
        h=rand(327,448)
        anchor=radial(r,a,h)
        tube(radial(33,a,h-112),anchor,10,(.084,.052,.024),'Lime',8,3)
        for j in range(rng.randint(3,9)):
            length=h-20 if j==0 and i%3==0 else rand(44,h-54)
            p=anchor
            width=rand(.46,2.5)
            dx,dy=rand(-17,17),rand(-18,18)
            for k in range(9):
                t=(k+1)/9
                q=(anchor[0]+dx*t+2*sin(t*9+j),anchor[1]+dy*t+1.4*cos(t*8),h-length*t)
                tube(p,q,width,(.088,.053,.027),'Lime',5,width*.9)
                p=q
                width*=.9
    for j in range(96):
        x,y,z=radial(rand(125,278),rand(0,2*pi),19)
        for i in range(9):
            a=rand(0,2*pi)
            size=rand(8,49)
            def leafpt(f,g,h):return x+size*(f*cos(a)-g*sin(a)),y+size*(f*sin(a)+g*cos(a)),z+size*h
            for side in (-1,1):
                face('Leaves','Ink',[leafpt(0,0,0),leafpt(.44,side*.138,.52),leafpt(.83,0,.39),leafpt(.38,0,.58)],
                     shade((.093,.161,.038),rand(.45,1.3)),False)

def belfry():
    area('Belfry')
    peak=(0,1860,2650)
    for i in (-1,1):
        x=369*i
        d(x,1591,2236,66,69,375,ash,'Lime')
        for off in [-19,0,19]:d(x+off,1555,2236,6,9,334,green)
        for z in [2065,2398,2424]:d(x,1573,z,92,99,19,dirty,'Stone')
        d(i*245,1611,2236,103,31,215,ink)
        for z in range(2135,2347,18):d(i*245,1586,z,109,28,8,verdigris)
        for z in [2115,2359]:d(i*245,1573,z,142,71,16,ash,'Lime')
        face('Belfry','Ink',[(i*510,1530,2473),(i*510,2190,2473),peak],green,False,[(0,0),(1,0),(.5,1)])
        face('Belfry','Ink',[(-510,1860+i*330,2473),(510,1860+i*330,2473),peak],green,False,[(0,0),(1,0),(.5,1)])
        for j in range(20):
            tube((i*j*25,1530,2475),peak,5,verdigris)
        tube((i*510,1530,2475),peak,12,ink)
        for j in range(16):
            x=i*(498+j*181)
            d(x,1829,2189,26,49,58,ash,'Lime')
            d(x,1829,2222,44,65,9,green)
        d(i*1850,1829,2204,2750,33,8,ink)
    tube(peak,(0,1860,2760),6,ink)
    for i in range(48):
        def edge(j):return 158*cos(j*pi/24),1594,2230+158*sin(j*pi/24)
        tube(edge(i),edge(i+1),10,shade(gilt,.6))
    for a in (pi,-13.75*pi/30):
        tube((0,1585,2230),(104*cos(a),1585,2230+104*sin(a)),9,ink)

def trail():
    # Keep the original gait and route. Mud squeeze-out and split lugs catch the low sun.
    area('Soles')
    path=[(12,-6500),(-74,-4870),(-115,-3180),(-189,-1830),(-600,-848),(-1210,-311),(-2180,-18),(-2620,12),(-3740,3),(-4360,-91)]
    idx=0
    for (x,y),(ex,ey) in zip(path,path[1:]):
        a=atan2(ey-y,ex-x)
        count=round(hypot(ex-x,ey-y)/62)
        for k in range(count):
            idx+=1
            side=1 if idx%2 else -1
            X=x+(ex-x)*k/count+side*8*sin(a)
            Y=y+(ey-y)*k/count-side*8*cos(a)
            t=a+side*.104
            col=shade((.041,.029,.018),rand(.59,1.14))
            def sole(f,s):
                return X+f*cos(t)-s*sin(t),Y+f*sin(t)+s*cos(t)

            if X<-2390:continue
            for f in [-12,-9,1,4,7,10]:
                for s in (-1,1):
                    d(*sole(f,s*2.6),1.03,1.3,4.1,.21,shade((.119,.068,.034),rand(.5,1.43)),'Ink',t+s*.41)
            for i in range(9):
                d(*sole(rand(-15,13),rng.choice([-1,1])*rand(5,8)),.66,rand(.6,2.2),rand(.33,1.26),.4,col,'Ink',t)

entry()
banyan()
belfry()
trail()

def lamp(title,p,lumens,radius,rgb,shadow=False):
    a=spawn(u.PointLight,'GateArt_'+title,'GateArt/Lights',p)
    c=a.get_component_by_class(u.PointLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    setp(c,intensity_units=u.LightUnits.LUMENS,intensity=float(lumens),
         light_color=u.Color(r=rgb[0],g=rgb[1],b=rgb[2],a=255),attenuation_radius=float(radius),
         source_radius=16.,soft_source_radius=25.,cast_shadows=shadow)


def verge():
    # Layered folded leaves on wandering stems, kept outside the gate passage.
    rng.seed(3957)
    for side in (-1,1):
        for i in range(63):
            x,y=side*rand(397,733),rand(-6510,-6244)
            h=rand(47,224)
            if abs(x)<451:h*=.61
            p=(x,y,-5)
            for j in range(10):
                q=(p[0]+rand(-9,10),p[1]+rand(-8,6),h*(j+1)/10)
                rod('Bracken','Patina',p,q,1.18-.086*j,(.067,.043,.021),False,N=5)
                p=q
                for k in range(4):
                    a=rand(0,2*pi)
                    l=rand(7,22)
                    w=l*rand(.14,.28)
                    height=rand(-.6,.9)
                    def pt(f,s,z):
                        return (p[0]+f*l*cos(a)-s*w*sin(a),p[1]+f*l*sin(a)+s*w*cos(a),
                                p[2]+l*(height*f+.25*sin(f*pi)+z))
                    rgb=shade(rng.choice([(.103,.168,.049),(.18,.184,.066),(.047,.119,.061)]),rand(.43,1.14))
                    for s in (-1,1):
                        for j1 in range(4):
                            def edge(b):
                                t=b/4
                                return pt(t,s*max(.03,sin(t*pi)),0)
                            face('Bracken','Ink',[pt(j1/4,0,.038),edge(j1),edge(j1+1),pt((j1+1)/4,0,.038)],rgb,False)
        for i in range(10):
            x=side*(i*18+234)
            # Front caps close the circular ends of the clay tiles.
            for j in range(12):
                def rim(j):
                    return x+8.8*cos(j*pi/6),-6266,441+8.8*sin(j*pi/6)
                face('Verge','Ink',[(x,-6266,441),rim(j),rim(j+1)],verdigris,False,[(0,0),(1,0),(1,1)])
    lamp('Enamel',(0,-6470,377),450,396,(255,205,138))
    lamp('Roots',(-314,-335,232),720,657,(214,195,143))
    lamp('WestPost',(351,-6440,171),111,271,(176,211,191))

verge()
def weathering():
    rng.seed(1122)
    for n in ('Arrival_Spall_Ink_Detail','Arrival_Fissures_Ink_Detail'):
        a=existing[n]
        require(str(a.static_mesh_component.get_collision_profile_name())=='NoCollision',n)
        a.static_mesh_component.set_visibility(False,True)
        a.set_actor_hidden_in_game(True)
    def tri(a,b,c,rgb):
        face('Erosion','Ink',[a,b,c],rgb,False,[(0,0),(1,0),(.5,1)])
    for s in (-1,1):
        for i in range(116):
            x=s*348+rand(-40,40)
            z=rand(58,329)
            r=rand(.36,2.85)
            if i%6==0:r*=1.8
            def pt(k):
                a=k*pi/6
                return (x+r*rand(.54,1.44)*cos(a),-6249.3,z+r*rand(.45,1.82)*sin(a))
            ring=[pt(j) for j in range(12)]
            col=shade((.152,.12,.079),rand(.37,1.27))
            for j,p in enumerate(ring):
                q=ring[(j+1)%12]
                tri(p,q,(x,-6249.4,z),shade(col,rand(.72,1.13)))
            if i%6==0:
                tri((x-r*.61,-6249.24,z),(x+r*.54,-6249.24,z),
                    (x+rand(-.4,.4),-6249.25,z-r*rand(3,7)),shade(col,.92))
    for i in range(96):
        x,y=rand(-2220,2220),rand(-1770,922)
        a=rand(0,2*pi)
        w=rand(.18,.51)
        p=(x,y,.18)
        for k in range(17):
            a+=rand(-.86,.86)
            q=(p[0]+rand(3,14)*cos(a),p[1]+rand(3,14)*sin(a),.18)
            tri(p,q,(p[0]+w*sin(a),p[1]-w*cos(a),.18),(.032,.031,.027))
            if rng.random()<.25:
                tri(p,(p[0]+w*.68,p[1],.18),(p[0]-14*sin(a),p[1]+14*cos(a),.18),(.063,.058,.046))
            p=q
            w*=.955
    # Clusters of epiphytes soften the joints of the aerial roots.
    for i in range(74):
        a=rand(0,2*pi)
        r=rand(63,85)
        z=rand(167,365)
        for j in range(13):
            t=a+rand(-1.43,1.43)
            l=rand(15,52)
            def leaf(t1,d,h):
                return (r*cos(a)+l*t1*cos(t)-d*sin(t),r*sin(a)+l*t1*sin(t)+d*cos(t),z+l*h)
            for side in [-1,1]:
                face('Erosion','Ink',[leaf(0,0,0),leaf(.46,side*3.12,.44),leaf(1,0,.33),leaf(.47,0,.49)],
                    shade((.116,.179,.051),rand(.41,1.27)),False)
weathering()

def last_light():
    # Keep the ward and banyan legible through the entrance. No light is switched on along the drive.
    sun=existing['Sunset']
    sun.set_actor_rotation(u.Rotator(pitch=-13,yaw=-128),False)
    setp(sun.get_component_by_class(u.DirectionalLightComponent),intensity=1.05,
         light_color=u.Color(r=255,g=190,b=136,a=255),light_source_angle=8.,specular_scale=.27)
    setp(existing['Overcast skylight'].get_component_by_class(u.SkyLightComponent),
         intensity=.44,light_color=u.Color(r=188,g=200,b=220,a=255))
    fog=existing['Hill mist'].get_component_by_class(u.ExponentialHeightFogComponent)
    setp(fog,fog_inscattering_luminance=u.LinearColor(.31,.321,.337,1.),
         fog_density=.124,fog_height_falloff=.19,start_distance=645.,
         directional_inscattering_luminance=u.LinearColor(.33,.146,.036,1.),
         directional_inscattering_exponent=3.5,directional_inscattering_start_distance=3050.)
    pp=existing['Evening exposure']
    cfg=pp.get_editor_property('settings')
    for k,v in dict(auto_exposure_bias=-.32,vignette_intensity=.388,bloom_intensity=.23,
                    color_gain=u.Vector4(.995,1.007,.99,1.),color_saturation=u.Vector4(.82,.76,.8,1.),
                    color_contrast=u.Vector4(1.075,1.065,1.09,1.)).items():
        setp(cfg,**{'override_'+k:True,k:v})
    setp(pp,settings=cfg)
    for label,w in [('GateArt_Enamel',218.),('GateArt_Roots',416.)]:
        existing[label].get_component_by_class(u.PointLightComponent).set_intensity(w)

def joinery():
    rng.seed(591984)
    area('Knuckles')
    oxide=(.26,.091,.024)
    def pin(p,q,w,c,n=9):
        rod('Knuckles','Patina',p,q,w,c,False,N=n)
    for side in (-1,1):
        # Stone quoins, layered plinth, old sockets and strap hinges. Clear the capsule.
        for z in [59,328,338,349]:
            d(side*348,-6201,z,94 if z<335 else 99,105 if z<335 else 109,8,
              shade(ash,rand(.54,.95)),'Lime')
        for j in range(9):
            for s in (-1,1):
                d(side*348+s*39,-6249,77+29*j,7,5,28.35,shade(ash,rand(.52,.84)),'Lime')
        for z in (66,212,288):
            x=side*302
            for zz,r,h in [(0,5,26),(-11,7,3),(11,7,3),(16,3.5,6)]:
                pin((x,-6240,z+zz-h/2),(x,-6240,z+zz+h/2),r,oxide if zz else green)
            d(x+side*12,-6249,z,28,5,12,iron)
            for offset in (9,21):
                X=x+side*offset
                pin((X,-6252,z),(X,-6254,z),2.1,oxide,6)
        a=1.01 if side<0 else pi-1.01
        def at(t,z,w=0):
            return side*302+cos(a)*t+sin(a)*w*side,-6232+sin(a)*t-cos(a)*w*side,z
        for z in (13,45,205):
            for t in range(7,266,29):
                pin(at(t,z,3.4),at(t,z,5.7),1.91,shade(oxide,rand(.52,.95)),6)
            for i in range(45):
                t=rand(4,263)
                d(*at(t,z+rand(-2.5,2.5),3.61),rand(.6,6),.42,rand(.39,1.86),
                  shade(oxide,rand(.41,.92)),'Patina',a)
        for j in range(18):
            t=7+14.7*j
            for i in range(4):
                z=rand(13,187)
                pin(at(t,z,1.44),at(t,z+rand(.97,7.3),1.51),rand(.36,.75),shade(oxide,rand(.5,1.32)),5)
        # One free end of the shackle remains open.
        x=side*229
        def hoop(j):
            a=j*pi/12
            return x+side*4*cos(a),-6294-6*sin(a),4.
        for j in range(10):pin(hoop(j),hoop(j+1),.97,iron)
        pin(hoop(10),(x-side*4,-6294,6.2),.97,oxide)

joinery()

def commit():
    count=0
    for (n,solid,key),(pts,uvs,colors,ids) in sorted(batches.items()):
        pivot=mix([min(a) for a in zip(*pts)],[max(a) for a in zip(*pts)],.5)
        path=DEST+'/Meshes/SM_GateArt_'+n
        mat=mats.get(key) or material(key)
        mesh=load(path)
        if not mesh:
            buf=u.GeometryScriptSimpleMeshBuffers()
            buf.vertices=[V(x-pivot[0],y-pivot[1],z-pivot[2]) for x,y,z in pts]
            buf.uv0=[u.Vector2D(*p) for p in uvs]
            buf.vertex_colors=[u.LinearColor(*col,1.) for col in colors]
            buf.triangles=[u.IntVector(*t) for t in ids]
            dm=u.DynamicMesh()
            dm.append_buffers_to_mesh(buf)
            opts=setp(u.GeometryScriptCreateNewStaticMeshAssetOptions(),enable_collision=solid,
                collision_mode=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE,enable_nanite=False,
                enable_recompute_normals=True,enable_recompute_tangents=True)
            mesh,result=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,path,opts)
            require(mesh,n)
            mesh.set_material(0,mat)
            require(assets.save_loaded_asset(mesh),n)
        a=spawn(u.StaticMeshActor,'GateArt_'+n,'GateArt/'+n.split('_')[0],pivot)
        c=a.static_mesh_component
        c.set_static_mesh(mesh)
        c.set_material(0,mat)
        c.set_collision_profile_name(u.Name('BlockAll' if solid else 'NoCollision'))
        if not solid and not n.startswith(('Fittings','Belfry','Foundry','Knuckles')):
            setp(c,cast_shadow=False)
        count+=len(ids)
    existing.update({a.get_actor_label():a for a in actors.get_all_level_actors()})
    last_light()
    require(levels.save_map(world,LEVEL),'Save chapter')
    u.log('GATE_CREATED '+str((LEVEL,len(batches),count)))

commit()