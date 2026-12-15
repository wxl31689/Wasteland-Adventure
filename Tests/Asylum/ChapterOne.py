"""Arrival chapter authoring in Unreal Editor. Run only in a fresh editor process."""
from pathlib import Path
import runpy
from math import sin, cos, pi, sqrt, hypot, atan2, dist
import unreal as u

kit=runpy.run_path(str(Path(__file__).resolve().parents[1]/'GateStudy'/'Interior'/'Build.py'),
                   init_globals={'RAIN_IMPORT_ONLY':True})
globals().update({k:v for k,v in kit.items() if not k.startswith('_')})
SRC='/Game/Maps/Asylum/L_Asylum_Blockout_01'
TEST='/Game/Maps/Asylum/L_Asylum_Arrival_01'
DEST='/Game/BenRenZaiChang/Arrival'
require(not assets.does_asset_exist(TEST),'Protect existing chapter')
world=levels.load_map(SRC)
require(world and world.get_path_name().startswith(SRC+'.'),'Wrong source')
mode=u.load_class(None,'/Script/WastelandAdventure.WAArrivalMode')
require(mode,'Compile editor first')
setp(world.get_world_settings(),default_game_mode=mode)
rng.seed(198409)
def finishmat(key,rough,metal=0.):
    path=DEST+'/Materials'
    label='M_Arrival_'+key
    m=load(path+'/'+label)
    if m:return m
    m=tools.create_asset(label,path,u.Material,u.MaterialFactoryNew())
    def node(kind,x,y,**kw):
        return setp(me.create_material_expression(m,getattr(u,'MaterialExpression'+kind),x,y),**kw)
    def emit(n,pin,out=''):
        require(me.connect_material_property(n,out,getattr(u.MaterialProperty,'MP_'+pin)),pin)
    setp(m,two_sided=True)
    base=node('VertexColor',-470,0)
    emit(base,'BASE_COLOR')
    emit(node('Constant',-340,150,r=rough),'ROUGHNESS')
    emit(node('Constant',-340,260,r=metal),'METALLIC')
    me.recompile_material(m)
    require(assets.save_loaded_asset(m),key)
    return m
mats={'Ink':finishmat('Ink',.8),'Rain':finishmat('Rain',.105,.23),
      'Nickel':finishmat('Nickel',.27,.76)}
def ambience():
    for a in actors.get_all_level_actors():
        tag=a.get_actor_label()
        if tag=='South approach':
            a.set_actor_location(V(0,-6840,103),False,False)
        if tag=='Sunset':
            c=a.get_component_by_class(u.DirectionalLightComponent)
            a.set_actor_rotation(u.Rotator(pitch=-16,yaw=58),False)
            setp(c,intensity=1.83,light_color=u.Color(r=255,g=187,b=135,a=255),light_source_angle=5.)
        if tag=='Overcast skylight':
            c=a.get_component_by_class(u.SkyLightComponent)
            setp(c,intensity=.54,light_color=u.Color(r=188,g=207,b=219,a=255))
        if tag=='Hill mist':
            c=a.get_component_by_class(u.ExponentialHeightFogComponent)
            setp(c,fog_density=.083,fog_height_falloff=.13,start_distance=365.)
            setp(c,fog_inscattering_luminance=u.LinearColor(.24,.315,.373,1.))
        if tag=='Evening exposure':
            cfg=a.get_editor_property('settings')
            for k,v in dict(auto_exposure_bias=-.24,vignette_intensity=.36,bloom_intensity=.16,
                       color_saturation=u.Vector4(.85,.87,.89,1.),color_contrast=u.Vector4(1.06,1.06,1.04,1.)).items():
                setp(cfg,**{'override_'+k:True,k:v})
            setp(a,settings=cfg)
        if tag.startswith('Fill_'):
            c=a.get_component_by_class(u.PointLightComponent)
            if c:
                c.set_intensity(0. if tag.startswith('Fill_Lamp') else 16.)
                c.set_light_color(u.LinearColor(.52,.72,.78,1.))
        if tag.startswith('Campus_Ground_Steel_Detail'):
            a.static_mesh_component.set_material(0,material('Iron'))
        if tag.startswith('Campus_Main_Glass'):
            a.static_mesh_component.set_material(0,material('Rubber'))
    for label,x,y,z,r,flux in [('Slip',-2590,0,185,760,2700),('Sky',-4520,-810,214,657,5500),
            ('Cold',-3700,807,185,675,4800),('Last',-6230,0,215,700,2200),('Lobby',0,2020,140,770,1100)]:
        bounce('Arrival'+label,x,y,z,r,flux*.42)
    bounce('ArrivalReflection',-4360,-320,182,395,420,True)
    # Only reflected window light, no working courtyard fixtures.
ambience()
def panel(n,key,pts,col):
    face(n,key,pts,col,False,[(0,0),(1,0),(1,1),(0,1)][:len(pts)])
def patch(n,key,x,y,z,rx,ry,t,turn=0,num=13):
    edge=[]
    for i in range(num):
        angle=2*pi*i/num
        U=cos(angle)*rx*rand(.63,1.22)
        W=sin(angle)*ry*rand(.69,1.18)
        edge.append((x+U*cos(turn)-W*sin(turn),y+W*cos(turn)+U*sin(turn),z))
    for i in range(num):panel(n,key,[(x,y,z),edge[i-1],edge[i]],t)
def bar(n,p,q,r,col,key='Iron',solid=False):
    rod(n,key,p,q,r,col,solid,N=7)
def tile(n,k,x,y,z,l,w,h,t,a=0,solid=False):
    box(n,k,(x,y,z),(l,w,h),t,solid,a)
def skyline():
    for j in range(2):
        rr=13100+j*3400
        last=None
        for i in range(241):
            a=i*pi/120
            height=1650+1100*j+471*sin(a*7)+470*cos(a*4)+161*sin(a*23)+rand(-95,95)
            x,y=rr*cos(a),rr*sin(a)
            if last:
                panel('Ridges','Ink',[(x,y,-100),(*last[:2],-100),last,(x,y,height)],(.066,.106,.113))
            last=(x,y,height)
    for i in range(380):
        a=rand(0,pi*2)
        rr=rand(9100,12200)
        x,y=cos(a)*rr,sin(a)*rr
        h=rand(708,1920)
        w=h*rand(.085,.15)
        tone=shade((.032,.068,.058),rand(.6,1.33))
        bar('Windbreak',(x,y,-10),(x,y,h),11,tone,'Ink')
        for k in range(6):
            at=h*(.18+k*.122)
            for t in [a,a+pi/2]:
                dx,dy=w*(1-k*.112)*cos(t),w*(1-k*.112)*sin(t)
                panel('Windbreak','Ink',[(x-dx,y-dy,at),(x+dx,y+dy,at),(x,y,min(h,at+h*.29))],tone)
def entry():
    # Broken paper seals, opposing diagonal braces, service wicket and a dropped chain.
    area('Seals')
    for side in [-1,1]:
        x=348*side
        for i in range(10):
            for j in range(3):
                if rng.random()<.14:continue
                tile('Piers','Lime',x+27*(j-1),-6248,16+i*32,26.4,2,31,shade(ash,rand(.66,1.14)))
        for i in range(65):
            tile('Spall','Ink',x+rand(-40,40),-6249.5,rand(20,328),rand(.4,3),.4,rand(2,19),shade(umber,rand(.6,1.4)))
        for h in [47,138,244]:
            bar('Hinges',(side*303,-6231,h),(side*303,-6231,h+30),5,iron)
        sign(38,x,-6251,152,0,-1,76,20)
        for j in range(2):
            x0=x+(-15 if j else 16)
            top=221-j*26
            panel('Seal','Ink',[(x0,-6255,top),(x0+9,-6255,top-4),(x0+4,-6257,top-54),(x0-8,-6257,top-48)],(.69,.51,.26))
            for k in range(6):
                d(x0+2-k,-6258,top-7-k*6,6,.3,2.8,red,'Ink')
        for i in range(9):
            y=-6220+28*i
            bar('Grille',(side*302,y,7),(side*302,y,305),1.8,umber)
        for h in (60,220):
            bar('Grille',(side*302,-6221,h),(side*302,-5957,280-h),3,umber)
        for k in range(27):
            cx=side*(300-1.1*k+1.4*sin(k*.5))
            z=125-k*4.45
            for j in range(8):
                def ring(i):return (cx+(1.1 if k%2 else 2.55)*cos(i*pi/4),-6240+1.7*k,z+3.6*sin(i*pi/4))
                bar('Chain',ring(j),ring(j+1),.57,umber)
    # An inward-angled panel frames the view without obstructing the central passage.
    leaf(-299,-6226,0,.96,171,green)
    leaf(299,-6226,0,pi-1.28,160,green)
    for side in [-1,1]:
        for j in range(12):
            x=side*(355+104*j)
            tile('Coping','Stone',x,-6200,287,103,50,13,ash)
            bar('Ironwork',(x,-6200,289),(x,-6200,359),2.6,iron)
    # Distant ward facade, clock bay and recessed porch.
    for f in range(1,6):
        for j in range(18):
            x=-3400+400*j
            if 1070<x<1700:continue
            col=shade((.043,.077,.087),rand(.24,1.03))
            for k in range(4):
                tile('DarkWindows','Rain',x-122+91*k,1886,360*f+189,86,2,181,shade(col,rand(.6,1.35)))
            tile('Ledge','Stone',x,1870,360*f+88,393,57,11,ash)
            for k in range(5):
                h=rand(39,128)
                tile('Runoff','Ink',x+rand(-147,165),1886,360*f+86-h*.5,rand(3,13),1,h,shade((.13,.151,.116),rand(.45,1)))
    for x in range(-3200,3201,800):
        if x==0:continue
        bar('Drain',(x,1842,0),(x,1842,2175),6,green)
        for z in range(160,2176,318):
            bar('Drain',(x,1842,z),(x,1842,z+8),8,iron)
    tile('ClockBay','Lime',0,1880,2240,863,515,402,ash)
    for j in range(2):
        tile('ClockBay','Stone',0,1850,2435+28*j,933+46*j,590+20*j,28,green)
    def edge(i,r,y):return (cos(i*pi/30)*r,y,2230+sin(i*pi/30)*r)
    for j in range(60):
        panel('Dial','Ink',[(0,1615,2230),edge(j,141,1615),edge(j+1,141,1615)],(.51,.48,.35))
        bar('Dial',edge(j,141,1611),edge(j+1,141,1611),6,iron)
        bar('Dial',edge(j,106 if j%5==0 else 122,1609),edge(j,132,1609),5 if j%5==0 else 1,black,'Ink')
    bar('Dial',(0,1603,2230),edge(30,111,1603),5,black,'Ink')
    bar('Dial',(0,1603,2230),edge(-13.75,78,1603),8,black,'Ink')
    for x in [-766,766]:
        for h,w in [(26,108),(72,84),(276,84)]:
            tile('Portico','Stone',x,1290,h,w,w,30,green)
    for i in range(33):
        x=-834+52*i
        tile('Portico','Stone',x,1205,368-abs(x)*.035,51,90,24,ash)
    for x in [-360,360]:
        tile('Portico','Lime',x,1816,148,66,194,295,plaster,solid=True)
    sign(20,-870,-1240,137,0,-1,182,45)
    for x in [-942,-798]:
        bar('Guide',(x,-1244,0),(x,-1244,170),3.6,iron,'Iron',True)
def garden():
    # Interlocking paving seams and broken shoulders. The walkable substrate stays continuous.
    for x in range(-396,404,80):
        tile('Joint','Ink',x,-4060,.12,1.13,4200,.13,(.064,.072,.066))
    for i in range(53):
        y=-6120+i*80
        tile('Joint','Ink',0,y,.14,802,1.1,.12,(.056,.064,.059))
        for side in [-1,1]:
            X=side*411
            if rng.random()<.89:
                tile('Edging','Stone',X,y,1.4,23,78,8,shade(ash,rand(.62,1.04)),rand(-.04,.04))
            for j in range(4):
                tile('Rubble','Stone',X+rand(-39,39),y+rand(-40,40),rand(.2,2),rand(2,11),rand(1,7),rand(.4,3.1),dirty,rand(0,pi))
    for j in range(36):
        y=-1850+j*104
        tile('CourtSeams','Ink',0,y,.09,4796,1,.12,(.09,.088,.076))
    for j in range(47):
        x=-2392+j*104
        tile('CourtSeams','Ink',x,0,.09,1,3780,.12,(.083,.086,.073))
    for i in range(145):
        x,y=(rand(-315,315),rand(-6450,-2050)) if i<55 else (rand(-2340,2350),rand(-1880,1150))
        patch('Shallow','Rain',x,y,rand(.26,.44),rand(14,114),rand(15,172),shade((.058,.084,.098),rand(.7,1.41)),rand(-1,1),24)
    for i in range(2550):
        side=rng.choice([-1,1])
        if i<1780:
            x=side*(rand(408,2490) if i%3 else rand(363,579))
            y=rand(-6100,-1910)
            z=-6 if abs(x)>411 else -1
        else:
            x=side*rand(462,2320)
            y=rand(-1810,1160)
            z=-1
            if (x<-500 and -340<y<280) or abs(x)<570:continue
        h=rand(7,45)
        if i%13==0:h*=1.65
        for j in range(9):
            a=rand(0,pi*2)
            b1=h*rand(.42,1.1)
            w=rand(.56,1.9)
            off=rand(-10,10)
            X,Y=x+off*cos(a),y+off*sin(a)
            tip=(X+b1*.45*cos(a),Y+b1*.45*sin(a),z+b1)
            panel('Sedge','Ink',[(X-w*sin(a),Y+w*cos(a),z),(X+w*sin(a),Y-w*cos(a),z),tip],
                  shade(rng.choice([(.285,.194,.073),(.134,.143,.054),(.119,.093,.04)]),rand(.5,1.35)))
    for i in range(1650):
        x,y=(rand(-403,403),rand(-6370,-1920)) if i<620 else (rand(-2370,2310),rand(-1860,1580))
        if i%4==0:
            a=rand(0,2*pi)
            r=rand(327,856)
            x,y=r*cos(a),r*sin(a)
        a=rand(0,pi*2)
        r=rand(2,8)
        pt=lambda a1,b1,h:(x+r*(a1*cos(a)-b1*sin(a)),y+r*(a1*sin(a)+b1*cos(a)),h)
        col=shade(rng.choice([umber,dirty,(.22,.129,.05),olive]),rand(.48,1.06))
        for j in [-1,1]:
            panel('Fall','Ink',[pt(-1,0,.64),pt(0,j*.39,.66),pt(1,0,1.74),pt(.08,0,1.63)],col)
    for i in range(90):
        x,y=rand(-2260,1830),rand(-1700,940)
        for j in range(8):
            a,b1=x+rand(-24,14),y+rand(1,22)
            bar('Fissures',(x,y,.17),(a,b1,.17),rand(.16,.53),(.045,.044,.043),'Ink')
            x,y=a,b1
def tracks():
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
            t=a+side*rand(.04,.17)
            col=shade((.041,.029,.018),rand(.59,1.14))
            def sole(f,s):
                return X+f*cos(t)-s*sin(t),Y+f*sin(t)+s*cos(t)
            for f,r,w in [(5,9.3,5.7),(-10,4.9,4.6)]:
                patch('Print','Ink',*sole(f,0),.79,r,w,col,t,16)
            for f in [-11,-9,1,4,7,10]:
                tile('Tread','Ink',*sole(f,0),.89,.65,7,.09,dirty,t+.16*side)
            for j in range(5):
                patch('Mud','Ink',*sole(rand(-22,10),rand(-9,10)),.81,rand(.5,1.3),.54,col,t,6)
def west():
    area('Intake')
    leaf(-2410,148,0,pi+.22,134,jade)
    leaf(-2410,-148,0,pi-.08,132,green)
    leaf(2410,148,0,-.76,142,green)
    for x in [-5850,-4360]:
        leaf(x-98,-248,0,-1.48,94,jade)
    for k,x in enumerate([-5490,-3740]):
        leaf(x+88,247,0,pi-.9-k*.53,90,green)
    for x in [-6200,-4870,-3470]:
        tile('Beam','Lime',x,0,312,23,470,40,plaster)
        for y in [-209,209]:
            tile('Beam','Lime',x,y,163,23,28,325,ash)
    for j in range(4):
        y=161+j*10
        bar('Conduit',(-6440,y,288),(-2480,y,288),1.6 if j else 3.8,iron)
        for x in range(-6330,-2510,230):
            bar('Clip',(x,y,288),(x,y,319),.78,umber)
    for k,x in enumerate([-2800,-4200,-5510]):
        bar('Fans',(x,30,330),(x,30,261),1.65,umber)
        bar('Fans',(x,30,260),(x,30,270),12,iron)
        for j in range(3):
            a=pi*2*j/3+k*.7
            tile('Fans','Wood',x+33*cos(a),30+33*sin(a),260,51,11,1,wood,a)
    for y in [-224,226]:
        for i in range(132):
            x=rand(-6460,-3390)
            if min(abs(x-x0) for x0 in (-4360,-5850,-3740,-5490))<135:continue
            for j in range(rng.randint(1,4)):
                h=rand(13,104)
                tile('Stains','Ink',x+rand(-21,21),y,299-h*.5,rand(.4,5.3),.34,h,shade((.175,.163,.123),rand(.62,1.7)))
        for i in range(9):
            x=-3450-i*335
            for j in range(8):
                tile('Chips','Stone',x+rand(-109,110),y+rand(-41,41),.77,rand(1,8),rand(2,7),1.2,ash,rand(0,pi))
    sign(24,-3790,-218,176,0,1,138,34)
    sign(25,-5005,-218,165,0,1,93,26)
    for i in range(44):
        x=-2390-i*97
        tile('Inlay','Ink',x,0,.165,.9,424,.15,dirty)
    for y in [-210,-186,186,210]:
        tile('Inlay','Ink',-4590,y,.15,3980,5,.12,green)
    for i in range(110):
        x=rand(-6120,-3100)
        y=rand(-192,192)
        if i<38:tile('Slips','Cloth',x,y,.34,rand(9,25),rand(10,31),.26,shade(paper,rand(.4,1)),rand(0,pi))
        else:patch('Flake','Ink',x,y,.48,rand(1,5),rand(.3,3),dirty,num=6)
    # Old treatment room: sterile field, cracked transom, supply cabinet and privacy track.
    area('Procedure')
    cabinet(-3670,-805,0,3,False,1)
    rack(-4850,-815,0,198,True)
    bottles(-4590,-672,96,5)
    ledger(-4514,-670,96,.13)
    for i in range(17):
        tile('Blind','Wood',-4493,-881,96+i*10.1,321,9,4,shade(wood,rand(.33,.67)),rand(-.009,.009))
    for i in range(7):
        x=-4651+i*52
        bar('Blind',(x,-875,92),(x,-875,269),.61,umber)
    bar('Screen',(-4930,-795,285),(-4930,-280,285),1.3,iron)
    for k in range(40):
        y=-796+9*k
        x=-4930+sin(k*.88)*6
        tile('Screen','Cloth',x,y,150,6,10,rand(229,241),shade((.37,.49,.42),.8+.15*cos(k*.88)))
        if k%3==0:bar('Screen',(x,y,263),(x,y,285),.55,iron)
    for k in range(3):
        x=-4094+k*24
        tile('Drip','Ink',x,-884,192,4,2,99,dirty)
    for i in range(25):
        patch('Drained','Rain',rand(-4580,-4030),rand(-588,-390),.32,rand(4,27),rand(3,16),(.04,.067,.061))
    # A separate rolled-rim tray at the front edge, free to move in the closing beat.
    tx,ty=-4459,-631
    tile('Falling','Nickel',tx,ty,97,48,31,1.5,(.58,.62,.61))
    for s in [-1,1]:
        tile('Falling','Nickel',tx+s*23,ty,99,1,31,5,steel)
        tile('Falling','Nickel',tx,ty+15*s,99,48,1,5,steel)
def rain_film():
    path=DEST+'/Materials'
    label='M_Arrival_Runoff'
    previous=load(path+'/'+label)
    if previous:return previous
    m=tools.create_asset(label,path,u.Material,u.MaterialFactoryNew())
    def node(k,x,y,**values):
        return setp(me.create_material_expression(m,getattr(u,'MaterialExpression'+k),x,y),**values)
    setp(m,two_sided=True,blend_mode=u.BlendMode.BLEND_MASKED)
    weather=load(BASE+'/Textures/T_concrete_floor_01_Diffuse')
    args={'P':node('WorldPosition',-1050,-220),'T':node('TextureObject',-1050,30,texture=weather)}
    code="""
float2 uv=P.xy/193.;
float a=Texture2DSample(T,TSampler,uv).g;
float b=Texture2DSample(T,TSampler,uv*.43+.3).r;
float2 v=uv*14.;
float t=saturate((a*.62+b*.38-.055)*2.7);
float d=.49+.17*sin(v.x+sin(v.y*2.))+.15*cos(v.y*.77+sin(v.x*1.45))+.06*sin(dot(v,float2(8.7,5.1)));
return float3(.016+.053*t,.123+.25*t+.075*d,.83-d*.66-t*.17);
"""
    data=node('Custom',-736,0,description='Porous terrazzo',
         inputs=[setp(u.CustomInput(),input_name=u.Name(k)) for k in args],
         output_type=u.CustomMaterialOutputType.CMOT_FLOAT3,code=code)
    for k,v in args.items():require(me.connect_material_expressions(v,'',data,k),k)
    for i,label in enumerate(('BASE_COLOR','ROUGHNESS','OPACITY_MASK')):
        c=node('ComponentMask',-343,162*i,r=i==0,g=i==1,b=i==2,a=False)
        require(me.connect_material_expressions(data,'',c,''),label)
        require(me.connect_material_property(c,'',getattr(u.MaterialProperty,'MP_'+label)),label)
    me.recompile_material(m)
    require(assets.save_loaded_asset(m),'Rain film')
    return m

def last_light():
    area('Threshold')
    # Close the exposed end of the treatment room, leave the stretcher doorway open.
    wall('Y',-3370,-900,-235,0,341)
    wall('Y',-3370,237,900,0,341)
    bench(-3240,-491,0,pi/2,331)
    sign(2,-3356,-500,170,1,0,130)
    for y in [-218,218]:
        for x1,x2 in ([(-6570,-5990),(-5710,-4495),(-4225,-3410)] if y<0 else [(-6570,-5610),(-5370,-3870),(-3615,-3410)]):
            bar('Handrail',(x1,y,85),(x2,y,85),3.4,wood,'Wood')
            for x in range(x1+29,x2,141):
                bar('Handrail',(x,y,85),(x,y*1.055,72),1.6,iron)
    for x in [-4910,-4040,-6050]:
        for j in range(12):
            tile('Vents','Steel',x,-220,27+2.1*j,49,4,1,green)
    # The original blockout uses negative X for the clinic. Signs face arriving players.
    sign(35,-700,-626,146,0,-1,224,56)
    sign(6,700,-626,146,0,-1,224,56)
    sign(35,-870,-1246,137,0,-1,188,49)
    for side in [-1,1]:
        for i in range(5):
            x,y=side*454,-5730+i*825
            for h,w in [(10,31),(24,22),(32,18),(349,21),(376,44),(382,25)]:
                tile('Lantern','Patina',x,y,h,w,w,8,green)
            for j in [-1,1]:
                bar('Lantern',(x,y,296),(x+27*j,y,356),2,iron)
        for i in range(7):
            x=side*(466+i*21)
            bar('Crown',(x,-6252,274),(x,-6252,356-9*i),2.5,iron)
    # Inset masonry surrounds, reveal shadows, paired transoms and oxidised sashes.
    for f in range(1,6):
        for j in range(18):
            x=-3400+400*j
            if 1070<x<1700:continue
            z=f*360
            for q in [-1,1]:
                tile('Surround','Lime',x+q*172,1852,z+178,55,52,325,shade(plaster,rand(.65,1.)))
                tile('Surround','Lime',x,1852,z+182+q*136,305,52,65,shade(plaster,rand(.74,1.)))
            for dx in (-140,-70,0,70,140):
                tile('Sash','Patina',x+dx,1842,z+182,7,9,204,green)
            for dz in (82,216,282):
                tile('Sash','Patina',x,1842,z+dz,290,12,7,green)
            for dx in (-105,-35,35,105):
                tile('Recess','Ink',x+dx,1851,z+182,69,2,198,
                     shade((.05,.087,.092),rand(.2,1.25)))
            for k in range(12):
                h=rand(8,61)
                tile('Soot','Ink',x+rand(-141,141),1825,z+75-h/2,rand(.9,4.2),1,h,shade(dirty,rand(.29,.66)))
    for x in (-764,764):
        tile('Pier','Lime',x,1290,162,76,78,295,plaster,solid=True)
    for j in range(2):
        for i in range(1600):
            xx=rand(425,1770)*(1 if j else -1)
            y=rand(-6050,-2010)
            h=rand(18,59)
            for k in range(6):
                a=rand(0,pi*2)
                X,Y=xx+rand(-14,14),y+rand(-14,14)
                w=rand(1,3)
                panel('Thicket','Ink',[(X-w*sin(a),Y+w*cos(a),-5),(X+w*sin(a),Y-w*cos(a),-5),
                  (X+cos(a)*22,Y+sin(a)*22,h*rand(.45,1.15))],shade((.25,.197,.065),rand(.35,1.15)))
    # Loose paper, draped chart and surgical gauze around the marked tray.
    area('Notes')
    ledger(-4591,-640,96,-.11,False)
    for k in range(6):
        x,y=-4595+k*11,-688+rand(-3,3)
        bar('Gauze',(x,y,96),(x,y,106),4,chalk,'Cloth')
        tile('Gauze','Cloth',x,y,106,7,7,.3,chalk)
    for x in [-4600,-4100,-4750]:
        tile('Blackout','Patina',x,-864,268,71,13,6,iron)
        for k in range(7):
            tile('Blackout','Wood',x+8*k-23,-860,193,6,3,rand(68,157),shade(wood,.42),.08)

mats['Film']=rain_film()
def overgrowth():
    area('Order')
    sign(38,-870,-1251,137,0,-1,195,52)
    # Exposed cords of the banyan grow down in bunches from the lowest forks.
    links=[]
    for j in range(21):
        a=j*2*pi/21
        r=rand(86,224)
        h=193+r*.88
        fork=(cos(a)*r*.69,sin(a)*r*.69,h+39)
        links.append(((0,0,238+3*j),fork,11.,6.5))
        for k in range(rng.randint(3,7)):
            x,y=cos(a)*r+rand(-12,12),sin(a)*r+rand(-12,12)
            tip=rand(7,173)
            knot=(x+rand(-6,6),y+rand(-6,6),h*.59)
            if tip>=knot[2]-4:continue
            links.append((fork,(x*.9,y*.9,h),5.,2.9))
            bar('Root',(x*.9,y*.9,h),knot,rand(.65,2.8),umber,'Bark')
            bar('Root',knot,(x,y,tip),rand(.4,1.37),umber,'Bark')
        v=(cos(a)*88,sin(a)*88,29)
        for k in range(6):
            a+=rand(-.26,.26)
            r=114+25*k
            tip=(r*cos(a),r*sin(a),max(1,17-3.2*k))
            bar('Root',v,tip,14-2*k,umber,'Bark')
            v=tip
    for j in range(1900):
        if j<1250:
            x=rng.choice([-1,1])*rand(871,1786)
            y=rng.choice([-1000,1050])+rand(-212,212)
            z=40
        else:
            a,r=rand(0,pi*2),rand(98,272)
            x,y,z=r*cos(a),r*sin(a),3
        col=shade(rng.choice([(.12,.15,.043),(.095,.16,.103),(.23,.15,.045)]),rand(.42,1.14))
        h=rand(12,55)
        for k in range(6):
            a=rand(0,2*pi)
            w=rand(1.7,4.4)
            u1,v1=cos(a),sin(a)
            bend=rand(5,22)
            panel('Reeds','Ink',[(x,y,z),(x+u1*bend-v1*w,y+v1*bend+u1*w,z+h*.69),
                (x+u1*bend*2,y+v1*bend*2,z+h),(x+u1*bend+v1*w,y+v1*bend-u1*w,z+h*.69)],col)
    for p,q,r,r2 in links:
        rod('Spurs','Bark',p,q,r,umber,False,end=r2,N=8)

def commit():
    count=0
    for (n,solid,key),(pts,uvs,colors,ids) in sorted(batches.items()):
        pivot=mix([min(a) for a in zip(*pts)],[max(a) for a in zip(*pts)],.5)
        path=DEST+'/Meshes/SM_Arrival_'+n
        mat=mats['Film'] if n.startswith(('Shallow_','Drained_')) else mats.get(key) or material(key)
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
        a=spawn(u.StaticMeshActor,'Arrival_'+n,'Arrival/'+n.split('_')[0],pivot)
        c=a.static_mesh_component
        if n.startswith('Falling_'):
            c.set_mobility(u.ComponentMobility.MOVABLE)
            setp(a,tags=[u.Name('ArrivalTray')])
        c.set_static_mesh(mesh)
        c.set_material(0,mat)
        c.set_collision_profile_name(u.Name('BlockAll' if solid else 'NoCollision'))
        if not solid and not n.startswith(('Beam','Fans','Portico','Screen','ClockBay','Surround','Sash','Recess')):
            setp(c,cast_shadow=False)
        count+=len(ids)
    require(levels.save_map(world,TEST),'Save chapter')
    u.log('ARRIVAL_CREATED '+str((TEST,len(batches),count)))

skyline()
entry()
garden()
tracks()
west()
last_light()
overgrowth()
view('Arrival',(0,-6910,158),4,90,82)
view('Trail',(-101,-2150,159),1,116,82)
view('West',(-2770,10,158),-5,180,80)
view('Procedure',(-4340,-342,147),-12,-90,80)
commit()
