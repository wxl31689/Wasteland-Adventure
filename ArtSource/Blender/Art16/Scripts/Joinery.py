"""Cedar Hollow woodworking, thrown ware, station fittings and masonry. UE local centimetres."""
import json,sys,math,bmesh,bpy as b,random
from math import sin,cos,pi,atan2
from mathutils import Vector
from pathlib import Path

def point(p):return Vector((p[0]*.01,-p[1]*.01,p[2]*.01))
class Kit:
    def __init__(self,o,make,restart=False):
        self.o=o
        self.make=make
        self.restart=restart
        self.m=bmesh.new()
        if not restart:self.m.from_mesh(o.data)
        self.names=[] if restart else [m.name[5:] for m in o.data.materials]
        self.uv=self.m.loops.layers.uv.verify()
        self.rings=0
    def face(self,verts,shade,smooth=False,custom=None):
        f=self.m.faces.new(verts)
        f.normal_update()
        if shade not in self.names:self.names.append(shade)
        f.material_index=self.names.index(shade)
        f.smooth=smooth
        axis=max(range(3),key=lambda d:abs(f.normal[d]))
        for j,l in enumerate(f.loops):
            x,y,z=l.vert.co
            uv=[(y,z),(x,z),(x,y)][axis]
            l[self.uv].uv=custom[j] if custom else (uv[0]*.67+.47,uv[1]*.67+.48)
        return f
    def shell(self,rings,shade,smooth=True,caps=True):
        self.rings+=1
        prev=None
        for j,ring in enumerate(rings):
            row=[self.m.verts.new(p) for p in ring]
            if prev:
                s=shade[j-1] if isinstance(shade,list) else shade
                for i in range(len(row)):
                    self.face((prev[i-1],prev[i],row[i],row[i-1]),s,smooth)
            elif caps:self.face(row[::-1],shade[0] if isinstance(shade,list) else shade)
            prev=row
        if caps:self.face(prev,shade[-1] if isinstance(shade,list) else shade)
    def rod(self,a,d,r,shade='Oak',sides=16,profile=None):
        a,d=point(a),point(d)
        vec=d-a
        basis=Vector((0,0,1)).rotation_difference(vec.normalized())
        profile=profile or [(0,1),(1,1)]
        section=[basis@Vector((cos(i*2*pi/sides),sin(i*2*pi/sides),0))*.01*r for i in range(sides)]
        self.shell([[a+v*scale+vec*t for v in section] for t,scale in profile],shade)
    def turn(self,x,y,shape,shade='Oak',sides=48):
        self.shell([[point((x+r*cos(i*2*pi/sides),y-r*sin(i*2*pi/sides),z)) for i in range(sides)] for r,z in shape],shade)
    def box(self,c,d,shade='Oak',radius=.24,s=3):
        x,y,z=c
        dx,dy,dz=[q*.5 for q in d]
        radius=min(radius,dx*.96,dy*.96)
        rim=min(radius*.45,dz*.86)
        def ring(z,k):
            vs=[]
            for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                for j in range(s+1):
                    t=(i+j/s)*pi*.5
                    vs.append(point((x+sx*(dx-radius)+cos(t)*k,y-sy*(dy-radius)-sin(t)*k,z)))
            return vs
        self.shell([ring(z-dz,radius-rim*.68),ring(z-dz+rim,radius),ring(z+dz-rim,radius),ring(z+dz,radius-rim*.68)],shade,False)
    def tube(self,path,r,shade='Iron',sides=10):
        q=[point(p) for p in path]
        ref=Vector((0,1,0))
        rings=[]
        for i,p in enumerate(q):
            t=(q[min(i+1,len(q)-1)]-q[max(i-1,0)]).normalized()
            if abs(ref.dot(t))>.96:ref=Vector((1,0,0)) if abs(t.x)<.8 else Vector((0,0,1))
            v=t.cross(ref).normalized()
            ref=v.cross(t).normalized()
            rr=r[i] if isinstance(r,list) else r
            rings.append([p+(ref*cos(j*2*pi/sides)+v*sin(j*2*pi/sides))*(rr*.01) for j in range(sides)])
        self.shell(rings,shade)
    def finish(self):
        m=self.o.data
        if self.restart:
            m=b.data.meshes.new(self.o.name+'_Turning')
            self.o.data=m
        self.m.normal_update()
        # Clearing material slots after assigning faces collapses all their indices to zero.
        m.materials.clear()
        for s in self.names:m.materials.append(self.make(s))
        self.m.to_mesh(m)
        self.m.free()
        m.update()
        return self.rings

def cup(k):
    wall=[(3.57,0),(3.72,.04),(3.82,.18),(3.83,.36),(3.96,.43),(4.19,.67),(4.33,1.08),(4.41,1.88),
          (4.46,3.1),(4.50,4.6),(4.54,6.6),(4.55,7.52),(4.56,7.64),(4.57,7.89),(4.57,8.25),
          (4.58,8.66),(4.58,8.87),(4.57,9.24),(4.51,9.41),(4.39,9.5),(4.27,9.5),(4.17,9.41),
          (4.13,9.27),(4.09,8.4),(3.99,2.6),(3.93,1.6),(3.74,1.15),(3.41,.95)]
    k.turn(0,0,wall,['Mocha' if i in (12,14,22) else 'Bone' for i in range(len(wall)-1)],96)
    # Ceramic handle with broad welded pads. Negative space stays clear.
    q=[(4.19,0,7.43),(4.63,0,7.52),(5.1,0,7.68),(5.75,0,7.81),(6.34,0,7.72),(6.89,0,7.48),
       (7.33,0,7.03),(7.58,0,6.35),(7.65,0,5.55),(7.5,0,4.7),(7.11,0,3.89),(6.59,0,3.28),
       (5.93,0,2.75),(5.34,0,2.37),(4.63,0,2.17),(4.16,0,2.06)]
    k.tube(q,[.97,.85,.72,.68,.67,.67,.66,.66,.65,.62,.6,.59,.6,.62,.75,.88],'Bone',28)
    k.turn(0,0,[(4.089,7.89),(4.124,8.01),(4.095,8.038),(4.02,7.98),(3.73,7.954),(3.4,7.95)],'Coffee',96)
    rng=random.Random(16)
    for i in range(67):
        a=rng.uniform(-.9,.73) if i<43 else rng.uniform(-pi,pi)
        d=rng.uniform(3.72,4.03)
        r=rng.uniform(.019,.066)
        k.turn(d*cos(a),d*sin(a),[(r,7.95),(r,7.982),(.55*r,8.001)],'Tea',7)
def table(k):
    k.turn(0,0,[(11,3.5),(14,9),(14.8,12),(14.6,12.9),(13,13.35),(12.8,14),(11,15),(9.6,17),(9.2,19),
         (9.2,22),(11,23),(11.3,24),(11.3,25),(10.9,25.5),(9.3,26),(7.8,33),(7.5,42),(8.8,48),
         (10,51),(12,53.8),(12.2,54.6),(11.8,55.4),(11.3,55.6),(11.3,57),(13,59),(19,63),(22,67),(32,70)],'Oak',80)
    for a in range(4):
        t=a*pi/2+.7854
        path=[(r*cos(t),r*sin(t),z) for r,z in [(6,16),(13,15),(22,12),(30,8),(41,6.4),(45,6.2)]]
        k.tube(path,[5.8,6.8,5.1,4.4,4.85,4.2],'Oak',24)
        k.turn(43*cos(t),43*sin(t),[(4,0),(4.6,.58),(4.7,1),(4.4,2.7),(3.8,3.5),(4,5)],'Brass',24)
    k.turn(0,0,[(68,65),(69,65.2),(69,65.9),(68.75,66.4),(68.75,70.4),(70,71),(70,72),(82.3,72.2),
      (83.5,72.6),(84.2,73.3),(84.2,73.9),(83.7,74.32),(83.85,74.61),(84.75,75.06),(85,75.44),(85,76.87),
      (84.7,77.44),(83.9,77.93),(83.47,78)],['Brass' if i in (1,10,14) else 'Oak' for i in range(18)],152)
    for z,r in [(19.8,9.3),(22,9.4),(56.2,11.38)]:
        k.turn(0,0,[(r-.6,z-.3),(r,z),(r,z+.6),(r-.6,z+.79)],'Brass')
    # Inlaid fine dark concentric border in the outer 5 cm, clear of the place settings.
    for rr in (79.9,80.38):
        k.turn(0,0,[(rr+.10,77.96),(rr+.10,78.018),(rr-.07,78.018),(rr-.07,77.96)],'Lacquer',144)
def chair(k):
    k.box((0,0,45),(45,45.8,5),'Oak',6,7)
    for s in (-1,1):
        for t in (-1,1):
            k.rod((s*19.1,t*19.2,.201),(s*15.7,t*15.9,44),2.5,'Oak',18,
             [(0,.75),(.036,.84),(.068,.68),(.138,.5),(.226,.53),(.282,.81),(.302,.84),(.326,.76),
              (.40,.55),(.51,.6),(.63,.92),(.71,.99),(.748,.88),(.79,.89),(.86,.7),(1,1)])
        k.rod((s*18,-18,15),(s*18,18,15),1.24)
        k.rod((s*18.7,17,46),(s*20,23.5,92),2.34,'Oak',20,[(0,.94),(.07,1.02),(.17,.82),(.51,.69),(.84,.87),(.93,1.05),(1,.92)])
    k.rod((-18,0,15),(18,0,15),1.28)
    for i in range(-4,5):
        k.rod((i*3.56,17.8-.2*i*i,47),(i*3.96,23.6-.29*i*i,91),1.28,'Oak',16,[(0,1),(.08,.9),(.18,.61),(.4,.78),(.7,.92),(.87,.66),(1,.88)])
    k.tube([(21.2*sin(t),17.8+5.67*cos(t),89+4.4*cos(t)) for t in [-1.16+i*2.32/22 for i in range(23)]],3.18,'Oak',20)
def exterior(k,n,bb):
    # The distant landscape is behind a second plane of independently modelled mullions.
    lo,hi=bb
    u0={'Living':.32,'Dining':.125,'Kitchen':.0,'Squad':.29,'Bench':.04,'Records':.15}
    u=next(s for t,s in u0.items() if t in n)
    x0,y0,z0=lo
    x1,y1,z1=hi
    night='_P_' in n
    for i in range(10):
        def edge(j,upper):
            t=j/10
            return k.m.verts.new(point((x0+(x1-x0)*t,y1-(y1-y0)*(t*2-1)**2,z1 if upper else z0)))
        a=u+.66*i/10
        c=a+.066
        k.face([edge(i,0),edge(i,1),edge(i+1,1),edge(i+1,0)],'Night' if night else 'Sky',False,[(a,.12),(a,.93),(c,.93),(c,.12)])
def desk(k):
    k.box((0,0,79.88),(156,105,7.24),'Oak',2.3,6)
    for s in (-1,1):
        c=s*56
        for d in (-1,1):
            for q in (-1,1):
                k.box((c+d*14.5,q*39,5.5),(6.5,6.5,11),'Lacquer',1)
                k.box((c+d*14.5,q*39,1.12),(6.65,6.65,1.82),'Brass',1)
        k.box((c,0,42),(38,90,69),'Oak',1.3)
        k.box((c,0,10.8),(39.5,93,5.2),'Lacquer',.92)
        for x in (c-16.9,c+16.9):
            k.box((x,-46.5,44),(3.4,4.4,61),'Oak',.63)
            for t in (-1,0,1):k.box((x+t*.8,-48.72,44),(.25,.32,50),'Lacquer',.11,1)
        for j,(z,h) in enumerate([(24,19),(44.4,19),(61,12),(72,8)]):
            k.box((c,-45.95,z),(30.1,2.5,h),'Oak',.61)
            k.box((c,-47.25,z),(26.3,.43,h-2.6),'Lacquer')
            k.box((c,-47.55,z),(25.1,.54,h-3.7),'Oak')
            k.box((c,-47.97,z+1),(8.6,.67,3.1),'Brass')
            k.box((c,-48.33,z+1),(7.4,.09,1.96),'Milk')
            for sx in (-1,1):
                k.rod((c+sx*5.5,-47.8,z-1),(c+sx*5.5,-50.5,z-1),.67,'Brass')
            k.tube([(c-5.5,-50.45,z-1),(c-4,-50.95,z-1.25),(c+4,-50.95,z-1.25),(c+5.5,-50.45,z-1)],.49,'Brass')
    k.box((0,40,45),(79,7,60),'Oak',1.7)
    k.box((0,-2,70),(76,90,12.7),'Oak')
    k.box((0,-47.25,70),(68,2,9.1),'Lacquer')
    for x in (-21,21):k.rod((x,-48.1,70),(x,-51.55,70),1.4,'Brass',24,[(0,.92),(.3,.5),(.76,1),(.98,.94),(1,.75)])
    for z in (77.34,81.9):k.box((0,-52.36,z),(151,.33,.42),'Brass')
def lamp(k):
    k.turn(0,0,[(9,0),(9.25,.28),(9.25,.81),(9.1,1.4),(8.62,1.72),(8.62,2.1),(7.77,2.9),
        (5.9,3.74),(3.4,4.6),(3.1,5.6),(1.8,6.1),(1.6,7.5),(1.4,8.1),(1.12,9.1),(1.12,28),
        (1.65,28.59),(1.96,30),(1.7,31),(.33,32.4)],'Brass',64)
    for z,r in [(1.74,8.99),(4.1,5.56),(7.5,1.8),(12,1.35),(27.8,1.41)]:
        k.turn(0,0,[(r-.16,z-.16),(r,z),(r,z+.23),(r-.16,z+.37)],'Lacquer',36)
    for s in (-1,1):
        k.tube([(0,0,29.8),(s*8,0,30.3),(s*12,0,31.5),(s*15,-1.3,32.46),(s*15,-5,33.27),(s*15,-9,33)],.55,'Brass')
    k.rod((-16.4,-9,33),(16.4,-9,33),1.14,'Brass')
    # Deep green glass hood rolled over a warm inner light.
    for mat,r in [('Glass',6.8),('Warm',6.49)]:
        rows=[]
        for i in range(21):
            t=(i/20-.5)*3.34
            y=-9+r*sin(t)
            z=31.7+r*cos(t)
            rows.append([point((13.8,y,z)),point((-13.8,y,z))])
        for i in range(20):
            a,d=rows[i],rows[i+1]
            verts=[k.m.verts.new(p) for p in (a[0],a[1],d[1],d[0])]
            k.face(verts if mat=='Glass' else verts[::-1],mat,True)
        for s in (-1,1):k.rod((-13.88,-9+s*r,31),(13.88,-9+s*r,31),.145,'Brass',10)
    for j in range(18):k.rod((10,-8,31-.55*j),(10,-8,30.52-.55*j),.22,'Brass',8)
    k.turn(10,-8,[(.4,19.56),(.7,19.9),(.52,20.95),(.18,21.56)],'Brass',12)

def knob(k):
    x,y,z=-47.45,-7,104
    surf=[(0,.17),(.027,.335),(.061,.48),(.139,.688),(.24,.853),(.36,.959),(.5,1),(.64,.959),(.76,.853),(.861,.688),(.939,.48),(.973,.335),(1,.17)]
    surf=[((1-cos(pi*i/48))*.5,sin(pi*i/48)) for i in range(1,48)]
    k.rod((x,y+4.70,z),(x,y-4.70,z),3.32,'Brass',56,surf)
    k.rod((x,-11.59,z),(x,-11.707,z),.67,'Lacquer',28)
    k.box((x,-11.714,z),(.81,.056,.105),'Iron',.02)
def leaf(k):
    k.box((0,-.61,114.56),(101.65,4.26,221.12),'Oak',.46)
    for side in (-1,1):
        for z,h in [(41,56),(105,50),(177,75)]:
            x=side*21.66
            for depth,wid,trim,b in [(-2.81,38,0,'Lacquer'),(-3.14,36.72,1.1,'Oak'),(-3.44,33,4.7,'Lacquer'),(-3.71,32.43,5.35,'Oak')]:
                k.box((x,depth,z),(wid,.54,h-trim),b,.59)
        k.box((side*46.7,-2.55,115),(8.1,.55,220),'Oak',.48)
    k.box((-47.45,-2.845,101.2),(5.3,.17,20.2),'Brass',2.42,8)
    for z in (93.6,109.65):
        k.rod((-47.45,-2.91,z),(-47.45,-3.01,z),.51,'Iron',16)
        k.box((-47.45,-3.015,z),(.69,.04,.07),'Brass',.01)
    for z in (22,109,201):
        k.rod((50.2,-1.95,z),(50.2,-1.95,z+10.2),.58,'Iron')
def frame(k):
    for x in (-59.7,59.7):
        k.box((x,0,115.3),(16.36,17.9,232.5),'Oak',.43)
        for dx in (-4.9,0,4.9):k.rod((x+dx,-8.76,1),(x+dx,-8.76,229),.81,'Lacquer')
    k.box((0,0,231.6),(136,18,11.8),'Oak',.47)
    k.box((0,-9,235.8),(135.92,1.45,2.05),'Lacquer')
def fittings(k,n):
    # Dress the matched grip section without touching fingers or cradle supports.
    if 'Receiver' in n or 'DeskPhone' in n:
        for s in (-1,1):
            x=s*10.37
            axis=Vector((-s*.225,0,.974))
            pt=Vector((x,5.5,6.26))
            for z,r,m in [(.39,3.534,'Lacquer'),(1.76,3.502,'Bakelite'),(1.94,3.482,'Brass')]:
                k.tube([pt+axis*z+Vector((r*.974*cos(t),r*sin(t),r*.225*s*cos(t))) for t in
                        [(0 if s==1 else pi)+j*.07 for j in range(-19,20)]],.062,m,7)
            for i in range(33):
                t=2*pi*i/33
                if s*cos(t)<.16:continue
                q=pt+Vector((3.481*.974*cos(t),3.481*sin(t),3.481*.225*s*cos(t)))
                k.rod(q+axis*.57,q+axis*1.51,.072,'Bakelite',6)
    if 'Cradle' in n or 'DeskPhone' in n:
        k.box((0,-9.06,2.19),(16.6,.48,.61),'Brass')
        k.box((0,-9.29,3.71),(11.4,.44,1.66),'Iron')
        for i in range(14):k.box((-.42*13+.84*i,-9.532,3.68),(.38,.076,1.03),'Shadow',.037)
        for x in (-10.25,10.25):
            for y in (-6.8,6.8):k.rod((x,y,0),(x,y,.63),1.33,'Shadow')
def header(k):
    for s in (-1,1):
        for x in range(15,220,44):
            k.rod((x*s,-6.68,164),(x*s,-6.68,256),.74,'Brass')
            for d in range(-3,4):
                off=x*s+5*d
                k.rod((off,-7.1,167),(off,-7.1,254),.117,'Iron',6)
def window(k,n):
    # Blind pull with wooden bob on the lever side.
    x1,_,z1=window.extent
    x=x1*.67
    k.tube([(x,-6,z1-12),(x-.72,-6.32,z1-56),(x-.41,-6.68,z1-91)],.14,'Milk',7)
    k.turn(x-.41,-6.68,[(.84,z1-94),(1.13,z1-93.1),(.7,z1-91.6),(.36,z1-91)],'Oak',14)
def canopy(k,n,o):
    # Work from connected window panes instead of extrapolating from reference pictures.
    m=k.m
    ids={i for i,slot in enumerate(canopy.slots) if 'Pane' in slot}
    if not ids:return
    panes={f for f in m.faces if f.material_index in ids}
    lights=set()
    while panes:
        f=panes.pop()
        fs=[f]
        for a in fs:
            for e in a.edges:
                for q in e.link_faces:
                    if q in panes:fs.append(q);panes.remove(q)
        ps=[v.co for f in fs for v in f.verts]
        a,c=[[fn(q[i] for q in ps)*100 for i in range(3)] for fn in (min,max)]
        w,h=c[0]-a[0],c[2]-a[2]
        if w<37 or h<48 or c[1]-a[1]>12:continue
        x=(a[0]+c[0])/2
        y=-c[1]
        z=c[2]
        lights.add((round(x,1),round(z,1),round(w,1),round(h,1),round(y,1)))
    # Eight glass lites per window. Group adjacent lites before building the surround.
    anchors=[]
    while lights:
        group=[min(lights)]
        lights.remove(group[0])
        for x,z,w,h,y in group:
            for lit in sorted(lights):
                dx,dz=abs(lit[0]-x),abs(lit[1]-z)
                if abs(lit[4]-y)<3 and dx<w+5 and dz<h+5:
                    group.append(lit)
                    lights.remove(lit)
        if len(group)!=8:continue
        x=sum(v[0] for v in group)/8
        z=max(v[1] for v in group)
        w=2*w+.4
        h=4*h+.9
        anchors.append((x,z))
        for s in (-1,1):
            k.box((x+(w*.5+3.5)*s,y-9,z-h*.5),(5.8,16,h+12),'Limestone',.32,1)
        k.box((x,y-11,z+9),(w+31,22,10.8),'Limestone',.67,1)
        k.box((x,y-14,z+15.44),(w+37,23,3.5),'Limestone',.45,1)
        k.box((x,y-21,z+7),(13.5,5.5,21),'Limestone',1,1)
        k.box((x,y-9,z-h-5),(w+24,26,6.1),'Limestone',.5,1)
        if len(anchors)%5==2:
            k.box((x,y-13,z-h*.63),(w+9,5.1,12),'Oak',.14,1)
    print('ARCH',n,len(anchors),flush=True)

def assemble(o,n,r,make):
    key=n.removeprefix('SM_CH_PR01_')
    builders={'RoundTable':table,'SpindleChair':chair,'CoffeeCup':cup,'DutyDesk':desk,'BankLamp':lamp,
              'SM_FP11_Knob':knob,'SM_FP11_Leaf':leaf,'SM_FP11_Frame':frame}
    new=key in builders or n.endswith('WindowView') or n.endswith('H_FrontDoor')
    k=Kit(o,make,new)
    if key in builders:builders[key](k)
    elif n.endswith('H_FrontDoor'):frame(k);leaf(k);knob(k)
    elif n.endswith('WindowView'):exterior(k,n,r['box'])
    elif n.endswith(('DeskPhone','Receiver','Cradle')):fittings(k,n)
    elif n.endswith('P_Transom'):header(k)
    elif n.endswith('Window'):
        window.extent=r['box'][1]
        window(k,n)
    elif n.startswith('SM_CH06_') and any(t in n for t in ['Ward','Pavilion','Central']):
        tokens=json.loads((Path(sys.argv[sys.argv.index('--')+1])/'Census.json').read_bytes())
        canopy.slots=tokens['items'][r['original']]['instances'][0]['mats']
        canopy(k,n,o)
    else:k.m.free();return {}
    nParts=k.finish()
    return dict(fresh=new,method='Profile from dimensions' if new else 'Fitted detail and reprofiling',parts=nParts)
