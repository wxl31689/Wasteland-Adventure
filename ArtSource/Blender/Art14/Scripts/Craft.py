"""Centimetre workshop. Author in Blender-local axes. Keep joins inside original reveals."""
from math import pi, cos, sin, radians
from mathutils import Vector,Matrix
import bpy, bmesh, random, numpy as np
V=Vector

class Parts:
    def __init__(self,hero=False):
        self.hero=hero
        self.points,self.faces,self.tags=[],[],[]
    def cell(self,p,f,surface,tone=1):
        offset=len(self.points)
        self.points.extend(tuple(.01*v for v in q) for q in p)
        self.faces.extend(tuple(offset+j for j in face) for face in f)
        self.tags.extend([(surface,tone)]*len(f))
    def box(self,p,w,t,c=1,ang=0):
        u,v,z=[x/2 for x in w]
        a=Matrix.Rotation(radians(ang),3,'Z')
        self.cell([V(p)+a@V((x,y,h)) for h in (-z,z) for x,y in [(-u,-v),(u,-v),(u,v),(-u,v)]],
                  [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],t,c)
    def rod(self,a,b,r,t,c=1,n=8,r2=None):
        axis=V(b)-V(a)
        if axis.length<.0001:return
        m=axis.to_track_quat('Z','Y').to_matrix()
        if self.hero:n+=max(2,n//2)
        p=[V(o)+m@V((radius*cos(2*pi*i/n),radius*sin(2*pi*i/n),0)) for o,radius in ((a,r),(b,r if r2 is None else r2)) for i in range(n)]
        self.cell(p,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],t,c)
    def rim(self,x,y,z,r,wire,t,n=48,c=1):
        n=n*2 if self.hero else n
        k=8 if self.hero else 5
        vs=[]
        for i in range(n):
            a=i*2*pi/n
            for j in range(k):
                b=j*2*pi/k
                vs.append((x+cos(a)*(r+wire*cos(b)),y+sin(a)*(r+wire*cos(b)),z+wire*sin(b)))
        self.cell(vs,[(i*k+j,(i+1)%n*k+j,(i+1)%n*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)],t,c)
    def stud(self,x,y,z,r,t,shade=1):
        self.rod((x,y,z),(x,y-r*.37,z),r,t,shade,12,r*.89)
        self.rod((x-r*.56,y-r*.36,z-.16*r),(x+r*.56,y-r*.36,z+.16*r),.085*r,'iron' if t.islower() else 'Iron',.26,5)
    def mesh(self,slots,atlas=None):
        m=bpy.data.meshes.new('Joinery')
        m.from_pydata(self.points,[],self.faces)
        m.update()
        assert not m.validate()
        for mat in slots:m.materials.append(mat)
        norms=np.empty(3*len(m.polygons),'f')
        m.polygons.foreach_get('normal',norms)
        face=np.repeat(np.arange(len(m.polygons)),[len(q) for q in self.faces])
        normal=norms.reshape(-1,3)[face]
        ix=np.argmax(abs(normal),axis=1)
        vi=np.empty(len(m.loops),'i')
        m.loops.foreach_get('vertex_index',vi)
        x,y,z=np.asarray(self.points)[vi].T
        uv=np.stack((np.where(ix==0,y,x),np.where(ix==2,y,z)),axis=1)
        if atlas:
            # Keep each small fitting within a single atlas swatch, including bevels.
            tags=np.asarray([atlas[t] for t,c in self.tags])[face]
            x0,y0,w,h=tags.T
            uv=.5+.42*np.sin(uv*2.1)
            uv=np.stack(((x0+8+uv[:,0]*(w-16))/4096,1-(y0+8+uv[:,1]*(h-16))/4096),axis=1)
        else:
            names=[mat.name.removeprefix('M_CH06_').split('.')[0] for mat in slots]
            m.polygons.foreach_set('material_index',np.array([names.index(t) for t,c in self.tags],'i'))
            size={'Clay':3.6,'Cast':1.5,'Ashlar':2.4,'Iron':1.2,'Pane':1.8}
            uv/=np.array([size.get(t,.60) for t,c in self.tags])[face,None]
            color=m.color_attributes.new(name='Age',type='BYTE_COLOR',domain='CORNER')
            rgb=np.array([(*((c,c,c) if np.isscalar(c) else c),1.) for t,c in self.tags],'f')[face]
            color.data.foreach_set('color',rgb.ravel())
        m.uv_layers.new(name='Surface' if atlas else 'UVMap').data.foreach_set('uv',uv.astype('f').ravel())
        m.set_sharp_from_angle(angle=.88)
        m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),dtype=bool))
        return m
    def join(self,o,atlas=None):
        if not self.points:return
        m=self.mesh(list(o.data.materials),atlas)
        bm=bmesh.new()
        bm.from_mesh(o.data)
        bm.from_mesh(m)
        bm.to_mesh(o.data)
        bm.free()
        bpy.data.meshes.remove(m)
        o.data.update()

def interiors(code,q):
    B,R,T,S=q.box,q.rod,q.rim,q.stud
    rnd=random.Random(code)
    if code=='RoundTable':
        # Inlaid apron, rubbed brass rose studs and turned centre column.
        for h in (65.6,70.1):T(0,0,h,73,.15,'brass',112)
        for i in range(32):
            a=2*pi*i/32
            R((72.96*cos(a),72.96*sin(a),67.8),(73.24*cos(a),73.24*sin(a),67.8),.57,'brass',1,10,.35)
        for h,r in [(4.3,31.95),(28.45,12),(59.4,12)]:T(0,0,h,r,.21,'oak',72)
    elif code=='SpindleChair':
        for x in (-17,17):
            for y in (-17,17):
                T(x,y,33.6,2.36,.17,'oak',18)
                T(x,y,2,1.94,.095,'brass',18)
            S(x,-23,44.8,.64,'brass')
    elif code=='CoffeeCup':
        # Meniscus and a short crescent of espresso bubbles, all inside the vessel.
        T(0,0,8.132,3.83,.03,'jam',72)
        for i in range(28):
            a=rnd.uniform(.07,2.2)
            r=rnd.uniform(3.53,3.81)
            T(r*cos(a),r*sin(a),8.136,rnd.uniform(.023,.075),.009,'crust',9)
    elif code=='PlaceSetting':
        T(0,0,2.07,11.12,.038,'gold',84)
    elif code=='EighthCandle':
        for y in (-3.7,3.7):
            R((0,y-.031,.37),(0,y+.031,.37),.337,'wax',1,20)
    elif code=='CandleBox':
        for x in (-3.79,3.79):
            B((x,-1.93,1.173),(.09,5.78,.018),'gold')
    elif code=='SM_FP11_Leaf':
        for z in (17,95,112,210):
            B((0,3.06,z),(84,.52,1.11),'walnut')
        for s in (-1,1):
            B((s*42,3.08,56),(.95,.48,78),'walnut')
            B((s*42,3.08,161),(.95,.48,98),'walnut')
        for z in (92,110):
            R((-47.45,3.99,z),(-47.45,4.25,z),.41,'brass',1,12)
    elif code=='SM_FP11_Frame':
        for s in (-1,1):
            for x in (54,60):B((x*s,9,114),(.85,.55,224),'walnut')
            B((57*s,9,11),(9.8,1.5,18),'walnut')
    elif code=='DutyDesk':
        B((0,-52.45,82.4),(154.1,.18,.22),'brass')
        for side in (-1,1):
            x=side*55.5
            for z in (22,43.45,64.9):
                for w in (-5.57,5.57):S(x+w,-49.18,z+1.04,.26,'brass')
                for w in (-12,12):B((x+w,-48.88,z),(.14,.12,11.5),'walnut')
            for w in (-17.7,17.7):
                B((x+w,-46.65,4.9),(3,.6,7.1),'brass')
                for h in (2.3,7.4):S(x+w,-46.97,h,.35,'brass')
    elif code=='DeskPhone':
        for x in (-10.37,10.37):
            # Recessed acoustic grid over each mouthpiece, following the angled end cap.
            a=radians(-13 if x>0 else 13)
            Q=Matrix.Rotation(a,3,'Y')
            for rad,n in [(0,1),(1.06,8),(1.86,12)]:
                for i in range(n):
                    p=V((x,5.5,6.26))+Q@V((rad*cos(2*pi*i/n),rad*sin(2*pi*i/n),0))
                    R(p,p+Q@V((0,0,-.052)),.18,'iron',1,8)
    elif code=='DutyLedger':
        for i in range(6):
            for s in (-1,1):
                B((s*12,-18.19,.36+i*.18),(21.1,.035,.035),'pages' if i%2 else 'paper')
    elif code=='WritingPad':
        for i in range(65):
            for y in (-26.58,26.58):B((-38.4+i*1.2,y,1.2),(.81,.057,.033),'thread')
    elif code=='CaseFolders':
        for i in range(3):B((-12+i*10,-15.13,.62+i*.58),(6,.68,.075),'paper')
    elif code=='H_DiningLamp':
        for z,r in ((219.12,24.91),(232,10.15),(238.7,6.7)):T(0,0,z,r,.24,'brass',64)
        for i in range(12):
            u=i*pi/6
            R((6.68*cos(u),6.68*sin(u),231),(6.68*cos(u),6.68*sin(u),238.5),.29,'brass')
        for i in range(19):
            R((12,-1,230-i*1.32),(12,-1,229-i*1.32),.20,'brass',1,7,.145)
            R((12,-1,229-i*1.32),(12,-1,228.65-i*1.32),.09,'iron')
        R((12,-1,205),(12,-1,201),.52,'walnut',1,12,1.08)
    elif code=='H_Sofa':
        for x in (-88,0,88):
            for z in (40.5,42):
                R((x-34,-40.54,z),(x+34,-40.54,z),.23,'bind')
            for dx in (-43.6,43.6):R((x+dx,-32,41),(x+dx,13,41),.28,'bind')
    elif code in ('H_Sideboard','H_Sink'):
        for x in [-135.2,-67.6,0,67.6,135.2]:
            for s in (-1,1):
                S(x+s*5,-36.58,69.5,1.35,'brass')
                for z in (16,52):
                    B((x-30,-36.13,z),(2.5,.55,4),'brass')
                    S(x-30,-36.45,z+s*1.25,.34,'brass')
        B((0,-34.51,81.1),(335,.20,.44),'brass')
    elif code.endswith('Window') and code.startswith('H'):
        w,top={'H_KitchenWindow':(311,247),'H_LivingWindow':(224,253),'H_DiningWindow':(212,252)}[code]
        for side in (-1,1):
            x=side*(w*.5+12)
            R((x,-1,top+16),(x,-13,top+16),.95,'brass')
            R((x,-12.5,top+16),(x,-12.5,top+20),2.76,'walnut')
            for j in range(6):
                R((side*(w/2+6-j*11),-12,top+14),(side*(w/2+6-j*11),-13,top+6),.64,'curtain')
    elif code=='P_Transom':
        for side in (-1,1):
            x=side*157
            for i in range(-62,63,12):
                for z in (150,189):R((x+i,0,z-1.84),(x+i,0,z+1.84),1.54,'brass',1,10,1.14)
            for z in (93.4,139.5,191.1):B((x,-3.28,z),(146,.5,.52),'gold')
            for dx in (-75,75):
                for z in (93,147,192):S(x+dx,-4.52,z,.79,'brass')
        for dx in (-117,117):
            for z in (208,285,307):T(dx,0,z,2.05,.49,'brass',24)
        for x in (-134.8,134.8):
            for z in (211,281):S(x,-2.14,z,.78,'brass')
    elif code=='P_Filing':
        for j in range(4):
            z=28+43.5*j
            for sign in (-1,1):
                S(10.97*sign,-24.27,z+10,.49,'brass')
                S(5*sign,-23.44,z,1.62,'steel')
            for i in range(3):B((0,-23.36,z-9-i*2.38),(21,.21,.9),'iron')
            for i in range(7):B((-8+i*2.2,-24.47,z+9.25),(.95,.085,.27),'charcoal')
    elif code=='P_Dispatch':
        for x in (-69,0,69):
            for j in range(4):
                dx=x-18+j*12
                R((dx,-31.01,98),(dx,-31.27,98),3.54,'black',1,20)
                B((dx,-31.39,100.31),(.49,.25,1.74),'ivory')
            for sign in (-1,1):
                for z in (89,123):S(x+27*sign,-25.56,z,.79,'steel')
            for z in (105,106.5):B((x,-25.58,z),(42,.22,.5),'charcoal')
    elif code=='P_Bell':
        for z,r in ((1.4,9),(3.64,6.32),(5.25,6.94)):T(0,0,z,r,.17,'iron',44)
    elif code=='P_CounterFiles':
        for j in range(3):
            for i in range(5):
                B((0,-13.51,3.4+j*8+i*.44),(44.75,.23,.085),'linen',ang=j*3)
            for sign in (-1,1):S(sign*27,-17.05,5+j*8,.58,'brass')
    elif code=='P_ArchiveBox':
        for x in (-23,23):
            B((x,-20.51,13),(3,.3,25),'leather')
            for z in (3,23):S(x,-20.75,z,.49,'brass')
    elif code=='P_Clock':
        for i in range(60):
            t=pi*i/30
            R((18.4*cos(t),-4.07,231+18.4*sin(t)),(18.4*cos(t),-4.36,231+18.4*sin(t)),.32 if i%5 else .56,'brass',1,8)

def treeline(q,obj,name):
    # Boughs outside the sash, ahead of the old painted landscape.
    r=random.Random(name)
    half=obj.bound_box[6][0]*100
    for side in (-1,1):
        x=side*(half-12)
        z=obj.bound_box[0][2]*100+8
        q.rod((x,13,z),(x-side*9,13,z+124),2.3,'walnut',1,9,.34)
        for j in range(19):
            h=z+35+4.6*j
            start=x-side*(h-z)*.073
            end=start-side*r.uniform(15,38)*(1-.032*j)
            q.rod((start,13,h),(end,13,h+9),.54,'walnut',1,6,.07)
            for i in range(7):
                t=.38+i*.1
                a=start+(end-start)*t
                top=h+9*t
                q.rod((a,13,top),(a-side*r.uniform(2,6),13,top+r.uniform(2,5)*(-1)**i),1.2,'olive',1,5,.08)
