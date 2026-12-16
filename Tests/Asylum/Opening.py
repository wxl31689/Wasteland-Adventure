"""One-time art and staging pass for L_Asylum_Arrival_01. UE Editor with D3D12."""
from pathlib import Path
import runpy
import unreal as u

kit=runpy.run_path(str(Path(__file__).resolve().parents[1]/'GateStudy'/'Interior'/'Build.py'),
                   init_globals={'RAIN_IMPORT_ONLY':True})
globals().update({k:v for k,v in kit.items() if not k.startswith('_')})
LEVEL='/Game/Maps/Asylum/L_Asylum_Arrival_01'
DEST=BASE+'/Arrival/Opening'
world=levels.load_map(LEVEL)
require(world and world.get_path_name().startswith(LEVEL+'.'),'Wrong level')
existing={a.get_actor_label():a for a in actors.get_all_level_actors()}
require('Opening_Report' not in existing,'Opening was already installed')
rng.seed(19841107)
ink=(.021,.033,.028)
verdigris=(.063,.147,.118)
mint=(.185,.323,.231)
bone=(.54,.54,.414)
def tube(a,c,r,col=iron,k='Patina',N=9,end=None):
    rod('Fittings',k,a,c,r,col,False,end=end,N=N)

def glow():
    key='M_Opening_Tube'
    path=DEST+'/'+key
    if assets.does_asset_exist(path):return load(path)
    m=tools.create_asset(key,DEST,u.Material,u.MaterialFactoryNew())
    setp(m,two_sided=True,shading_model=u.MaterialShadingModel.MSM_UNLIT)
    node=me.create_material_expression(m,u.MaterialExpressionVertexColor,-220,0)
    require(me.connect_material_property(node,'',u.MaterialProperty.MP_EMISSIVE_COLOR),'Luminous enamel')
    me.recompile_material(m)
    require(assets.save_loaded_asset(m),'Save glow')
    return m

def dialogue():
    directory=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'Verification'/'Arrival'/'Dialogue'
    for key in ('Report','Call','Answer'):
        sound=load(DEST+'/VO_'+key)
        if not sound:
            path=directory/(key+'.wav')
            require(path.is_file(),'Run OpeningVoices.ps1 first')
            task=setp(u.AssetImportTask(),filename=str(path),destination_name='VO_'+key,
                      destination_path=DEST,automated=True,save=True)
            tools.import_asset_tasks([task])
            sound=load(DEST+'/VO_'+key)
        require(sound,key)
        a=spawn(u.AmbientSound,'Opening_'+key,'Opening/Dialogue',(-4360,-260,152))
        setp(a,tags=[u.Name('Opening'+key)])
        c=a.get_component_by_class(u.AudioComponent)
        setp(c,auto_activate=False,sound=sound)
        u.log('OPENING WAV '+sound.get_path_name())

def lamp(title,p,lumens,radius,rgb,shadow=False):
    a=spawn(u.PointLight,'Opening_'+title,'Opening/Practical lights',p)
    c=a.get_component_by_class(u.PointLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    setp(c,intensity_units=u.LightUnits.LUMENS,intensity=float(lumens),
         light_color=u.Color(r=rgb[0],g=rgb[1],b=rgb[2],a=255),attenuation_radius=float(radius),
         source_radius=16.,soft_source_radius=25.,cast_shadows=shadow)
    if title=='Starter':setp(a,tags=[u.Name('HallStarter')])

def dusk():
    sun=existing['Sunset']
    sun.set_actor_rotation(u.Rotator(pitch=-19,yaw=-112),False)
    setp(sun.get_component_by_class(u.DirectionalLightComponent),intensity=1.2,
         light_color=u.Color(r=236,g=217,b=163,a=255),light_source_angle=6.5)
    setp(existing['Overcast skylight'].get_component_by_class(u.SkyLightComponent),
         intensity=.38,light_color=u.Color(r=169,g=211,b=193,a=255))
    fog=existing['Hill mist'].get_component_by_class(u.ExponentialHeightFogComponent)
    setp(fog,fog_inscattering_luminance=u.LinearColor(.215,.356,.285,1.),
         fog_density=.161,fog_height_falloff=.245,start_distance=520.)
    pp=existing['Evening exposure']
    cfg=pp.get_editor_property('settings')
    for k,v in dict(auto_exposure_bias=-.39,vignette_intensity=.426,bloom_intensity=.36,
                    color_gain=u.Vector4(.88,1.05,.925,1.),color_saturation=u.Vector4(.76,.82,.83,1.),
                    color_contrast=u.Vector4(1.105,1.085,1.115,1.)).items():
        setp(cfg,**{'override_'+k:True,k:v})
    setp(pp,settings=cfg)
    for label,a in existing.items():
        if label in ('Arrival_Seals_Patina','Arrival_Seals_Patina_Detail','Arrival_Seals_Glass_Detail'):
            a.static_mesh_component.set_collision_profile_name(u.Name('NoCollision'))
            a.set_actor_hidden_in_game(True)
            a.static_mesh_component.set_visibility(False,True)
        if label.startswith(('Fill_ArrivalSky','Fill_ArrivalCold','Fill_West','Fill_ArrivalReflection')):
            a.get_component_by_class(u.PointLightComponent).set_intensity(8.)
    lamp('Starter',(-4040,0,280),660,546,(139,231,239),True)
    lamp('Intake',(-2940,-60,260),520,501,(153,209,211),True)
    lamp('HallEnd',(-6250,0,236),750,632,(134,224,235))
    lamp('Glint',(-4560,-588,237),473,421,(215,234,172),True)
    lamp('Glass',(-3820,-791,152),240,415,(118,166,149))
    lamp('Courtyard',(-2070,65,161),212,640,(133,192,171))
    lamp('Sill',(-5560,86,260),280,345,(171,206,199))
    lamp('Seal',(-243,-6470,184),160,340,(219,191,132))
    lamp('Waiting',(-2855,-801,184),352,415,(232,177,114))
    lamp('Marker',(-4370,-152,268),140,238,(244,201,120))

def wrought():
    area('Latch')
    for s in (-1,1):
        # Hinged ironwork narrows to a 3.1 m opening.
        theta=1.01 if s<0 else pi-1.01
        def at(t,z,w=0):
            return s*302+cos(theta)*t-sin(theta)*w,-6232+sin(theta)*t+cos(theta)*w,z
        def crest(t):
            return 238+66*(.5-.5*cos(t*pi/267))+14*sin(t*.026)
        for t in (0,265):
            x,y,_=at(t,0)
            b(x,y,crest(t)/2,8,10,crest(t),ink,'Patina',True,theta)
        for z in (13,45,205):
            b(*at(132,z),269,7,6,verdigris,'Patina',True,theta)
        for j in range(18):
            t=7+14.7*j
            h=crest(t)
            tube(at(t,10),at(t,h+7),1.82,ink)
            tube(at(t,h+6),at(t,h+20),4.7,ink,end=.15)
            for z in (48,202,h-5):
                tube(at(t,z),at(t,z+5),3.3,iron)
            for z in (32,171):
                if j%2:continue
                for i in range(12):
                    def arc(i):
                        a=i*pi/6
                        return at(t+7.35+7.35*cos(a),z+10*sin(a))
                    tube(arc(i),arc(i+1),.92,verdigris,N=5)
        for i in range(32):
            t=i*8.3
            for dz in (0,-17):tube(at(t,crest(t)+dz),at(t+8.3,crest(t+8.3)+dz),2.75,ink)
        b(*at(247,109,-4),32,7,43,green,'Patina',False,theta)
        tube(at(246,92,-11),at(246,128,-11),2.5,brass)
        for h in (92,128):tube(at(246,h,-11),at(246,h,-3),2.4,brass)
        for k in range(4):
            d(s*348,-6253,19+11*k,100-k*4,8,10,shade(ash,.53),'Stone')
        # Tangled creepers at the base of the piers and around the hinges.
        for i in range(37):
            x=s*rand(385,715)
            y=rand(-6490,-6234)
            p=(x,y,-4)
            h=rand(58,228)
            for k in range(12):
                q=(p[0]+rand(-14,14),p[1]+rand(-6,9),h*(k+1)/12)
                tube(p,q,rand(.5,1.7),umber,'Bark',5)
                for j in range(4):
                    a=rand(0,pi*2)
                    w=rand(4,10)
                    v=(q[0]+2*w*cos(a),q[1]+2*w*sin(a),q[2]+rand(-4,16))
                    face('Vine','Ink',[q,(q[0]-w*sin(a),q[1]+w*cos(a),q[2]+5),v,
                        (q[0]+w*sin(a),q[1]-w*cos(a),q[2]+5)],shade((.045,.099,.046),rand(.37,1.36)),False)
                p=q
    for j in range(25):
        x=-372+j*31
        d(x,-6253,431,30.5,16,8,shade(ash,.55),'Stone')
        d(x,-6253,361,30.5,16,6,shade(ash,.42),'Stone')
    # A red wax seal at the eye-level break.
    for s in [-1,1]:
        p=(s*348+17,-6260,167)
        tube(p,(p[0],-6262,167),6.5,red,'Patina',18)
        d(p[0],-6262,167,8,2,9,red)
    # Low sedge grows through both broken shoulders of the path.
    for i in range(1620):
        y=rand(-6860,-1950)
        x=rng.choice([-1,1])*rand(265,488)
        if y<-5990 and abs(x)<360:x*=1.44
        for j in range(6):
            a=rand(0,pi*2)
            h=rand(9,52)
            w=rand(.5,1.9)
            face('Banks','Ink',[(x-w,y-w,-4),(x+w,y+w,-4),(x+h*.4*cos(a),y+h*.4*sin(a),h)],
                 shade((.17,.184,.068),rand(.38,1.3)),False,[(0,0),(1,0),(.5,1)])

def finish_wall(x1,x2,y,hand,greenroom=False):
    # Glazed tiles with chipped corners, uneven glaze, dirty joints and missing tiles.
    n=max(1,round((x2-x1)/22))
    step=(x2-x1)/n
    for j in range(14):
        for i in range(n):
            x=x1+step*(i+.5)
            z=21+22*j
            if rng.random()<.043:continue
            c=mint if greenroom else jade if j<5 else (.59,.608,.553)
            if j==5:c=verdigris
            col=shade(c,rand(.73,1.12)*(.66 if j in (0,13) else 1))
            d(x,y,z,step-.54,1.7,21.4,col,'Ceramic')
            if rng.random()<.115:
                ox=x+rand(-8,7)
                for k in range(4):
                    d(ox+rand(-3,3),y+hand, z+rand(-9,9),rand(.6,2.6),.32,rand(1,5),dirty,'Lime')
    for j in range(9):
        x=rand(x1,x2)
        for k in range(5):
            h=rand(12,93)
            d(x+rand(-6,6),y+hand*1.11,307-h*.5,rand(.4,1.83),.35,h,shade(umber,rand(.55,1.14)),'Patina')

def clinic():
    area('Glaze')
    for x1,x2 in [(-6575,-5968),(-5731,-4476),(-4244,-3380)]:
        finish_wall(x1,x2,-223,1)
    for x1,x2 in [(-6575,-5597),(-5384,-3849),(-3631,-3380)]:
        finish_wall(x1,x2,225,-1)
    for x1,x2 in [(-5070,-4476),(-4244,-3380)]:
        finish_wall(x1,x2,-247,-1,True)
    for x in (-5078,-3382):
        for i in range(28):
            for j in range(14):
                if rng.random()>.063:
                    d(x,-884+i*23,21+22*j,1.8,22.5,21.5,shade(mint if j!=5 else green,rand(.65,1.09)),'Ceramic')
    # Twin lamps in weathered metal housings, cable and porcelain clips.
    for i,x in enumerate(range(-6230,-2510,495)):
        d(x,-9,309,69,156,8,iron,'Steel')
        for s in (-1,1):
            d(x+s*31,-9,304,3,157,10,green)
            d(x,-9+s*76,304,60,4,10,green)
            tube((x,-9+s*66,310),(x,-9+s*66,339),1.2,iron,'Steel')
        for off in (-17,0,17):
            tube((x+off,-80,302),(x+off,63,302),3.1,
                 (.46,.59,.54) if i in (1,4) else (.035,.093,.092) if i==2 else (.69,.955,1),'Glow',12)
            for y in (-81,64):d(x+off,y,303,8,6,10,bone,'Ceramic')
    for s in (-1,1):
        for i in range(5):
            x=-3420-332*i
            d(x,s*204,296,3,28,4,green)
        for z in (280,287):
            tube((-6540,s*207,z),(-3390,s*207,z),2,iron,'Steel')
        d(-6573,s*45,167,6,84,176,(.136,.26,.26),'Glow')
        for z in range(85,264,37):d(-6566,s*45,z,9,88,4,iron)
    area('Waiting')
    sign(24,-3349,-462,221,1,0,136)
    sign(3,-3323,-176,249,1,0,109)
    for x in (-3312,-3333):
        tube((x,-176,258),(x,-176,337),1.4,iron)
    # Records window with grilles, ledgers, number slips and three waiting chairs.
    b(-2770,-570,49,334,59,98,jade,'Lime')
    b(-2770,-563,101,352,68,8,wood,'Wood')
    for x in (-2930,-2610):
        b(x,-571,215,10,10,224,green,'Patina')
    for z in (176,275,316):d(-2770,-572,z,324,6,5,green)
    for x in range(-2913,-2616,16):
        tube((x,-572,177),(x,-572,316),1.16,iron)
    sign(1,-2771,-564,236,0,1,121)
    ledger(-2820,-548,105,-.2)
    phone(-2664,-548,105)
    for i in range(32):
        d(rand(-2910,-2870),rand(-568,-539),105+i*.32,12,15,.31,shade(paper,rand(.55,1)),'Cloth',rand(-.14,.14))
    for x in (-2584,-3155):
        bench(x,368,0,pi,177)
    for k in range(14):
        x,y=rand(-3160,-2640),rand(244,312)
        d(x,y,.69,rand(10,21),rand(12,31),.4,shade(paper,rand(.47,1.0)),'Cloth',rand(-1,1))
    for x,y in ((-3660,157),(-4030,-165),(-4790,164),(-5420,-159),(-6160,162)):
        for j in range(3):
            size=rand(31,51)
            c=shade(dirty,rand(.63,1.33))
            a=rand(-.26,.23)
            b(x,y,16+31*j,size,35,30,c,'Cloth',True,a)
            d(x,y,30+31*j,size+4,39,4,shade(c,.81),'Cloth',a)
            d(x,y-18*(1 if y>0 else -1),15+31*j,21,1,10,paper,'Cloth')
            if rng.random()<.55:break
        ao(x,y,0,89,81)
        for k in range(16):
            d(x+rand(-74,54),y+rand(-48,48),rand(.62,1.18),rand(7,19),rand(8,26),.25,
              shade(paper,rand(.25,.87)),'Cloth',rand(-1,1))
    # Dark water near the edges, clean strip through the central path.
    for i in range(65):
        x=rand(-6500,-3370)
        y=rng.choice([-1,1])*rand(63,189)
        r=rand(15,60)
        edge=[]
        for j in range(19):
            a=j*2*pi/19
            edge.append((x+r*rand(.55,1.31)*cos(a),y+r*.55*sin(a),.41+i*.002))
        for j in range(19):
            face('Flashes','Film',[(x,y,.49),edge[j-1],edge[j]],iron,False,[(0,0),(1,0),(1,1)])
    # A real, single sliding leaf on an overhead track. Pivot is updated by the mode.
    area('Shutter')
    def part(dx,z,l,w,h,c,dy=0):
        b(-4360+dx,-253+dy,z,l,w,h,c,'Patina',True)
    part(0,110,201,6,215,(.149,.265,.218))
    for s in (-1,1):
        for z in (38,92):
            part(s*46,z,82,9,46,green)
            part(s*46,z,74,10,39,olive)
        part(s*46,160,82,10,72,ink)
        for dx in (-25,0,25):part(s*46+dx,160,2,12,72,verdigris)
        part(s*95,110,5,10,215,iron)
        part(-83,100,3,4,26,brass,s*9)
        for z in (87,113):part(-83,z,4,17,3,brass,s*8)
    area('Runner')
    d(-4260,-250,223,422,15,7,iron,'Steel')
    sign(3,-4360,-216,250,0,1,157,38)
    for x in (-4469,-4251):
        d(x,-218,202,11,6,12,brass,'Steel')
    for k in range(2):
        d(-4563,-214,151+26*k,31,6,18,shade(ash,.76),'Ceramic')
        for i in range(4):d(-4575+8*i,-209,152+26*k,3,4,7,umber)

def treatment():
    area('Operating')
    # Articulated examination couch, foot toward the centre of the room.
    x,y=-3780,-543
    b(x,y,8,71,119,13,iron,'Steel')
    b(x,y,34,39,56,53,green,'Patina')
    tube((x,y,43),(x,y,75),14,steel,'Steel',18)
    b(x,y,73,87,106,12,iron,'Steel')
    b(x,y,83,82,102,9,shade(olive,.45),'Patina')
    def slab(base,L,slope,th,mat,c):
        def p(i,j,z):
            return (x+i,base+j*cos(slope)-z*sin(slope),82+j*sin(slope)+z*cos(slope))
        q=[p(i,j,z) for z in (th,-th) for i,j in ((-41,0),(-41,L),(41,L),(41,0))]
        for inds in ((0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)):
            face('Couch',mat,[q[i] for i in inds],c,True)
        for s in [-1,1]:
            tube(p(43*s,0,0),p(43*s,L,0),2.2,steel,'Steel',12)
            for j in [6,L-6]:
                tube(p(41*s,j,0),p(49*s,j,0),3.6,iron,'Steel',11)
        for i in range(58):
            a,j=rand(-37,37),rand(1,L-6)
            face('Cracks','Ink',[p(a,j,th+.12),p(a+.7,j,th+.12),p(a+1,j+5,th+.12)],
                 shade(umber,rand(.28,1.18)),False,[(0,0),(1,0),(1,1)])
    slab(y-151,108,.0,6,'Steel',(.26,.29,.24))
    slab(y+49,108,.98,6,'Steel',(.33,.37,.33))
    for s in (-1,1):
        tube((x+48*s,y+4,61),(x+48*s,y+76,122),2.6,steel,'Steel')
        tube((x+48*s,y-41,76),(x+48*s,y+50,76),3,steel,'Steel')
        for j in (-1,1):tube((x+34*s,y+51*j,8),(x+34*s,y+51*j,0),7,ink)
    ao(x,y,0,184,307)
    # Two surgical reflectors. Five recessed lenses surround each central grip.
    for i,(cx,cy,cz) in enumerate([(-3810,-573,219),(-4225,-651,241)]):
        a=(cx+47,cy-91,302)
        tube((a[0],a[1],342),a,4.1,iron,'Steel',16)
        tube(a,(cx,cy,286),3.8,steel,'Steel')
        tube((cx,cy,286),(cx,cy,cz+32),4.2,steel,'Steel')
        normal=(-.64,.64,-.42426)
        def pt(u1,v,h):
            return (cx+.7071*u1+.3*v+normal[0]*h,cy+.7071*u1-.3*v+normal[1]*h,cz-.90554*v+normal[2]*h)
        def barrel(u1,v,z1,z2,r,c,key='Steel',r2=None):
            tube(pt(u1,v,z1),pt(u1,v,z2),r,c,key,24,r2)
        barrel(0,0,-21,0,16,ash,'Patina',35)
        barrel(0,0,0,5,35,steel)
        barrel(0,0,5,5.4,34,bone,'Patina',.001)
        barrel(0,0,-21,-21.2,16,bone,'Patina',.001)
        for j in range(5):
            dx,dy=19.3*cos(2*pi*j/5),19.3*sin(2*pi*j/5)
            barrel(dx,dy,5,8,10.3,iron)
            barrel(dx,dy,8,8.3,10.2,ink,'Ink',.01)
            barrel(dx,dy,8.4,11,7.9,(.12,.24,.21),'Nickel',5)
            barrel(dx,dy,11,11.4,5,(.38,.52,.36) if j==i else (.03,.053,.064),'Glow',.01)
        barrel(0,0,5,17,2,steel)
        for s in [-1,1]:
            tube(pt(s*37,0,-3),pt(s*37,-40,0),1.6,iron,'Steel')
            tube(pt(s*37,-40,0),(cx,cy,cz+32),2,iron,'Steel')
    # Enamel stool and instrument stand against the wall, out of the route.
    for j in range(5):
        a=2*pi*j/5
        p=(-3530+23*cos(a),-537+23*sin(a),5)
        tube((-3530,-537,12),p,1.7,iron)
        tube(p,(p[0],p[1],1),4,ink)
    tube((-3530,-537,7),(-3530,-537,60),4.6,steel,'Steel')
    tube((-3530,-537,56),(-3530,-537,65),24,umber,'Patina',24)
    tube((-3530,-537,65),(-3530,-537,65.1),24,umber,'Patina',24,.001)
    for y1 in (-376,-709):
        tube((-3410,y1,2),(-3410,y1,337),4.4,green)
        for z in range(18,310,57):tube((-3410,y1,z),(-3410,y1,z+6),5.8,iron)
    # Fractured privacy screens behind the cart.
    for j in range(17):
        x1=-4225+22*j
        d(x1,-866,182,20,5,rand(159,181),shade(green,rand(.57,1.08)),'Patina')
    for z in (107,156,234,263):d(-4048,-859,z,384,6,5,iron)

def clearance():
    # The earlier intake doors are one shared mesh. Rebuild the other leaves locally
    # so only the sliding door remains in the treatment opening.
    for suffix in ('Patina','Patina_Detail','Glass_Detail','Steel_Detail'):
        old=existing['Arrival_Intake_'+suffix]
        old.set_actor_hidden_in_game(True)
        old.static_mesh_component.set_visibility(False,True)
        old.static_mesh_component.set_collision_profile_name(u.Name('NoCollision'))
    area('SideDoors')
    leaf(-2410,148,0,pi+.22,134,jade)
    leaf(-2410,-148,0,pi-.08,132,green)
    leaf(2410,148,0,-.76,142,green)
    leaf(-5948,-248,0,-1.48,94,jade)
    for i,x in enumerate((-5490,-3740)):
        leaf(x+88,247,0,pi-.9-i*.53,90,green)
    # The disc light and the reading lamp define two different targets.
    lamp('Reflector',(-3896,-558,186),410,326,(183,225,214),True)
    lamp('Ledger',(-4545,-621,164),87,187,(250,219,158),True)
    lamp('Tubing',(-4461,-378,253),103,319,(156,199,189))
    pp=existing['Evening exposure']
    cfg=pp.get_editor_property('settings')
    setp(cfg,color_gain=u.Vector4(.922,1.013,.96,1.),color_saturation=u.Vector4(.76,.74,.77,1.))
    setp(pp,settings=cfg)
    # Cart linen and folded compression cloth.
    area('Linens')
    for j in range(4):
        d(-4052,-614,56.9+j*2.7,49-j*2,29,2.6,shade(chalk,.57+j*.083),'Cloth',.04*j)
    for i in range(17):
        d(-3890+rand(-33,68),-747+rand(-5,54),.48+i*.04,rand(6,21),rand(11,21),.28,
          shade(chalk,rand(.4,.97)),'Cloth',rand(-1.2,1.2))
    for j in range(3):
        d(-3758,-633,89+j*2.4,31,21,2.4,shade(chalk,.62+j*.07),'Cloth',.06*j)
    # Hinged arm rests.
    for side in (-1,1):
        x=-3780+side*51
        d(x,-506,107,15,58,6,ink,'Patina')
        for y in (-522,-490):
            rod('Struts','Steel',(x,y,75),(x,y,104),1.9,steel)

dialogue()
dusk()
wrought()
clinic()
treatment()
clearance()
mats={'Ink':load('/Game/BenRenZaiChang/Arrival/Materials/M_Arrival_Ink'),
      'Nickel':load('/Game/BenRenZaiChang/Arrival/Materials/M_Arrival_Nickel'),
      'Film':load('/Game/BenRenZaiChang/Arrival/Materials/M_Arrival_Runoff'),'Glow':glow()}

def commit():
    count=0
    for (n,solid,key),(pts,uvs,colors,ids) in sorted(batches.items()):
        pivot=mix([min(a) for a in zip(*pts)],[max(a) for a in zip(*pts)],.5)
        path=DEST+'/Meshes/SM_Opening_'+n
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
        a=spawn(u.StaticMeshActor,'Opening_'+n,'Opening/'+n.split('_')[0],pivot)
        c=a.static_mesh_component
        if n.startswith('Shutter_'):
            c.set_mobility(u.ComponentMobility.MOVABLE)
            setp(a,tags=[u.Name('TreatmentDoor')])
        c.set_static_mesh(mesh)
        c.set_material(0,mat)
        c.set_collision_profile_name(u.Name('BlockAll' if solid else 'NoCollision'))
        if not solid and not n.startswith(('Fittings','Glaze','Latch','Operating')):
            setp(c,cast_shadow=False)
        count+=len(ids)
    require(levels.save_map(world,LEVEL),'Save chapter')
    u.log('OPENING_CREATED '+str((LEVEL,len(batches),count)))

commit()