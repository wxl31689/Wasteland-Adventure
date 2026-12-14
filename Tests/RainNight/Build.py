"""Generate the First Witness map in UE 5.9 from the reviewed Rongpu interior."""
from pathlib import Path
import runpy
import unreal as u

source = Path(__file__).resolve().parents[1]/'GateStudy'/'Interior'/'Build.py'
kit = runpy.run_path(str(source),init_globals={'RAIN_IMPORT_ONLY':True})
globals().update({k:v for k,v in kit.items() if not k.startswith('_')})
TEST=BASE+'/Lvl_RainNight'
night=BASE+'/Night'
world=levels.load_map(LEVEL)
require(world,'Missing original clinic')
if assets.does_asset_exist(TEST):
    require(globals().get('REFINE_DRAFT',False),'Night map already exists')
mode=u.load_class(None,'/Script/WastelandAdventure.WARainMode')
require(mode,'Compile WastelandAdventureEditor first')
setp(world.get_world_settings(),default_game_mode=mode)
starts=[a for a in actors.get_all_level_actors() if isinstance(a,u.PlayerStart)]
require(len(starts)==1,starts)
starts[0].set_actor_location_and_rotation(V(-7130,0,94),u.Rotator(),False,False)
starts[0].set_actor_label('Tomorrow at eight')
u.log('RAIN_NIGHT map ready')

def bulb(label,p,tint,flux,r=595,tag=None):
    a=spawn(u.PointLight,'RN_'+label,'Night/Light',p)
    c=a.get_component_by_class(u.PointLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    setp(c,intensity_units=u.LightUnits.LUMENS,intensity=float(flux),
         light_color=u.Color(r=tint[0],g=tint[1],b=tint[2],a=255),
         attenuation_radius=float(r),source_radius=29.,cast_shadows=False)
    if tag:
        setp(a,tags=[u.Name(tag)])

def drum(x,y,z,r,h,t,key='Wood',solid=False,n=32):
    pipe((x,y,z),(x,y,z+h),r,t,key,solid,n)
    for i in range(n):
        ps=[(x+r*cos(j*2*pi/n),y+r*sin(j*2*pi/n),z+h) for j in [i+1,i]]
        ps.insert(0,(x,y,z+h))
        face(area.__globals__['name'],key,ps,t,solid,
             [(.5+(a-x)/158,.5+(b-y)/158) for a,b,c in ps])

def room(label,x0,x1,y,r,z,col):
    area(label)
    floor_slab(x0-10,x1+10,y-r-10,y+r+10,z)
    ceiling(x0-10,x1+10,y-r-10,y+r+10,z+320)
    for s in [-1,1]:
        wall('X',y+s*r,x0,x1,z,320,color=col)
    for x in [x0,x1]:
        wall('Y',x,y-r,y+r,z,320,color=col)

def shutters(x,y):
    d(x,y,168,9,311,157,umber,'Wood')
    for j in range(-4,5):
        d(x-6,y+j*32,168,4,29,146,window,'Glass')
        for h in range(105,245,32):
            d(x-10,y+j*32,h,3,33,2,green)
    for s in [-1,1]:
        for i in range(12):
            d(x-19+4*cos(i*1.65),y+(140-i*5)*s,155,5,6,195+rand(-3,3),shade(olive,.8+.24*cos(i*1.65)),'Cloth')
    d(x-15,y,261,4,360,7,wood,'Wood')
    d(x-11,y,79,27,331,8,wood,'Wood')

def family():
    room('Home',-7430,-5960,0,430,0,olive)
    wall('Y',-6340,-430,430,0,320,[(0,233,None)],olive)
    leaf(-6350,112,0,-1.57,110,green,True)
    shutters(-5977,-30)
    counter(-6160,-340,0,240)
    cabinet(-6250,383,0,3,False,-1)
    bottles(-6200,-340,84)
    counter(-6800,-360,0,338)
    phone(-6710,-350,84)
    bottles(-6910,-351,84,4)
    clock_face(-6780,-416,212)
    bench(-6880,367,0,0,302)
    rack(-7180,-367,0,213)
    for x in [-7210,-6900,-6590,-6280]:
        d(x,0,304,18,840,26,umber,'Wood')
    for j in [-1,1]:
        d(-6355,j*155,171,4,23,133,red,'Cloth')
        for i in range(5):
            d(-6358,j*155,124+i*23,2,10,12,brass,'Steel',.1)
    # Three place settings. One ticket and an empty centre until the return.
    x=-6660
    ao(x,0,0,286,273)
    drum(x,0,72,85,6,wood,'Wood',True,64)
    drum(x,0,0,32,7,umber,'Wood',True)
    drum(x,0,6,12,67,umber,'Wood',True)
    for j,a in enumerate([0,1.61,-1.68]):
        ca,sa=cos(a),sin(a)
        xx,yy=x+109*ca,109*sa
        b(xx,yy,45,45,46,5,wood,'Wood',True,a)
        for f in [-1,1]:
            for g in [-1,1]:
                d(xx+f*18*ca-g*18*sa,yy+f*18*sa+g*18*ca,23,4,4,46,umber,'Wood',a)
            d(xx+20*ca-f*19*sa,yy+20*sa+f*19*ca,68,4,4,49,wood,'Wood',a)
        d(xx+20*ca,yy+20*sa,86,5,40,12,wood,'Wood',a)
        xx,yy=x+54*ca,54*sa
        drum(xx,yy,78,12,1.4,chalk,'Ceramic')
        for k in range(5):
            drum(xx,yy,79+k*1.44,5+k,1.46,jade if k==3 else paper,'Ceramic',False,16)
        for k in [16,18]:
            d(xx-sa*k,yy+ca*k,79,26,1,1,umber,'Wood',a)
    ledger(x-46,0,78,1.53,False)
    pipe((x,0,320),(x,0,224),1.2,black)
    for j in range(9):
        drum(x,0,218+2*j,25-j*2,2.1,jade,'Patina')
    drum(x,0,209,6,9,paper,'Ceramic')
    bulb('Dining',(x-18,-9,194),(255,182,108),418)
    bulb('Kitchen',(-6103,-112,166),(145,196,226),213)
    bulb('Window',(-6902,-282,182),(231,164,113),118)
    area('Cake')
    drum(x,0,78,28,2,red,'Ceramic')
    drum(x,0,80,24,14,paper,'Ceramic')
    drum(x,0,93,25,3,chalk,'Ceramic')
    for i in range(24):
        a=pi*i/12
        xx,yy=x+21*cos(a),21*sin(a)
        drum(xx,yy,96,2.8,3,red if i%3==0 else chalk,'Ceramic',False,8)
        if i%3==0:
            drum(x+14*cos(a),14*sin(a),96,1,12,red,'Ceramic',False,8)
            drum(x+14*cos(a),14*sin(a),108,.48,2,black,'Steel',False,6)
    bulb('Eight',(x,0,127),(255,121,42),39,218,'Birthday')

def desk():
    y=2100
    room('TownOffice',-7430,-5960,y,442,0,green)
    shutters(-5976,y)
    cabinet(-6920,y-399,0,11,True)
    cabinet(-6220,y+400,0,3,False,-1)
    bench(-7012,y+362,0,0,317)
    for x in [-7050,-6410]:
        striplight(x,y,316,pi/2)
        bulb('Police'+str(x),(x,y,222),(163,205,218),224)
    for k in [-1,0,1]:
        counter(-6600,y+k*157,0,105,156)
        if k:
            d(-6600,y+k*157,134,4,155,109,green,'Pane')
            for v in [-1,1]:
                pipe((-6600,y+k*157+v*77,83),(-6600,y+k*157+v*77,193),3,iron)
        d(-6600,y+k*157,194,10,157,7,wood,'Wood')
    clock_face(-6370,y-408,231)
    counter(-6210,y-206,0,211)
    phone(-6606,y+50,84)
    ledger(-6617,y,84,1.5)
    for k in range(5):
        ledger(-6599,y-112,84+3*k,rand(-.25,.25))
    d(-6574,y-80,112,6,6,53,green)
    d(-6589,y-80,139,46,5,5,green)
    d(-6619,y-80,132,39,29,14,jade)
    bulb('Desk',(-6629,y-75,119),(255,176,99),65,202)

def grille(x,y,z,offset):
    gap=y+offset
    for start,stop in [(y-548,gap-94),(gap+94,y+548)]:
        m=(start+stop)/2
        b(x,m,z+47,24,stop-start,94,green)
        for i in range(int(start),int(stop),16):
            pipe((x,i,z+94),(x,i,z+320),1.9,iron,'Patina')
        for h in [95,179,255]:
            d(x,m,z+h,11,stop-start,6,iron)
    for t in [-94,94]:
        b(x,gap+t,z+159,22,20,318,green,'Patina')
    b(x,gap,z+281,22,192,78,green,'Patina')

def cellars(y,radio):
    z=-500
    room('Relay' if radio else 'Transfer',8000,10000,y,550,z,green)
    grille(9070,y,z,-243 if radio else 0)
    for k in range(7):
        t=y+436-k*26
        pipe((8020,t,z+267),(9980,t,z+267),9,red if k==1 else iron,'Patina',N=14)
        for x in range(8100,9999,295):
            pipe((x,t,z+267),(x+12,t,z+267),12,steel,'Steel',N=14)
        pipe((9900,t,z+267),(9900,t,z+13),8,iron,'Patina')
    for j,x in enumerate([8330,8920,9610]):
        striplight(x,y-46,z+315,pi/2)
        bulb(('Radio' if radio else 'Mess')+str(j),(x,y-124,z+193),
             (227,64,28) if j==1 else (150,204,203),153,553)
        cabinet(x-114,y-507,z,4,radio)
        if not radio:
            cart(x,y+209,z)
            tray(x,y+209,z+90)
            bench(x,y-327,z,pi,245)
        else:
            # Power racks with switches, ventilation slots and cable runs.
            for k in range(3):
                h=y+94+k*106
                b(x,h,z+102,94,100,204,green,'Patina')
                for i in range(12):
                    d(x-49,h,z+32+i*4,4,74,2,black,'Steel')
                for i in range(4):
                    d(x-52,h+i*18-27,z+117,12,11,16,red if i==2 else iron)
                    d(x-50,h+i*18-27,z+152,7,8,8,brass,'Ceramic')
                pipe((x,h,z+204),(x,h,z+262),3.3,black)
    x=9820 if radio else 9780
    counter(x,y,z,137,255)
    ledger(x-22,y,z+84,1.6)
    if radio:
        phone(x-18,y-77,z+84)
        for k in range(2):
            t=y+52*k-26
            d(x+31,t,z+109,34,51,51,iron)
            for i in range(11):
                d(x+12,t,z+102+2.7*i,4,39,.9,black,'Steel')
            for i in [-13,0,13]:
                pipe((x+12,t+i,z+92),(x+3,t+i,z+92),3,brass,'Steel')
        pipe((x-5,y+66,z+83),(x-5,y+66,z+138),1.7,iron)
        pipe((x-5,y+66,z+138),(x-39,y+54,z+133),3.4,black)
    else:
        clock_face(9602,y-504,z+221)
        cart(8680,y+26,z)
        tray(8680,y+26,z+90)
        sign(24,9056,y,z+267,-1,0,112)
        for i in range(5):
            tray(x-10,y+71,z+84+4*i)

def seven():
    room('Seven',8000,10500,2500,340,3000,jade)
    for i in range(12):
        x=8360+i*162
        bench(x,2720,3000,.1 if i==11 else 0,84)
        d(x,2826,3154,104,9,130,green)
        for a in range(6):
            d(x-41+a*16,2819,3154,13,5,119,(.025,.038,.046),'Glass')
        for h in [3095,3158,3213]:
            d(x,2814,h,103,6,3,iron)
        d(x,2176,3118,99,8,231,shade(green,.55))
        d(x,2182,3162,54,4,57,black,'Steel')
        for k in range(4):
            d(x-21+k*14,2187,3162,3,6,57,iron)
        if i%2==0:
            striplight(x,2500,3318,pi/2)
            bulb('Loop'+str(i),(x,2500,3210),(136,193,187) if i<10 else (255,116,57),115,405)
    clock_face(10142,2824,3235,-1)
    for x in [8140,10383]:
        for y in [2230,2770]:
            b(x,y,3158,36,36,316,ash)
    d(10486,2500,3112,9,169,222,black,'Steel')
    for i in range(16):
        d(10477,2426+i*10,3112,7,3,219,iron)
    ledger(10143,2711,3046,.15)
    area('Echo')
    # A hollow coat appears in the distant backlight on the first pass.
    x,y,z=9760,2500,3000
    for s in [-1,1]:
        pipe((x,y+11*s,z+4),(x,y+9*s,z+91),8,black,'Cloth')
        pipe((x,y+19*s,z+143),(x-6,y+26*s,z+78),6,black,'Cloth')
        d(x-6,y+s*11,z+4,25,13,8,black,'Cloth')
    rod('Echo','Cloth',(x,y,z+52),(x,y,z+144),26,black,False,19,18)
    drum(x,y,z+142,9,14,black,'Cloth')
    drum(x-5,y,z+153,11,20,black,'Cloth')
    drum(x-5,y,z+172,9,4,black,'Cloth')

def ground():
    area('Foothills')
    b(0,0,-58,52000,52000,40,(.11,.132,.062),'Moss')
    # Irregular rice field margins and low banks behind the tree line.
    for i in range(110):
        a=i*2*pi/110
        r=rand(9700,13400)
        x,y=r*cos(a)+2400,r*sin(a)
        rod('Foothills','Moss',(x,y,-53),(x,y,rand(86,650)),rand(830,1700),olive,False,28,11)
    area('Sills')
    for z in [69,357]:
        b(4139,-80,z-9.5,54,2901,18,ash,'Stone')
        d(4139,-80,z+.6,37,2901,1.3,iron,'Steel')
        for x in [4124,4154]:
            d(x,-80,z+1.33,2,2901,.4,brass,'Steel')
    bulb('Morning',(2224,-1743,211),(255,172,75),425,600,'Sunrise')

def epilogues():
    area('Receipt')
    # Bottle, folded clothes and a second manuscript on the duty counter.
    drum(-6688,43,78,5,16,paper,'Ceramic')
    drum(-6688,43,94,3.4,6,paper,'Ceramic')
    drum(-6688,43,100,3.8,2,red,'Steel')
    for k in range(3):
        d(-6841,374,48+k*4,54,36,4,green,'Cloth',.08)
    area('Papers')
    ledger(4393,-1035,153,.18,False)
    ledger(2453,-1924,114,.05,False)
    area('Box')
    for i in [-1,1]:
        d(-6671+i*25,-104,56,2,51,16,paper,'Cloth')
        d(-6671,-104+i*25,56,51,2,16,paper,'Cloth')
    d(-6671,-104,48,50,50,2,paper,'Cloth')
    # Visiting booth, a chair, a pair of corded telephones, two layers of glass.
    room('Visit',-7400,-6250,4160,354,0,green)
    counter(-6760,4160,0,172,680)
    for y in [3990,4330]:
        d(-6760,y,199,7,319,225,(.15,.31,.30),'Pane')
        for j in range(16):
            d(-6758,y-144+19*j,261,4,2,94,steel,'Steel')
        for k in [-1,1]:
            phone(-6760+k*49,y-102*k,84)
            bench(-6760+k*166,y,0,-k*pi/2,80)
        for h in [91,215,305]:
            d(-6760,y,h,16,342,8,green)
    for y in [3830,4160,4490]:
        b(-6760,y,203,19,16,234,green,'Patina')
        d(-6760,y,151,177,4,134,jade)
    for x in [-6980,-6520]:
        striplight(x,4150,317,pi/2)
        bulb('Visit'+str(x),(x,4090,222),(167,206,199),158)
    clock_face(-6540,3821,209)
    cabinet(-6551,4467,0,4,False,-1)
    # A hillside grave vignette. Layered reed beds frame the path.
    area('Memory')
    b(-6260,6040,-15,3220,2130,30,olive,'Moss')
    d(-6480,6040,.4,1970,186,1,dirty,'Gravel',.12)
    for i in range(48):
        a=2*pi*i/48
        x=-6700+770*cos(a)
        y=6100+655*sin(a)
        rod('Memory','Moss',(x,y,-12),(x,y,rand(230,610)),rand(125,310),green,False,19,9)
        for j in range(3):
            xx,yy=x-rand(70,186)*cos(a),y-rand(70,186)*sin(a)
            pipe((xx,yy,-4),(xx+rand(-55,55),yy,rand(463,789)),rand(3,8),olive,'Bark')
            for h in range(25,400,63):
                pipe((xx,yy,h),(xx+rand(-73,73),yy+rand(-62,62),h+21),3,olive,'Leaves')
    x,y=-6630,6090
    for z,l,w,h in [(7,143,191,14),(19,87,134,10),(30,63,106,12),(87,31,78,104),(143,36,89,8)]:
        b(x,y,z,l,w,h,(.24,.225,.185),'Stone')
    d(x-16,y,90,2,51,85,green,'Stone')
    for j in range(4):
        d(x-18,y,67+j*16,1,10,1,brass,'Steel')
    for s in [-1,1]:
        xx,yy=x-47,y+s*51
        drum(xx,yy,14,10,23,green,'Ceramic')
        for j in range(9):
            tx,ty,tz=xx+rand(-14,14),yy+rand(-15,15),rand(46,73)
            pipe((xx,yy,24),(tx,ty,tz),.63,olive)
            drum(tx,ty,tz,4,6,brass if j%3 else chalk,'Cloth',False,7)
    bulb('Hillside',(-6776,5898,251),(221,202,158),365,910)
    bulb('Mist',(-6455,6260,178),(131,174,210),226,773)

def isolate():
    # Offset all independent sets below terrain. The original clinic stays in world space.
    for a in actors.get_all_level_actors():
        label=a.get_actor_label()
        if not label.startswith('RN_') or label.startswith(('RN_Sills','RN_Foothills','RN_Papers','RN_Morning')):
            continue
        p=a.get_actor_location()
        a.set_actor_location(p+V(0,0,-6000),False,False)
        require(abs(a.get_actor_location().z-p.z+6000)<.01,label)
    starts[0].set_actor_location(V(-7130,0,-5906),False,False)

def finish():
    total=0
    for (name,solid,key),(pts,uvs,cols,ids) in sorted(batches.items()):
        lo=[min(axis) for axis in zip(*pts)]
        hi=[max(axis) for axis in zip(*pts)]
        pivot=mix(lo,hi,.5)
        path=night+'/SM_RN_'+name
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
        actor=spawn(u.StaticMeshActor,'RN_'+name,'Night/'+name.split('_')[0],pivot)
        if name.startswith(('Cake_','Box_')):
            setp(actor,tags=[u.Name('Birthday')])
        if name.startswith('Echo_'):
            setp(actor,tags=[u.Name('Borrowed')])
        c=actor.static_mesh_component
        c.set_static_mesh(mesh)
        c.set_material(0,mat)
        c.set_collision_profile_name(u.Name('BlockAll' if solid else 'NoCollision'))
        if key in ['Glass','Water','Letters','Pane','Contact']:
            setp(c,cast_shadow=False)
        total+=len(ids)
    isolate()
    require(levels.save_map(world,TEST),'save level')
    u.log('RAIN_NIGHT SAVED '+str((TEST,len(batches),total)))

family()
desk()
cellars(0,False)
cellars(-2400,True)
seven()
ground()
epilogues()
finish()
