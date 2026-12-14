"""Build the connected clinic, service wing, inpatient floor and upstairs gallery in UE."""
from pathlib import Path
from math import sin, cos, pi, sqrt, hypot, dist, floor, radians, atan2
import random
import unreal as u

BASE = '/Game/BenRenZaiChang/GateStudy'
LEVEL = BASE+'/Lvl_RongpuRain'
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'Verification'/'GateStudy'
out = out/'Interior'
DIR=BASE+'/Interior'
TEST=BASE+'/Lvl_WardReview'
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



import json
import sys

materials = {}
folder = DIR+'/Materials'
def material(key):
    if key in materials:
        return materials[key]
    name='M_Ward_'+key
    m=load(BASE+'/Materials/M_GS_'+key) or load(folder+'/'+name)
    if m:
        materials[key]=m
        return m
    m=tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    require(m,name)
    def node(kind,x,y,**props):
        return setp(me.create_material_expression(m,getattr(u,'MaterialExpression'+kind),x,y),**props)
    def link(a,b,to,output=''):
        require(me.connect_material_expressions(a,output,b,to),[key,to])
    def emit(a,target,pin=''):
        require(me.connect_material_property(a,pin,getattr(u.MaterialProperty,'MP_'+target)),target)
    def custom(code,inputs,y=-240,scalar=False):
        kind=u.CustomMaterialOutputType.CMOT_FLOAT1 if scalar else u.CustomMaterialOutputType.CMOT_FLOAT3
        c=node('Custom',-250,y,description='Interior '+key,code=code,
            inputs=[setp(u.CustomInput(),input_name=u.Name(k)) for k in inputs],output_type=kind)
        for k,item in inputs.items():
            link(item,c,k)
        return c
    def constant(t,Y):
        return node('Constant',-230,Y,r=t)
    if key=='Letters':
        tex=load(DIR+'/T_WardSigns')
        if not tex:
            task=setp(u.AssetImportTask(),filename=str(out/'T_WardSigns.png'),
                      destination_path=DIR,automated=True,save=True)
            tools.import_asset_tasks([task])
            tex=load(DIR+'/T_WardSigns')
            require(tex,'Run Signage.ps1 before first import')
        emit(node('TextureSample',-520,-100,texture=tex),'BASE_COLOR','RGB')
        emit(constant(.54,190),'ROUGHNESS')
    elif key=='Contact':
        setp(m,two_sided=True,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,shading_model=u.MaterialShadingModel.MSM_UNLIT)
        emit(custom('return .88*pow(saturate(1.-length(UV.xy*2.-1.)),.79);',
                    {'UV':node('TextureCoordinate',-670,-150)},scalar=True),'OPACITY')
    else:
        hue=node('VertexColor',-1000,-120)
        if key=='Pane':
            setp(m,two_sided=True,blend_mode=u.BlendMode.BLEND_TRANSLUCENT)
            emit(hue,'BASE_COLOR')
            emit(constant(.28,120),'OPACITY')
        else:
            bases={'Lime':'concrete_moss','Patina':'rusty_metal_sheet','Terrazzo':'concrete_floor_01',
                   'Cloth':'interior_tiles','Ceramic':'interior_tiles','Steel':'rusty_metal_sheet'}
            base=bases[key]
            def tx(channel,kind,y):
                tex=load(BASE+'/Textures/T_'+base+'_'+channel)
                require(tex,base+channel)
                return node('TextureSample',-920,y,texture=tex,
                            sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
            sample=tx('Diffuse','COLOR',-490)
            worldpoint=node('WorldPosition',-870,-695)
            finish={
                'Lime':"""
float n = saturate((Base.r-.043)*8.);
float g = saturate((Base.g-.028)*10.);
float levels = W.x < 3655 || abs(W.y+80.)>1480. ? 18. : W.z>351.?357.:69.;
float h = abs(W.z-levels);
float rim = max(saturate(1.-h/91.),saturate((h-223.)/87.));
float2 wallp=float2((W.x+W.y)/218.,(W.z+W.x*.03)/398.);
float streak=saturate((Texture2DSample(Weather,WeatherSampler,wallp).r-.035)*14.);
float drips=saturate((Texture2DSample(Weather,WeatherSampler,wallp*float2(2.7,.7)).r-.036)*16.);
float strip=saturate(.85-streak+.52-drips+rim-.36);
float flake = smoothstep(.28,.43,.45-n+.28*rim+.34*strip);
float3 coat=Tint*(.62+.34*n+.19*g)*(.97-.18*rim);
return lerp(coat,coat*.09+float3(.084,.047,.019),flake*.87)*(.94-.55*rim*strip)*(.64+.38*g);
""",
                'Terrazzo':"""
float2 q=(W.xy+float2(2.,13.))/52.;
float2 st=abs(frac(q)-.5);
float joints=smoothstep(.485,.5,max(st.x,st.y));
float fleck=saturate((Base.r-.046)*4.);
float n=frac(sin(dot(floor(q),float2(7.37,12.3)))*4427.);
float wash=saturate((Texture2DSample(Weather,WeatherSampler,W.xy/345.).r-.033)*16.);
float stain=saturate((.43-wash)*2.3+(.44-fleck)*.6);
return Tint*(.39+fleck*.75)*(.76+.34*n)*(1.-joints*.78)*lerp(float3(1.,.99,.93),float3(.31,.28,.20),stain);
""",
                'Patina':"""
float lost=saturate((Base.r-Base.b-.052)*6.4);
return lerp(Tint*(.42+Base.r*3.),float3(.14,.058,.023),lost*.79);
""",
                'Steel':'return Tint*(.46+Base.r*2.5);',
                'Cloth':'return Tint*(.73+Base.r*.48);',
                'Ceramic':'return Tint*(.62+Base.r*.98);'}
            arguments={'Base':sample,'W':worldpoint,'Tint':hue}
            if key in ('Lime','Terrazzo'):
                arguments['Weather']=node('TextureObject',-590,-819,
                    texture=load(BASE+'/Textures/T1_damaged_concrete_floor_Diffuse'))
            emit(custom(finish[key],arguments),'BASE_COLOR')
            if key in ('Steel','Patina','Lime','Terrazzo'):
                n=tx('nor_dx','NORMAL',285)
                normal=custom('return normalize(float3(Nor.xy*'+('.37' if key=='Terrazzo' else '.54')+',Nor.z));',
                              {'Nor':n},325)
                emit(normal,'NORMAL')
            if key=='Steel':
                emit(constant(.78,110),'METALLIC')
            emit(constant(dict(Lime=.88,Terrazzo=.53,Steel=.31,Patina=.53,Ceramic=.43,Cloth=.91)[key],80),'ROUGHNESS')
    require(assets.save_loaded_asset(m),key)
    materials[key]=m
    return m

def bounce(label,x,y,z,radius,intensity,warm=False):
    a=spawn(u.PointLight,'Fill_'+label,'Interior/Window bounce',(x,y,z))
    c=a.get_component_by_class(u.PointLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    tint=u.Color(r=255,g=208,b=153,a=255) if warm else u.Color(r=168,g=214,b=254,a=255)
    setp(c,intensity_units=u.LightUnits.LUMENS,intensity=float(intensity)*.048,light_color=tint,
         attenuation_radius=float(radius),source_radius=64.,cast_shadows=False)

def spawn(cls,label,folder,pos,rot=None):
    a=actors.spawn_actor_from_class(cls,V(*pos),rot or u.Rotator())
    a.set_actor_label(label)
    a.set_folder_path(u.Name(folder))
    return a

def view(name,pos,pitch,yaw,fov):
    a=spawn(u.CameraActor,'IN_'+name,'Interior/Cameras',pos,u.Rotator(pitch=pitch,yaw=yaw))
    c=a.get_component_by_class(u.CameraComponent)
    c.set_field_of_view(fov)
    setp(c,constrain_aspect_ratio=True,aspect_ratio=16/9)




# Local metric mapping, centimeters per UV repeat. A group is one editable UE actor.
batches={}
scale={'Terrazzo':115,'Patina':88,'Lime':178,'Cloth':290,'Steel':120,'Ceramic':55,'Tile':35,'Porcelain':38,'Stone':310,'Wet':260,'Gravel':120,'Iron':98,'Wood':160,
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


ash=(.48,.44,.35)
paper=(.72,.63,.43)
chalk=(.61,.62,.53)
plaster=(.53,.5,.40)
jade=(.095,.25,.204)
green=(.065,.135,.113)
olive=(.19,.26,.17)
red=(.37,.075,.031)
brass=(.53,.34,.12)
wood=(.58,.37,.20)
black=(.023,.025,.02)
iron=(.16,.21,.19)
steel=(.53,.55,.54)
umber=(.13,.073,.046)
dirty=(.23,.20,.141)
floorcolor=(.245,.23,.19)
window=(.31,.41,.405)
name='West'
def area(n):
    global name
    name=n

def b(x,y,z,l,w,h,t=chalk,key='Lime',solid=True,angle=0):
    box(name,key,(x,y,z),(l,w,h),t,solid,angle)

def d(x,y,z,l,w,h,t=iron,key='Patina',angle=0):
    b(x,y,z,l,w,h,t,key,False,angle)

def pipe(a,b,r=2,t=iron,key='Steel',solid=False,N=8):
    rod(name,key,a,b,r,t,solid,N=N)

def ao(x,y,z,l,w):
    face(name,'Contact',[(x-l/2,y-w/2,z+.74),(x-l/2,y+w/2,z+.74),
                         (x+l/2,y+w/2,z+.74),(x+l/2,y-w/2,z+.74)],black,False,
                         [(0,0),(0,1),(1,1),(1,0)])

def sign(idx,x,y,z,nx=0,ny=1,width=94,height=0):
    h=height or width*.25
    if idx<60:
        d(x,y,z,4*abs(nx)+(width+2)*abs(ny),4*abs(ny)+(width+2)*abs(nx),h+2,iron,'Steel')
    def v(a,k):
        return (x+2.2*nx+a*ny*width/2,y+2.2*ny-a*nx*width/2,z+k*h/2)
    u0=(idx%4)*.25
    v0=(idx//4)/16
    uv=[(u0+.001,v0+.0615),(u0+.249,v0+.0615),(u0+.249,v0+.001),(u0+.001,v0+.001)]
    face(name,'Letters',[v(-1,-1),v(1,-1),v(1,1),v(-1,1)],chalk,False,uv)

def wall(axis,at,start,stop,z,h,gaps=(),color=jade,with_rail=False):
    # axis X runs along the building, or Y across it. Each opening has its own lintel.
    along=axis=='X'
    def run(a,b1,height,H,T,t,mat,solid=True,shift=0):
        if b1-a<.1: return
        pos=(a+b1)*.5
        x,y=(pos,at+shift) if along else (at+shift,pos)
        l,w=(b1-a,T) if along else (T,b1-a)
        b(x,y,z+height,l,w,H,t,mat,solid)
    def panel(a,c):
        run(a,c,h/2,h,18,plaster,'Lime')
        run(a,c,57,114,19.3,color,'Lime')
        run(a,c,7,14,21,green,'Patina')
        run(a,c,115,4,21,ash,'Wood',False)
        if with_rail and c-a>88:
            run(a+11,c-11,91,6,5,wood,'Wood',False,17)
            for i in range(int(a+14),int(c-11),97):
                run(i-1,i+1,88,8,8,iron,'Steel',False,13)
        run(a,c,h-7,12,23,shade(plaster,.6),'Lime',False)
    s=start
    for mid,width,idx in sorted(gaps):
        a,c=mid-width*.5,mid+width*.5
        assert a>=s and c<=stop,(at,s,a,c,stop)
        panel(s,a)
        for k in [a,c]:
            run(k-4,k+4,113,226,25,green,'Patina')
            run(k-5,k+5,12,24,27,iron,'Steel')
            for elev in (31,111,193):
                run(k-3,k+3,elev,9,28,brass,'Steel',False)
        run(a-5,c+5,225,10,26,green,'Patina')
        run(a,c,230+(h-230)/2,h-230,19,plaster,'Lime')
        run(a,c,1.3,2.6,25,brass,'Steel',False)
        if idx is not None:
            for j in [-1,1]:
                if along: sign(idx,mid,at+11*j,z+249,0,j,100)
                else: sign(idx,at+11*j,mid,z+249,j,0,100)
        s=c
    panel(s,stop)

def floor_slab(x0,x1,y0,y1,z,th=18,t=floorcolor):
    b((x0+x1)/2,(y0+y1)/2,z-th/2,x1-x0,y1-y0,th,t,'Terrazzo')

def ceiling(x0,x1,y0,y1,z,h=18):
    b((x0+x1)/2,(y0+y1)/2,z+h/2,x1-x0,y1-y0,h,shade(ash,.74))

def leaf(x,y,z,theta,w=84,style=jade,closed=False):
    ax,ay=cos(theta),sin(theta)
    def part(a,k,j,l,width,height,col,key='Patina',solid=False):
        b(x+a*ax-k*ay,y+a*ay+k*ax,z+j,l,width,height,col,key,solid,theta)
    part(w/2,0,109,w,5,213,style,'Patina',True)
    for side in [-1,1]:
        for h in (24,60,96):
            part(w/2,side*3,h,w-16,2.4,29,shade(style,.82))
        part(w/2,side*3,163,w-19,2,63,window,'Glass')
        for i in [w/4,w/2,w*.75]:
            part(i,side*5,163,1.6,2,63,green)
        part(w-7,side*4,97,5,4,26,iron,'Steel')
        part(w-9,side*8,102,13,5,4,brass,'Steel')

def striplight(x,y,z,theta=0):
    # Porcelain sockets and dark fluorescent tubes. Lighting comes from the windows.
    d(x,y,z-4,128,24,8,green,'Patina',theta)
    for h in [-6,6]:
        p=(x-sin(theta)*h,y+cos(theta)*h)
        pipe((p[0]-58*cos(theta),p[1]-58*sin(theta),z-10),
             (p[0]+58*cos(theta),p[1]+58*sin(theta),z-10),2.35,ash,'Ceramic')
    for s in [-1,1]:
        d(x+s*59*cos(theta),y+s*59*sin(theta),z-9,3,20,8,black,'Patina',theta)

def steps(x,y,z,n,dx,dy,width,rise=17,run=38):
    for i in range(n):
        xx=x+(i+.5)*run*dx
        yy=y+(i+.5)*run*dy
        H=rise*(i+1)
        l,w=(run,width) if dx else (width,run)
        b(xx,yy,z+H*.5,l,w,H,shade(floorcolor,1.1),'Terrazzo')
        d(xx-dx*(run/2-2),yy-dy*(run/2-2),z+H+.24,4 if dx else width,width if dx else 4,.45,iron,'Steel')

def rail(a,c):
    L=dist(a,c)
    count=max(2,round(L/25))
    for i in range(count+1):
        x,y,z=mix(a,c,i/count)
        pipe((x,y,z-5),(x,y,z+93),2.7 if i%4==0 else 1.45,green,'Patina')
    for k,r in [(16,2.2),(82,1.9),(95,4.15)]:
        pipe((a[0],a[1],a[2]+k),(c[0],c[1],c[2]+k),r,wood if k==95 else iron,
             'Wood' if k==95 else 'Steel',True)


def bench(x,y,z,theta=0,L=184):
    def part(a,k,h,l,w,H,col,key='Wood',solid=False):
        b(x+a*cos(theta)-k*sin(theta),y+a*sin(theta)+k*cos(theta),z+h,
          l,w,H,col,key,solid,theta)
    for i in range(5):
        part(0,-18+9*i,45,L,8.5,5,shade(wood,rand(.68,1.03)),'Wood',True)
    for i in range(3):
        part(0,22+i*1.6,58+i*11.5,L,5,10,shade(wood,rand(.69,1.03)),'Wood',True)
    for s in [-1,1]:
        a=s*(L/2-13)
        for k in [-16,16]:
            part(a,k,22,5,5,43,green,'Patina',True)
            part(a,k,2,9,12,4,iron,'Steel')
        part(a,24,63,5,6,57,green,'Patina')
        part(a,0,41,6,50,6,green,'Patina')
        part(a,0,65,5,46,4,iron,'Steel')
        part(a,-18,53,5,5,26,iron,'Steel')
        for i in range(3):
            part(a,18+i*1.6,58+i*11.5,2,3,2,brass,'Steel')
    along=abs(cos(theta))>.5
    ao(x,y,z,L+66 if along else 109,109 if along else L+66)

def counter(x,y,z,L=158,width=76,drawer=True):
    b(x,y,z+80,L,width,7,wood,'Wood')
    b(x,y,z+74,L-6,width-5,6,green,'Patina')
    for i in [-1,1]:
        for j in [-1,1]:
            b(x+i*(L/2-8),y+j*(width/2-8),z+36,7,7,72,wood,'Wood')
    if drawer:
        b(x-L*.29,y,z+44,L*.32,width-8,65,shade(wood,.8),'Wood')
        for k in [0,1,2]:
            d(x-L*.29,y+width*.5-3,z+23+k*21,L*.3,4,19,wood,'Wood')
            d(x-L*.29,y+width*.5,z+23+k*21,17,5,2.2,brass,'Steel')
    ao(x,y,z,L+100,width+55)

def ledger(x,y,z,angle=0,book=True):
    def f(a,b,k,l,w,h,t):
        d(x+a*cos(angle)-b*sin(angle),y+a*sin(angle)+b*cos(angle),z+k,l,w,h,t,'Cloth',angle)
    if book:
        f(0,0,.5,47,31,1,green)
    for s in [-1,1]:
        f(s*11,0,1.6,21.5,29,1.3,paper)
        f(s*11,10,2.3,18,.6,.11,red)
        for j in range(9):
            f(s*11,8-j*2,2.3,18,.14,.13,iron)
            f(s*10,8.7-j*2,2.36,rand(2,9),.4,.11,dirty)
        for q in [-1,1]:
            f(s*11+q*7,0,2.32,.2,21,.11,iron)
    pipe((x+9,y-10,z+3.1),(x+22,y-1,z+3.1),.68,black,'Patina')

def phone(x,y,z):
    d(x,y,z+4,26,19,8,black,'Patina')
    d(x,y+3,z+9,24,12,6,black,'Patina')
    pipe((x-13,y+5,z+15),(x+13,y+5,z+15),2.7,black,'Patina',N=12)
    for s in [-1,1]:
        d(x+s*10,y+5,z+14,7.6,8.7,6.6,black,'Patina')
    d(x,y-3,z+8.4,11,10,1,brass,'Steel')
    for j in range(10):
        d(x+4.2*cos(j*.628),y-3+4.2*sin(j*.628),z+9,1.5,1.5,.6,black,'Patina')
    for j in range(13):
        p=lambda k:(x+14+cos(k*2.1),y+6-k*1.2,z+11+sin(k*2.1)*1.5)
        pipe(p(j),p(j+1),.5,black,'Patina',N=5)

def bottles(x,y,z,n=6):
    for j in range(n):
        h=rand(11,23)
        xx=x+12*j
        r=rand(2.7,4.9)
        key=rng.choice([(.26,.106,.033),(.066,.15,.116),(.48,.51,.45)])
        for k0,k1,rad,t in [(0,.77,r,key),(.28,.61,r+.1,paper),(.77,.9,r*.54,key),(.89,1,r*.67,black)]:
            pipe((xx,y,z+k0*h),(xx,y,z+k1*h),rad,t,'Ceramic',N=10)
        d(xx,y,z+h,4,4,1.1,black,'Patina')

def cabinet(x,y,z,n=2,files=False,front=1):
    for i in range(n):
        xx=x+73*i
        b(xx,y,z+93,72,43,182,green,'Patina')
        b(xx,y,z+185,74,45,4,iron,'Steel')
        if files:
            for j in range(5):
                h=z+23+j*35
                d(xx,y+22*front,h,68,4,33,shade(olive,rand(.8,1.1)),'Patina')
                d(xx,y+25*front,h+6,17,2,6,paper,'Cloth')
                d(xx,y+26*front,h-4,23,5,3,iron,'Steel')
            sign(52+i%3,xx,y+25*front,z+171,0,front,31,10)
        else:
            for s in [-1,1]:
                d(xx+s*17,y+22*front,z+95,33,3,172,jade,'Patina')
                for k in range(5):
                    d(xx+s*17,y+24*front,z+144+k*4,21,1,1.9,black,'Patina')
                d(xx+s*5,y+25*front,z+92,2,6,19,brass,'Steel')
                d(xx+s*17,y+24*front,z+127,13,1.2,5,paper,'Cloth')
    ao(x+(n-1)*36.5,y,z,n*88,92)

def rack(x,y,z,L=180,medical=False):
    for sx in [-1,1]:
        for sy in [-1,1]:
            b(x+sx*(L*.5-3),y+sy*20,z+100,5,5,200,green,'Patina')
    for k in range(5):
        h=z+13+k*44
        b(x,y,h,L,46,4,iron,'Patina')
        if medical and k%2:
            bottles(x-L/2+18,y,h+2,int((L-26)/12))
        else:
            for j in range(4):
                xx=x+(j-1.5)*L/4
                H=rand(17,35)
                d(xx,y,h+2+H*.5,L*.21,33,H,shade(paper,rand(.35,.79)),'Cloth')
                for s in [-1,1]:
                    d(xx,y+16.8*s,h+H*.61,L*.116,1,7,paper,'Cloth')
                d(xx,y,h+H+2,L*.216,34,2.1,dirty,'Cloth')
    ao(x,y,z,L+52,93)

def wheel(x,y,z):
    pipe((x,y-3,z+6),(x,y+3,z+6),6,black,'Rubber')
    d(x,y,z+6,9,6.4,8,iron,'Steel')
    d(x,y,z+13,5,4,9,steel,'Steel')

def cart(x,y,z,L=94,W=58):
    for i in [-1,1]:
        for j in [-1,1]:
            xx=x+i*(L*.5-3)
            yy=y+j*(W*.5-3)
            wheel(xx,yy,z)
            pipe((xx,yy,z+12),(xx,yy,z+101),2,steel,'Steel',True)
        pipe((x+i*(L*.5-3),y-W*.5,z+101),(x+i*(L*.5-3),y+W*.5,z+101),2.3,steel)
    for k in [19,54,88]:
        b(x,y,z+k,L,W,3,steel,'Steel')
        for s in [-1,1]:
            d(x,y+W*s*.5,z+k+3,L,1.3,6,iron,'Steel')
    ao(x,y,z,L+76,W+68)

def tray(x,y,z):
    d(x,y,z+1,49,33,2,(.81,.82,.77),'Steel')
    for s in [-1,1]:
        d(x+s*24,y,z+3,1.1,33,5,steel,'Steel')
        d(x,y+s*16,z+3,48,1.1,5,steel,'Steel')
    d(x,y,z+2.1,43,27,.3,(.39,.44,.41),'Steel')

def drip(x,y,z):
    pipe((x,y,z+9),(x,y,z+191),1.6,steel)
    for j in range(4):
        a=j*pi/2
        pipe((x,y,z+9),(x+24*cos(a),y+24*sin(a),z+4),2.7,iron)
    pipe((x-17,y,z+189),(x+17,y,z+189),1.6,steel)
    d(x-14,y,z+167,11,9,25,(.43,.52,.44),'Ceramic')
    pipe((x-14,y,z+188),(x-14,y,z+70),.55,ash,'Cloth',N=5)

def bed(x,y,z,num):
    # Long axis along X. Number plates and removable rails face the aisle.
    b(x,y,z+50,208,97,10,green,'Patina')
    b(x,y,z+63,202,92,18,shade(paper,.9),'Cloth')
    d(x-72,y,z+78,45,67,13,chalk,'Cloth',rand(-.07,.07))
    d(x+41,y,z+75,112,95,6,shade(olive,rand(.76,1.2)),'Cloth')
    d(x-8,y,z+79,17,96,5,ash,'Cloth')
    for s in [-1,1]:
        xx=x+s*103
        for q in [-1,1]:
            yy=y+q*47
            wheel(xx,yy,z)
            pipe((xx,yy,z+10),(xx,yy,z+105),2.65,iron,'Patina',True)
        for k in (51,101):
            pipe((xx,y-48,z+k),(xx,y+48,z+k),2.8,ash,'Patina',True)
        for j in range(-3,4):
            pipe((xx,y+j*12,z+52),(xx,y+j*12,z+99),1.35,ash,'Patina')
        d(xx+s*2,y,z+92,2,31,15,ash,'Cloth')
        sign(39+num,xx+s*3,y,z+92,s,0,26,13)
    ao(x,y,z,309,174)
    drip(x-87,y-72,z)

def clock_face(x,y,z,s=1):
    # Wall clock at three. Ring and hands are separate geometry.
    def edge(i,r,t):
        a=i*pi/30
        return (x+cos(a)*r,y+s*t,z+sin(a)*r)
    for k in range(60):
        P=[(x,y+s*6,z),edge(k,32,6),edge(k+1,32,6)]
        face(name,'Cloth',P if s>0 else P[::-1],paper,False,[(.25,.25),(.28,.26),(.29,.31)])
        pipe(edge(k,33,5),edge(k+1,33,5),3,green,'Patina')
        pipe(edge(k,26 if k%5==0 else 29,7),edge(k,31,7),.78 if k%5==0 else .31,iron)
    for i in range(4):
        a=i*pi*.5
        sign(60+i,x-21*sin(a)*s,y+s*6,z+21*cos(a),0,s,12,9)
    pipe((x,y+9*s,z),(x,y+9*s,z+27),1.1,black,'Patina')
    pipe((x,y+10*s,z),(x-18*s,y+10*s,z),1.5,red,'Patina')


def outside_windows(x0,x1,y,z,h,count,s):
    width=(x1-x0)/count
    for k in range(count):
        x=x0+(k+.5)*width
        b(x,y,z+46,width,20,92,jade)
        b(x,y,z+h-34,width,20,68,plaster)
        b(x-width*.5+15,y,z+h*.5,31,23,h,ash)
        for j in range(5):
            d(x-width*.5+32+(width-32)*j*.25,y,z+h*.5,4,12,h-128,green,'Patina')
        b(x,y,z+94,width,28,6,ash,'Terrazzo')
        b(x+16,y,z+h*.5+12,width-32,3,h-160,window,'Pane')
        d(x,y,z+h-111,width,12,4,green,'Patina')
        for j in range(11):
            d(x-width*.5+40+(width-48)*j/10,y+s*16,z+h*.5,1.8,2,h-145,iron,'Steel')

def wing(s):
    west=s<0
    E='Clinic' if west else 'Service'
    y0=-1020 if west else 920
    z=18
    def Y(t): return y0+s*t
    def span(a,b):return sorted([Y(a),Y(b)])
    def wallx(t,p,q,gaps=()):
        wall('X',Y(t),p,q,z,319,gaps,jade if west else olive,t==450)
    def wally(x,p,q,gaps=()):
        wall('Y',x,*span(p,q),z,319,gaps,olive if west else green)
    area(E+'Shell')
    # Remove blind shutters and the flat dark stop behind the windows. Keep the original facade.
    floor_slab(950,3650,*span(515,1800),z)
    ceiling(950,3650,*span(550,1800),337,31)
    ceiling(950,3650,*span(502,550),338,10)
    wally(950,506,1800)
    wally(3650,514,1310)
    outside_windows(950,3650,Y(1800),z,319,7,s)
    sign(0 if west else 6,1400 if west else 3200,Y(-26),292,0,-s,145)
    for k in range(9):
        xx=(1100+300*k) if west else (3500-300*k)
        if k in [1,5,8]:
            for j in [-1,1]:
                leaf(xx+j*53,Y(-7),z,-s*pi/2-j*s*.06,51)
            sign(([0,3,4] if west else [6,9,11])[[1,5,8].index(k)],xx,Y(22),255,0,s,87)
            d(xx,Y(16),z+2,112,26,2,iron,'Steel')
        else:
            b(xx,Y(7),z+171,246,2,182,window,'Pane')
            d(xx,Y(22),z+44,248,6,76,jade)
            d(xx,Y(28),z+78,243,18,4,ash,'Terrazzo')
    ids=[2,3,4] if west else [11,9,7]
    wallx(450,950,3650,[(1420,181,ids[0]),(2460,198,ids[1]),(3250,175,ids[2])])
    wallx(1320,950,3650,[(1430,177,11 if not west else 1),(2290,184,34),(3245 if west else 3500,181,34)])
    for x in [1850,2840]:
        wally(x,450,1320,[(Y(949),172,None)])
    for x in (1322,2557,3166):
        leaf(x,Y(466),z,s*pi*.5,86,jade if west else olive)
    for x in (1080,1810,2780,3590):
        b(x,Y(436),z+158,43,40,316,chalk)
        b(x,Y(432),z+54,45,51,107,jade,'Lime')
    # Exposed conduit with switches, corner guards and pipe clamps.
    for t,h in [(51,289),(53,305),(402,296)]:
        pipe((967,Y(t),z+h),(3628,Y(t),z+h),3.2,green,'Patina')
        for x in range(992,3630,162):
            d(x,Y(t),z+h,5,12,13,brass,'Steel')
    for x in [1180,2180,3040]:
        pipe((x,Y(432),z+282),(x,Y(432),z+126),1.8,green)
        d(x,Y(431),z+125,17,6,26,ash,'Ceramic')
        for i in [-1,1]:
            d(x+i*4,Y(426),z+125,5,4,12,black,'Patina')
    for x in [1140,1720,2300,2880,3460]:
        striplight(x,Y(207),z+315)
        striplight(x,Y(1535),z+316)
    for x in (1440,2350,3245):
        striplight(x,Y(853),z+317,pi/2)
        b(x,Y(891),z+307,31,838,22,shade(ash,.84))
        bounce(E+str(x),x,Y(676),z+221,558,3100,not west)
        bounce(E+'Window'+str(x),x,Y(1612),z+189,535,3900)
    for k,x in enumerate([1230,2170,3220]):
        bounce(E+'Glass'+str(k),x,Y(97),z+188,444,2250,k==0)
    area(E+'Corridor')
    # Benches outside the treatment and dispatch doors. Keep door centres and camera lanes clear.
    for x in [1790,2070,2830]:
        bench(x,Y(388),z,pi if west else 0,172)
    clock_face(1970,Y(438),z+214,-s)
    sign(24 if west else 31,2900,Y(438),z+190,0,-s,111)
    for x in [1570,2340,2990]:
        b(x,Y(1490),z+146,34,34,295,ash)
        b(x,Y(1490),z+57,36,36,113,jade)
        d(x,Y(1490),z+289,54,54,26,green)
    for x in range(1110,3520,185):
        d(x,Y(1297),z+297,8,31,20,iron,'Steel')
    for h in (282,300):
        pipe((970,Y(1267),z+h),(3628,Y(1267),z+h),5.5,iron,'Patina')
    sign(23,2910,Y(1332),z+157,0,s,140)
    sign(22,1700,Y(1332),z+174,0,s,112)
    rack(1150,Y(1710),z,237)
    if west:
        area('Registration')
        counter(1280,Y(947),z,303)
        counter(1100,Y(707),z,162)
        cabinet(1040,Y(1241),z,3,True)
        phone(1160,Y(947),z+83)
        ledger(1350,Y(947),z+83,-.2)
        sign(1,1270,Y(940),z+161,0,1,94)
        for x in (1193,1350):
            pipe((x,Y(943),z+80),(x,Y(943),z+176),1.6,iron)
        d(1272,Y(944),z+160,155,3,37,green)
        bench(1761,Y(665),z,-pi/2,215)
        bench(1749,Y(1158),z,-pi/2,151)
        area('Theatre')
        # The cart is at the head of the operating table, away from the entry and return aisles.
        x,y=2400,Y(902)
        b(x,y,z+7,146,76,14,iron,'Patina')
        b(x,y,z+43,60,52,64,jade,'Patina')
        b(x,y,z+79,214,87,10,steel,'Steel')
        for xx,L in [(x-79,51),(x,102),(x+79,49)]:
            b(xx,y,z+90,L,84,12,(.154,.211,.16),'Cloth')
        d(x-82,y,z+99,38,64,8,ash,'Cloth')
        for side in [-1,1]:
            d(x,y+side*44,z+81,157,3,5,steel,'Steel')
            d(x+36,y+side*42,z+90,8,14,12,dirty,'Wood')
        ao(x,y,z,330,181)
        cart(2610,Y(747),z)
        tray(2606,Y(749),z+90)
        bottles(2576,Y(733),z+56,5)
        drip(2240,Y(998),z)
        rack(2010,Y(1246),z,205,True)
        cabinet(2490,Y(1257),z,4)
        counter(2018,Y(647),z,174)
        bottles(1966,Y(637),z+84,8)
        b(2019,Y(644),z+86,68,45,6,chalk,'Ceramic')
        for xx in [1993,2044]:
            pipe((xx,Y(671),z+87),(xx,Y(671),z+116),2.1,steel)
            pipe((xx,Y(671),z+116),(xx,Y(648),z+116),2.1,steel)
        # Counterbalanced ceiling examination lamp with six recessed enamel reflectors.
        pipe((2150,Y(1038),z+311),(2150,Y(1038),z+232),5,iron)
        pipe((2150,Y(1038),z+239),(2300,Y(903),z+232),5.1,steel)
        pipe((2300,Y(903),z+232),(2350,Y(926),z+201),4,iron)
        for j in range(24):
            def point(i,r,h):
                a=i*pi/12
                return (2350+r*cos(a),Y(926)+r*sin(a),z+h)
            face(name,'Patina',[point(j,46,191),point(j,21,213),point(j+1,21,213),point(j+1,46,191)],jade,False)
            pipe(point(j,46,191),point(j+1,46,191),2.1,steel)
        for j in range(6):
            p=point(j*4,26,192)
            d(*p,16,16,9,paper,'Ceramic')
        bounce('TheatreLight',2160,Y(1120),214,465,3150,True)
        area('Sterile')
        rack(3000,Y(1248),z,213,True)
        rack(3437,Y(1253),z,205,True)
        counter(3090,Y(744),z,260)
        bottles(2980,Y(748),z+84,11)
        cabinet(3470,Y(551),z,2,False,-1)
        cart(3480,Y(1005),z)
        tray(3480,Y(1005),z+90)
        sign(39,3530,Y(1308),z+230,0,1,102)
    else:
        area('Stores')
        for t in (568,839,1198):
            rack(1124,Y(t),z,223)
        cabinet(1570,Y(1235),z,3,False,-1)
        cart(1680,Y(623),z)
        area('Mess')
        for xx in (2020,2690):
            counter(xx,Y(817),z,158,79,False)
            bench(xx,Y(687),z,pi,157)
            bench(xx,Y(1138),z,0,147)
            tray(xx-6,Y(818),z+84)
        cart(2013,Y(515),z)
        cart(2640,Y(1218),z)
        clock_face(2040,Y(1308),z+218,-1)
        area('Workshop')
        counter(3255,Y(1039),z,307,88)
        b(3255,Y(1112),z+160,307,8,125,wood,'Wood')
        for xx in [3104,3406]:
            b(xx,Y(1112),z+111,8,11,222,iron,'Steel')
        for i in range(13):
            xx=3135+i*20
            d(xx,Y(1106),z+181,7,12,5,iron,'Steel')
            pipe((xx,Y(1101),z+180),(xx,Y(1101),z+rand(121,153)),2.35,iron)
        for i in range(4):
            d(3170,Y(1052),z+88+i*9,73,44,8,shade(wood,rand(.51,1)),'Wood')
        rack(3040,Y(560),z,217)
        cabinet(3475,Y(525),z,2,False,-1)
        sign(6,3256,Y(1104),z+208,0,-1,78)
        cart(3510,Y(819),z)
    area(E+'Scuffs')
    for i in range(78):
        x,t=rand(1004,3530),rng.choice([rand(390,430),rand(35,60),rand(1250,1298),rand(1702,1773)])
        d(x,Y(t),z+rand(.18,.55),rand(3,16),rand(2,15),.27,
          rng.choice([dirty,paper,ash,green]),'Cloth',rand(-2,2))


def mainblock():
    # First two floors use the existing tower elevations: 69 and 357 centimetres.
    for s in (-1,1):
        end=-1532 if s<0 else 1372
        far=-2820 if s<0 else 2720
        section='West' if s<0 else 'East'
        area(section+'Bridge')
        def Y(t):return end+s*t
        def length(a,b):return sorted([a,b])
        floor_slab(3650,4760,*length(Y(114),far),18)
        steps(4130,Y(114),18,3,0,-s,1260,17,38)
        ceiling(3650,4760,*length(end,far),337,31)
        wall('Y',4760,*length(end,far),18,319)
        outside_windows(3650,4760,far,18,319,3,s)
        wall('X',end,3650,4760,69,269,[(4440,321,None)])
        sign(26,4435,Y(13),297,0,s,110)
        for x in (4190,4680):
            rail((x,Y(181),18),(x,Y(-5),69))
        bench(4674,Y(748),18,-pi/2,240)
        cabinet(3830,far-s*65,18,4,False,-s)
        sign(34,4749,Y(455),202,-1,0,117)
        for n in [325,878]:
            striplight(4300,Y(n),335,pi/2)
            bounce(section+str(n),4260,Y(n),209,544,3080,n==325)
        # Fill the two seams behind the old side walls.
        b(3644,Y(214),177,21,429,319,plaster)
        b(3870,Y(6),41,470,30,56,ash)
    area('Gallery')
    floor_slab(4140,6440,-1532,1372,69)
    for x0,x1,y0,y1 in [(4140,4690,-1532,1372),(5540,6440,-1532,1372),
                        (4690,5540,-1532,-259),(4690,5540,99,1372)]:
        floor_slab(x0,x1,y0,y1,357,19)
    ceiling(4140,6440,-1532,1372,629,25)
    b(5290,-80,667,2340,2944,33,dirty,'Stone')
    # Keep the upper four storeys visually enclosed behind the existing facade.
    b(4077,-80,1225,18,2890,1152,(.07,.068,.055))
    b(4135,-80,652,21,2900,31,ash)
    for i in range(12):
        y=(i-5.5)*242-80
        for k in (0,1):
            h=69+288*k
            if i in (5,6) and k==0: continue
            b(3640,y,h+154,3,189,140,window,'Pane')
            d(3656,y,h+47,7,185,77,jade)
            d(3661,y,h+82,16,189,5,ash,'Terrazzo')
        for k in range(2,6):
            b(3640,y,69+288*k+154,3,189,140,(.049,.068,.061),'Glass',False)
    # Openings connect both rear passages on the ground floor. The gallery has real guardrails.
    for fl,z in enumerate((69,357)):
        area('Inpatient' if not fl else 'Upper')
        wall('Y',6434,-1532,1372,z,272)
        for side in [-1,1]:
            end=-1532 if side<0 else 1372
            outside_windows(4760 if not fl else 4140,6440,end,z,272,5,side)
        neg=[(5210,173,13 if not fl else 17),(6080,173,14 if not fl else 18)]
        pos=[(5200,179,15 if not fl else 19),(6060,178,32 if not fl else 11)]
        wall('X',-528,4785,6440,z,270,neg)
        wall('X',365,4785,6440,z,270,pos)
        wall('Y',4785,-1532,-528,z,270,[(-922,199,13 if not fl else 17)])
        wall('Y',4785,365,1372,z,270,[(851,197,15 if not fl else 19)])
        wall('Y',5656,-1532,-528,z,270,[(-1007,188,14 if not fl else 18)])
        wall('Y',5656,365,1372,z,270,[(930,192,32 if not fl else 11)])
        for side in (-1,1):
            for j in [3990,4620]:
                y=-568 if side<0 else 402
                b(j,y,z+135,43,42,270,plaster)
                b(j,y,z+57,46,46,114,jade)
                d(j,y,z+114,48,48,5,wood,'Wood')
                d(j,y,z+253,64,64,35,green,'Patina')
        for y in [-1220,-759,565,1160]:
            striplight(3899,y,z+269,pi/2)
            bounce('Facade'+str(z)+'_'+str(y),3729,y,z+161,583,2760)
        for y in [-1020,963]:
            for x in [5250,6050]:
                striplight(x,y,z+267)
                bounce('Rear'+str(z)+'_'+str(x)+'_'+str(y),x,y+(-204 if y<0 else 190),z+184,706,4570,y>0)
        for x in (4390,6030):
            bounce('Landing'+str(z)+'_'+str(x),x,-56,z+198,610,3440,x>5000)
        for y in [-1210,1070]:
            bench(3720,y,z,pi/2,202)
        for y in [-530,388]:
            pipe((4820,y,z+262),(6422,y,z+262),2.6,green)
        for x in (5100,5890):
            for y in (-380,226):
                striplight(x,y,z+267)
        for s in (-1,1):
            x=4785
            y=-918 if s<0 else 842
            leaf(x+14,y+88,z,-.14,85)
        sign(29+fl,6422,-85,z+173,-1,0,163)
        sign(57,6422,-85,z+109,-1,0,133)
    area('Stairs')
    # 18 risers, no hidden ramp. Each step is a collision surface.
    steps(4892,-80,69,18,1,0,268,16,36)
    for y in [-211,51]:
        rail((4901,y,78),(5540,y,357))
    for y in [-257,97]:
        rail((4690,y,357),(5540,y,357))
    rail((4690,-257,357),(4690,97,357))
    for j in range(3):
        d(4690,-80,379+32*j,9,342,6,iron,'Steel')
    sign(29,4620,-543,257,0,1,93)
    sign(30,4620,-543,545,0,1,93)
    sign(20,4612,-542,294,0,1,136)
    sign(21,4615,379,274,0,-1,123)
    bounce('StairVoid',5140,-85,459,514,2890)
    area('Intake')
    counter(4415,-1047,69,339)
    counter(4550,-1233,69,82,298,False)
    sign(12,4410,-1005,113,0,1,136)
    phone(4324,-1043,153)
    ledger(4470,-1034,153)
    cabinet(4149,-1447,69,4,True)
    clock_face(3901,-1516,266)
    for k in range(6):
        bench(4156+270*(k%2),617+205*(k//2),69,0,190)
    sign(24,3913,1356,239,0,-1,111)
    area('Wards')
    for j,x in enumerate([4990,5426,5820,6245]):
        for k,y in enumerate([-1317,-706]):
            bed(x,y,69,1+j*2+k)
    for j,x in enumerate([4977,5320]):
        bench(x,649,69,pi,208)
        bench(x,1128,69,0,208)
    bench(5517,1255,69,.34,79)
    clock_face(5290,1356,269,-1)
    cabinet(5770,1295,69,8,True,-1)
    rack(6230,470,69,200)
    counter(6086,874,69,231)
    ledger(6042,868,153,.43)
    cart(6304,-85,69)
    tray(6304,-85,159)
    area('Duty')
    cabinet(4908,-1468,357,9,True)
    counter(5300,-1222,357,302,101)
    phone(5210,-1229,441)
    ledger(5290,-1227,441)
    for i in range(3):
        d(5358,-1209,443+3*i,48,32,2.6,shade(paper,.67+i*.08),'Cloth',.04*i)
    sign(37,5118,-1445,580,0,1,120)
    bench(5481,-612,357,0,168)
    cabinet(5764,-1465,357,9,True)
    cabinet(5764,-605,357,3,True,-1)
    cabinet(6260,-605,357,2,True,-1)
    counter(6121,-1089,357,282,102)
    for i in range(3):
        ledger(6030+87*i,-1095,441,.11*i)
    bed(5200,1156,357,12)
    counter(5400,632,357,193,69)
    bottles(5385,627,441,4)
    rack(5840,1210,357,217)
    rack(6190,1198,357,220)
    cabinet(5790,450,357,2,False,-1)
    cabinet(6240,450,357,2,False,-1)
    sign(31,3918,1356,546,0,-1,130)
    bench(4125,-1133,357,pi,222)
    bench(4135,865,357,0,220)
    cabinet(4080,-1438,357,5,False)

def elevation(x,y):
    # Broad dishing, broken by smaller ripples. The water is a separate level plane.
    s=.22*sin(.051*x+.046*y)+.14*sin(.096*y-.051*x)+.11*cos(.153*x+.131*y)
    shape=.43*cos(.021*y+.013*x+.93*sin(.017*x))+.35*sin(.033*x-.023*y-.54*cos(.039*y))
    centers=[(155,-255,79,116),(233,207,133,66),(807,45,213,139),
             (1179,-307,87,114),(1422,235,116,177),(1820,-114,215,151),
             (2283,329,152,85),(2486,-138,226,121),(2833,102,119,70)]
    low=max(0.,max(1.2-((x-a)/u)**2-((y-b)/v)**2 for a,b,u,v in centers))
    return .88+s+shape-1.31*low+max(0,abs(y)-580)*.003


def traces():
    # Individual heel and tread segments from the court to the theatre.
    area('Trail')
    pts=[(578,-36),(868,-376),(1048,-551),(1190,-704),(1379,-941),(1400,-1111),
         (1620,-1220),(2160,-1228),(2435,-1310),(2461,-1597),(2421,-1684)]
    side=1
    for a,c in zip(pts,pts[1:]):
        ang=atan2(c[1]-a[1],c[0]-a[0])
        for i in range(int(dist(a,c)/57)):
            x,y=mix(a,c,(i+.38)/int(dist(a,c)/57))
            x+=side*10*sin(ang)
            y-=side*10*cos(ang)
            if abs(y)<625:
                z=max(0.,elevation(x,y))+.49
            elif y>-1020:
                z=16.38
            else:
                z=18.45
            a0=ang+rand(-.105,.105)-.1*side
            col=shade((.074,.045,.026),rand(.43,1.05))
            for ox,w,l in [(-9,7,6),(-1,8,2),(2,9,2),(5,9,2),(8,8,2),(11,5,2)]:
                d(x+ox*cos(a0),y+ox*sin(a0),z,l,w,.24,col,'Rubber',a0)
            side*=-1

def unwrap():
    # Preserve the existing courtyard, player start, masonry, camera actors and facade frames.
    remove={side+'_'+suffix for side in ('Arcade','Annex') for suffix in ('Rubber','Wood','Glass')}
    remove.update(['ArcadeDoor_Paint','AnnexDoor_Paint','Stairwell_Rubber','Ward_Rubber','Ward_Glass'])
    items=actors.get_all_level_actors()
    targets=[a for a in items if a.get_actor_label() in remove]
    require(len(targets)==len(remove),[a.get_actor_label() for a in targets])
    for a in items:
        if a.get_actor_label().startswith('Hill_'):
            p=a.get_actor_location()
            a.set_actor_location(V(1350+(p.x-1350)*2.35,p.y*2.35,p.z),False,False)
            a.set_actor_scale3d(V(2.35,2.35,1.0))
    for a in targets:
        require(actors.destroy_actor(a),str(a))

def cameras():
    view('Clinic',(1094,-1280,167),-1.,-2,79)
    view('Threshold',(2380,-1242,172),-4,-88,78)
    view('Theatre',(2154,-1544,163),-10,-58,79)
    view('Tray',(2759,-1604,142),-14,-138,72)
    view('Crossing',(3863,479,220),-5,-78,83)
    view('DayRoom',(4926,460,221),-7,64,76)
    view('Ward',(4930,-972,223),-7,-16,84)
    view('Stair',(4042,-110,227),-2,3,84)
    view('Mess',(2327,1447,182),-6,92,89)
    view('Workshop',(3105,1494,165),-4,74,78)
    view('Files',(5784,-825,518),-14,-37,80)
    view('Upper',(6010,-101,511),-6,179,81)


def interior_detail():
    def notice(x,y,z,s):
        d(x,y,z,178,6,92,wood,'Wood')
        d(x,y+s*4,z,168,4,82,(.16,.113,.066),'Lime')
        for j in range(10):
            xx=x+(j%5-2)*31+rand(-1,1)
            zz=z+(j//5-.5)*38+rand(-2,2)
            d(xx,y+s*7,zz,25,.8,32,shade(paper,rand(.71,1.1)),'Cloth')
            d(xx,y+s*8,zz+11,14,.7,1.5,red,'Cloth')
            for k in range(7):
                d(xx,y+s*8,zz+7-k*3,rand(10,22),.6,.5,dirty,'Cloth')
            d(xx,y+s*8,zz+15,1.5,1.5,1.5,iron,'Steel')
    def curtain(x,y,z,L,theta):
        # A concertina screen made of folded cloth held on a suspended steel track.
        def c(u,v,h):
            return (x+u*cos(theta)-v*sin(theta),y+u*sin(theta)+v*cos(theta),z+h)
        for a in (0,L*.92):
            pipe(c(a,0,220),c(a,0,309),1.8,steel)
        pipe(c(-4,0,222),c(L+32,0,222),1.6,steel)
        for k in range(int(L/6)):
            v1,v2=(3,-3) if k%2 else (-3,3)
            a,r=k*6,(k+1)*6
            P=[c(a,v1,32+sin(a*.16)),c(r,v2,32+sin(r*.16)),c(r,v2,211),c(a,v1,211)]
            color=shade((.19,.32,.246),rand(.63,.94) if k%2==0 else rand(.9,1.21))
            for p in [P,P[::-1]]:
                face(name,'Cloth',p,color,False)
            if k%2==0: pipe(c(a,0,222),c(a,v1,210),.85,brass)
    def pages(x,y,z,n):
        for i in range(n):
            a=rand(-2.3,2.3)
            xx,yy=x+rand(-61,69),y+rand(-38,43)
            h=z+.6+i*.14
            d(xx,yy,h,22.5,31,.22,shade(paper,rand(.5,.93)),'Cloth',a)
            for k in range(6):
                w=10-k*2.75
                d(xx-sin(a)*w,yy+cos(a)*w,h+.14,rand(9,18),1.1 if k==0 else .34,.11,
                  red if k==0 else iron,'Cloth',a)
    area('Evidence')
    notice(2910,-1451,153,1)
    notice(1840,1353,157,-1)
    notice(5842,-548,549,-1)
    notice(5805,346,222,-1)
    curtain(2712,-2065,18,138,-pi/2)
    curtain(2010,-2110,18,132,.04)
    for x,z in [(5237,69),(6033,69)]:
        curtain(x-231,-1421,z,167,0)
    pages(2250,-1430,18,6)
    pages(2662,-2061,18,6)
    pages(6192,-880,357,8)
    pages(4430,-586,69,4)
    pages(3178,1544,18,4)
    pages(3921,259,69,6)
    pages(5227,965,69,4)
    pages(3827,-896,357,5)
    # Steel lever wheel, angle brackets and hydraulic column under the examination table.
    for i in range(16):
        def crank(j):
            a=j*pi/8
            return (2387+cos(a)*14,-1885,58+sin(a)*14)
        pipe(crank(i),crank(i+1),1.55,iron)
        if i%4==0:pipe((2387,-1885,58),crank(i),1.1,steel)
    pipe((2387,-1881,58),(2387,-1921,58),3,iron)
    for j in (-1,1):
        for k in (-1,1):
            pipe((2400+j*28,-1922+k*19,55),(2400+j*69,-1922+k*32,95),2.9,iron)
    # Overhead records shelves in the duty room.
    rack(5540,-1382,357,155)
    clock_face(5319,-1515,591)
    # Anchored water stains and a chipped render edge, concentrated around the baseboards.
    for x0,x1,y,z,s in [(958,3650,-1470,18,1),(960,3650,1370,18,-1),
                 (4790,6436,-528,69,1),(4790,6436,365,69,-1),
                 (960,3650,-2340,18,1),(960,3650,2240,18,-1)]:
        for j in range(114):
            xx=rand(x0+16,x1-16)
            if any(abs(xx-dx)<119 for dx in [1420,1430,2290,2460,3250,3500,5210,6080]): continue
            H=rand(4,47)
            width=rand(2,12)
            zz=z+rand(15,45)
            P=[(xx,y+s*10.15,zz),(xx+width,y+s*10.15,zz+3),
               (xx+width*.61,y+s*10.15,zz+.9*H),(xx+rand(.1,.29)*width,y+s*10.15,zz+H)]
            face(name,'Lime',P if s>0 else P[::-1],shade((.19,.15,.095),rand(.6,1.25)),False)

def finish():
    total=0
    for (name,solid,key),(pts,uvs,cols,ids) in sorted(batches.items()):
        lo=[min(axis) for axis in zip(*pts)]
        hi=[max(axis) for axis in zip(*pts)]
        pivot=mix(lo,hi,.5)
        path=DIR+'/Meshes/SM_WI_'+name
        mat=material(key)
        if apply_review:
            mesh=load(path)
            require(mesh,path)
        else:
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
        actor=spawn(u.StaticMeshActor,'WI_'+name,'Interior/'+name.split('_')[0],pivot)
        c=actor.static_mesh_component
        c.set_static_mesh(mesh)
        c.set_material(0,mat)
        c.set_collision_profile_name(u.Name('BlockAll' if solid else 'NoCollision'))
        if key in ['Glass','Water','Letters','Pane','Contact']:
            setp(c,cast_shadow=False)
        total+=len(ids)
    target=LEVEL if apply_review else TEST
    require(levels.save_map(world,target),'save level')
    u.log('WARD SAVED '+str((target,len(batches),total)))

apply_review=globals().get('APPLY_REVIEW',False)

def build():
    global world
    if not apply_review:
        require(not assets.does_asset_exist(TEST),'Review map already present')
    world=levels.load_map(LEVEL)
    require(world,'Base level')
    require(not any(a.get_actor_label().startswith('WI_') for a in actors.get_all_level_actors()),'Interior already built')
    unwrap()
    wing(-1)
    wing(1)
    mainblock()
    traces()
    interior_detail()
    cameras()
    finish()

if not globals().get('RAIN_IMPORT_ONLY', False):
    build()
