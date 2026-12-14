"""Build a continuous, playable Rongpu campus with the existing clinic kit. Units are cm."""
from pathlib import Path
import runpy
import unreal as u

source=Path(__file__).resolve().parents[1]/'GateStudy'/'Interior'/'Build.py'
kit=runpy.run_path(str(source),init_globals={'RAIN_IMPORT_ONLY':True})
globals().update({k:v for k,v in kit.items() if not k.startswith('_')})
TEST='/Game/Maps/Asylum/L_Asylum_Blockout_01'
DEST=BASE+'/Campus'
require(not assets.does_asset_exist(TEST),'Destination already occupied')
require(levels.load_map(LEVEL),'Original hospital required')
trees=[]
for actor in actors.get_all_level_actors():
    label=actor.get_actor_label()
    if label.startswith('Fig_') and isinstance(actor,u.StaticMeshActor):
        trees.append((label,actor.static_mesh_component.static_mesh.get_path_name(),actor.get_actor_location()))
require(trees,'Banyan missing')
world=levels.new_blank_map(False)
mode=u.load_class(None,'/Script/WastelandAdventure.WACampusMode')
require(mode,'Build editor first')
setp(world.get_world_settings(),default_game_mode=mode)
spawn(u.PlayerStart,'South approach','Site',(0,-6630,103),u.Rotator(yaw=90))

def lighting():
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
    setp(c,source_type=u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP,cubemap=load(BASE+'/Textures/T_qwantani_dusk_1_puresky_hdri'),
         intensity=1.06,lower_hemisphere_is_black=True,lower_hemisphere_color=u.LinearColor(.095,.08,.068,1.),
         light_color=u.Color(r=255,g=231,b=212,a=255))
    fog=spawn(u.ExponentialHeightFog,'Hill mist','Lighting',(0,0,0))
    c=fog.get_component_by_class(u.ExponentialHeightFogComponent)
    setp(c,fog_density=.062,fog_height_falloff=.09,start_distance=1800.)



def tree(x,y,scale):
    for key,path,p in trees:
        actor=spawn(u.StaticMeshActor,key,'Trees',
                    (x+(p.x-1830)*scale,y+(p.y-555)*scale,p.z*scale))
        c=actor.static_mesh_component
        c.set_static_mesh(u.load_asset(path))
        actor.set_actor_scale3d(V(scale,scale,scale))
        c.set_collision_profile_name(u.Name('BlockAll' if 'Trunk' in key else 'NoCollision'))

def grounds():
    area('Ground')
    # The floor around the east service stair is open down to the cellar.
    for l,r,bottom,top in [(-9000,2400,-7000,7000),(2400,9000,-7000,-1200),
                            (2400,9000,1200,7000),(7000,9000,-1200,1200)]:
        b((l+r)/2,(bottom+top)/2,-32,r-l,top-bottom,56,olive,'Moss')
    b(0,0,-508,52000,52000,140,green,'Moss')
    floor_slab(-2400,2400,-1900,1900,0)
    floor_slab(-410,410,-6990,-1900,0)
    for side in [-1,1]:
        b(side*8990,0,158,28,14000,326,plaster)
        b(0,side*6990,158,18000,28,326,plaster)
        b(side*4680,-6200,140,8640,30,284,plaster)
        b(side*348,-6200,185,86,94,380,ash)
        b(side*348,-6200,369,111,121,16,green,'Stone')
        # Recessed open iron leaves.
        for k in range(19):
            pipe((side*307,-6190+k*16,4),(side*307,-6190+k*16,281),2.9,iron,'Patina',True)
        for h in (12,94,246,271):
            b(side*307,-6046,h,10,303,7,iron,'Patina')
        for i in range(5):
            x,y=side*454,-5730+i*825
            d(x,y,183,12,12,372,green)
            d(x,y,368,68,43,20,ash,'Steel')
            bounce('Lamp'+str(x)+str(i),x,y,336,627,3900,True)
        for j in range(5):
            tree(side*(1350+rand(-225,225)),-5200+j*715,rand(.7,1.17))
        for j in range(6):
            tree(side*(7420+rand(-185,185)),-4100+j*1690,rand(.9,1.4))
        for i in range(2):
            x=side*1330
            y=-1000+2050*i
            b(x,y,15,977,489,35,ash,'Stone')
            b(x,y,34,936,446,16,green,'Moss')
            tree(x,y,.8)
        bench(side*508,0,0,-side*pi/2,263)
    b(0,-6200,396,793,97,78,green,'Patina')
    sign(28,0,-6251,398,0,-1,300)
    area('Porter')
    floor_slab(525,1025,-5950,-5500,0)
    ceiling(525,1025,-5950,-5500,300)
    wall('Y',525,-5950,-5500,0,300,[(-5720,159,None)])
    wall('Y',1025,-5950,-5500,0,300)
    outside_windows(525,1025,-5950,0,300,2,-1)
    wall('X',-5500,525,1025,0,300)
    counter(805,-5585,0)
    phone(805,-5585,84)
    area('Court')
    tree(0,0,1.36)
    for i in range(32):
        a=pi*i/16
        b(299*cos(a),299*sin(a),18,35,60,36,ash,'Stone',True,a)
    for i in [-1,1]:
        sign(20 if i<0 else 21,i*700,-620,146,0,-1,218)
        for dx in [-82,82]:
            pipe((i*700+dx,-620,0),(i*700+dx,-620,169),4,green,'Steel',True)

def main():
    area('Main')
    floor_slab(-3600,3600,1900,5300,0)
    for level in range(6):
        z=level*360
        for side in [-1,1]:
            wall('Y',3600*side,1900,5300,z,360)
        outside_windows(-3600,3600,5300,z,360,18,1)
        if level==0:
            wall('X',1900,-3600,3600,0,360,[(-2880,256,0),(0,532,None),(2880,256,6)])
        else:
            outside_windows(-3600,3600,1900,z,360,18,-1)
        d(0,1874,z+346,7270,72,27,ash,'Stone')
        if level>=2:
            b(0,1950,z+177,7175,26,347,(.061,.105,.107),'Stone')
    b(0,3600,2170,7300,3500,34,dirty,'Stone')
    # Stair tower and six recessed, vertically separated window bays.
    for i in range(6):
        d(1400,1802,180+i*360,642,162,358,jade)
        for k in range(4):
            d(1190+140*k,1716,191+i*360,98,21,233,window,'Glass')
        d(1400,1709,19+i*360,681,207,29,plaster,'Stone')
    d(1400,1800,2192,714,285,64,green)
    b(0,1555,315,1750,690,44,plaster)
    for x in [-765,765]:
        b(x,1290,149,55,55,298,ash)
    sign(28,0,1201,311,0,-1,326)
    sign(29,0,1883,275,0,-1,152)
    area('Lobby')
    # 20 real treads. No collision proxy or teleport over the landing.
    for l,r,front,back in [(-3600,940,1900,5300),(1740,3600,1900,5300),
                            (940,1740,1900,2900),(940,1740,3300,5300)]:
        floor_slab(l,r,front,back,360,20)
    ceiling(-3600,3600,1900,5300,700,20)
    steps(940,3100,0,20,1,0,380,18,40)
    for y in (2900,3300):
        rail((940,y,6),(1740,y,360))
        rail((940,y,360),(1740,y,360))
    rail((940,2900,360),(940,3300,360))
    sign(16,925,2850,192,-1,0,118)
    counter(-658,2870,0,513,103)
    phone(-561,2866,84)
    ledger(-731,2866,84)
    sign(12,-658,2814,53,0,-1,163)
    for h in (0,360):
        for x in range(-3000,3300,1000):
            for y in [2360,3710,4830]:
                striplight(x,y,h+316)
                bounce('Tower'+str((x,y,h)),x,y,h+211,811,3980,y==2360)
    area('Inner')
    wall('X',3970,-3600,3600,0,340,[(-2250,220,13),(0,345,14),(2300,225,15)])
    for side in [-1,1]:
        wall('Y',side*951,3970,5300,0,340,[(4650,205,None)])
        for k in range(3):
            bench(side*(1250,1680,3220)[k],3845,0,0,291)
            if k!=1:
                b(side*864,4160+k*480,168,52,52,336,green)
    for x in [-3160,-2500,-1800]:
        bed(x,5060,0,1)
        bed(x,4220,0,2)
    for x in [1660,2690]:
        for y in [4210,4930]:
            bench(x,y,0,pi,323)
    bench(3120,5130,0,.5,90)
    clock_face(2610,5276,210,-1)
    area('Duty')
    wall('X',3940,-3600,3600,360,340,[(-2380,215,19),(0,220,18),(2260,218,17)])
    for x in (-1150,1150):
        wall('Y',x,3940,5300,360,340,[(4580,222,None)])
    counter(2210,4850,360,352)
    ledger(2180,4850,444)
    cabinet(-880,5220,360,18,True,-1)
    for j in range(12):
        bench(-2880+238*j,2075,360,pi,92)
    sign(30,2010,1920,556,0,1,142)
    sign(27,-3100,1920,572,0,1,108)

def wings():
    for s in (-1,1):
        west=s<0
        end=900 if west else 1200
        outer=6600 if west else 7000
        l,r=sorted((s*2400,s*outer))
        area('Clinic' if west else 'Workshop')
        ceiling(l,r,-end,end,341)
        wall('Y',s*2400,-end,end,0,341,[(0,322,0 if west else 6)])
        wall('Y',s*outer,-end,end,0,341)
        outside_windows(l,r,-end,0,341,10,-1)
        wall('X',end,l,r,0,341,[(s*2880,276,23)])
        if west:
            floor_slab(l,r,-end,end,0)
        else:
            for x0,x1,y0,y1 in [(2400,3290,-end,end),(4120,7000,-end,end),
                                 (3290,4120,-end,401),(3290,4120,799,end)]:
                floor_slab(x0,x1,y0,y1,0)
        for k in range(4):
            x=s*(2910+k*1030)
            striplight(x,0,332)
            for y in [-526,520]:
                bounce(('West' if west else 'East')+str((k,y)),x,y,197,869,3810,west)
        # Two covered links allow a continuous loop through the main lobby.
        left,right=sorted((s*2590,s*3170))
        floor_slab(left,right,end,1900,0)
        ceiling(left,right,end,1900,325)
        for x in (left,right):
            b(x,(end+1900)/2,49,24,1900-end,98,jade)
            for y in (end+36,1510,1864):
                b(x,y,159,24,32,323,ash)
        striplight(s*2880,1530,317,pi/2)
    area('Treatment')
    wall('X',-235,-6600,-3370,0,341,[(-5850,211,4),(-4360,210,3)])
    wall('Y',-5090,-900,-235,0,341)
    wall('X',237,-6600,-3370,0,341,[(-5490,188,11),(-3740,188,2)])
    bench(-3730,725,0,0,345)
    counter(-4540,-657,0,208,82)
    d(-4540,-657,90,204,79,12,jade,'Cloth')
    cart(-4050,-622,0)
    tray(-4050,-622,90)
    drip(-4690,-612,0)
    cabinet(-6350,818,0,9,True,-1)
    rack(-6020,-772,0,340,True)
    clock_face(-4470,-877,219)
    area('Works')
    wall('X',-320,2400,7000,0,341,[(3310,222,7),(5620,212,6)])
    counter(3380,-938,0,481)
    cabinet(4690,-1141,0,12)
    rack(5920,1070,0,318)
    wall('Y',5520,210,1200,0,341,[(681,228,11)])
    wall('X',210,5520,7000,0,341,[(6490,219,None)])
    area('Basement')
    floor_slab(2400,7000,-1200,1200,-360)
    for x in (2400,7000):
        wall('Y',x,-1200,1200,-360,342)
    for y in (-1200,1200):
        wall('X',y,2400,7000,-360,342)
    b(3295,600,-9,10,398,18,floorcolor,'Terrazzo')
    steps(4100,600,-360,20,-1,0,398,18,40)
    for y in (401,799):
        rail((4100,y,-354),(3300,y,0))
        rail((3290,y,0),(4118,y,0))
    rail((4120,401,0),(4120,799,0))
    sign(34,3240,385,145,0,-1,200)
    for x in (3070,4510,5610,6580):
        for y in (-660,432):
            bounce('Cellar'+str((x,y)),x,y,-157,711,3970,x<4600)
            striplight(x,y,-29)
    wall('X',52,2400,7000,-360,340,[(2870,213,9),(4560,239,8),(6270,225,34)])
    wall('Y',5230,-1200,52,-360,340,[(-508,237,34)])
    clock_face(4070,-1175,-144)
    for x in (3260,3830,4850):
        cart(x,-877,-360)
        tray(x,-877,-270)
        bench(x,-154,-360,0,205)
    for i in range(8):
        pipe((2430,-1090+i*29,-80),(6980,-1090+i*29,-80),8,iron)
    for x in range(4900,6570,275):
        b(x,931,-246,228,390,228,green,'Patina')
        for h in range(7):
            d(x,733,-233+h*11,185,11,4,black)
    counter(6270,-929,-360,301,101)
    phone(6350,-930,-276)
    ledger(6230,-916,-276)
    for x in [6140,6290]:
        d(x,-948,-250,81,32,54,iron)
        for i in range(8):
            d(x,-930,-268+i*6,70,4,2,black)
    for x in (5680,6750):
        for k in range(16):
            b(x+k*14-110,-216,-184,4,8,338,green,'Steel')

def finish():
    total=0
    for (name,solid,key),(pts,uvs,cols,ids) in sorted(batches.items()):
        lo=[min(axis) for axis in zip(*pts)]
        hi=[max(axis) for axis in zip(*pts)]
        pivot=mix(lo,hi,.5)
        path=DEST+'/SM_Campus_'+name
        mat=material(key)
        mesh=load(path)
        if not mesh:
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
        actor=spawn(u.StaticMeshActor,'Campus_'+name,'Campus/'+name.split('_')[0],pivot)
        c=actor.static_mesh_component
        c.set_static_mesh(mesh)
        c.set_material(0,mat)
        c.set_collision_profile_name(u.Name('BlockAll' if solid else 'NoCollision'))
        if key in ['Glass','Water','Letters','Pane','Contact']:
            setp(c,cast_shadow=False)
        total+=len(ids)
    require(levels.save_map(world,TEST),'save level')
    u.log('CAMPUS SAVED '+str((TEST,len(batches),total)))

lighting()
grounds()
main()
wings()
view('Gate',(0,-6570,163),3,90,83)
view('Overview',(9400,-15100,13100),-36,124,70)
finish()
