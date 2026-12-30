"""Metric, per-host fittings at the measured local origins. Run in Blender with -- WORK NEW_FOLDER."""
from pathlib import Path
import sys,math,random,json,hashlib,shutil
from math import sin,cos,pi,radians,exp
import bpy as b,bmesh,numpy as np
from mathutils import Vector as V,Matrix
sys.dont_write_bytecode=True
src=Path(__file__).resolve().parent
classic=src.parent/'Art14'
sys.path.insert(0,str(classic/'Scripts'))
sys.path.insert(0,str(src))
import Kitchen
from Craft import Parts
from Furnish import W,G,M,C,A,L,surfaces,oak,dark,green,blue,red,rust,cream,milk,paper,brass,chrome,black
work,target,*options=sys.argv[sys.argv.index('--')+1:]
work,target=Path(work),Path(target)
measure=json.loads((work/'CloseMeasurements.json').read_bytes())
target.mkdir(exist_ok=False)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
hosts={'Range':'SM_CH_PR02_H_Range','ColdStore':'SM_CH_PR02_H_Fridge','TapSet':'SM_CH_PR02_H_Sink',
       'WaterStation':'SM_CH_PR02_P_Cooler','ReceiverBank':'SM_CH_PR02_P_Dispatch','Carriage':'SM_CH_PR02_P_Typewriter',
       'PressedNickel':'SM_Arrival_Falling_Nickel_Detail','ShutterBrass':'SM_Opening_Shutter_Patina','PrivacyScreen':'SM_Arrival_Screen_Cloth_Detail'}
lead=(.068,.086,.089)
frost=(.54,.68,.65)
bone=(.766,.753,.588)
maroon=(.265,.045,.022)
slate=(.105,.156,.154)
rubber=(.028,.026,.025)
nickel=(.524,.565,.513)
def tint(a,f):return tuple(min(.995,v*f) for v in a)
class Tool(Parts):
    # Geometry functions operate in UE centimetres. Reflect Y and winding exactly once.
    def cell(self,p,f,surface,tone=1):
        super().cell([(x,-y,z) for x,y,z in p],[tuple(reversed(poly)) for poly in f],surface,tone)
    def edge(self,x,y,z,w,d,r,steps=4):
        corners=[(1,1),(-1,1),(-1,-1),(1,-1)]
        return [(x+(w/2-r)*sx+r*cos((i+j/steps)*pi/2),y+(d/2-r)*sy+r*sin((i+j/steps)*pi/2),z)
                for i,(sx,sy) in enumerate(corners) for j in range(steps+1)]
    def layers(self,rows,t,c,cap=True,reverse=False):
        N=len(rows[0])
        f=[]
        for i in range(len(rows)-1):
            for j in range(N):
                v=i*N+j
                w=i*N+(j+1)%N
                f.append((v,w,w+N,v+N))
        if cap:f.extend([tuple(reversed(range(N))),tuple(range(N*(len(rows)-1),N*len(rows)))])
        if reverse:f=[tuple(reversed(q)) for q in f]
        self.cell([p for row in rows for p in row],f,t,c)
    def panel(self,p,d,t,c,r=.4,roll=.08,front=False):
        x,y,z=p
        w,h,th=(d[0],d[2],d[1]) if front else d
        r=min(r,min(w,h)*.48)
        roll=min(roll,r*.72,th*.4)
        rings=[]
        for zz,bias in ((-th/2,roll),(-th/2+roll,0),(th/2-roll,0),(th/2,roll)):
            row=self.edge(0,0,zz,w-2*bias,h-2*bias,r-bias,6 if self.hero else 3)
            rings.append([(x+a,y-v,z+q) if front else (x+a,y+q,z+v) for a,q,v in row])
        self.layers(rings,t,c)
    def rose(self,x,y,z,r,depth,t,c,direction=-1,n=20):
        self.rod((x,y,z),(x,y+direction*depth,z),r,t,c,n)
    def screw(self,x,y,z,r=.32,direction=-1):
        self.rose(x,y,z,r,.15,M,nickel,direction,12)
        self.box((x,y+.16*direction,z),(r*1.39,.054,r*.24),L,black)
    def bead(self,x,y,z,r,th,t,c,n=24):
        self.rim(x,y,z,r,th,t,n=n,c=c)
    def wavewire(self,path,r,t,c,sides=8):
        rings=[]
        for j,p in enumerate(path):
            norm=(V(path[min(j+1,len(path)-1)])-V(path[max(j-1,0)])).normalized()
            side=norm.cross(V((0.,0.,1.))).normalized()
            if side.length<.1:side=norm.cross(V((1.,0.,0.))).normalized()
            up=norm.cross(side).normalized()
            rings.append([V(p)+r*(side*cos(2*pi*k/sides)+up*sin(2*pi*k/sides)) for k in range(sides)])
        self.layers(rings,t,c)
    def turn(self,x,y,rz,t,c,count=32):
        if self.hero:count*=2
        self.layers([[(x+r*cos(2*pi*j/count),y+r*sin(2*pi*j/count),z) for j in range(count)] for r,z in rz],t,c)
    def Range(self):
        # The existing straight handle sits inside this rolled jacket.
        R=self.rod
        R((-34.8,-44,64),(34.8,-44,64),1.54,M,chrome,26)
        R((-26.2,-44,64),(26.2,-44,64),1.63,L,lead,28)
        for sign in (-1,1):
            x=sign*34
            self.panel((x,-40.3,64),(6,1.1,5.4),M,nickel,1,.2,True)
            self.rose(x,-40.2,64,1.44,3.87,M,chrome)
            R((sign*26,-44,64),(sign*27.5,-44,64),1.72,M,brass,20)
            for z in (17,25,46):
                self.panel((sign*36,-40.29,z),(1.25,.71,5.5),M,lead,.31,.12,True)
            for yy in (18,58):
                self.screw(sign*35.4,-40.06,yy)
        self.panel((0,-39.35,8),(82,4.7,6.2),L,lead,1.8,.44,True)
        for i in range(-8,9):
            self.panel((4.15*i,-41.84,8),(2.3,.4,3.6),M,black,.67,.14,True)
        for x,ang in zip((-29,-10,10,29),(6,-12,0,9)):
            self.rose(x,-37.41,75,5.2,1.2,M,nickel)
            self.rose(x,-40.9,75,3.78,.39,L,lead)
            for j in range(11):
                a=radians(j*24-120)
                self.rose(x+6.03*sin(a),-37.49,75+6.03*cos(a),.26 if j in (0,5,10) else .132,.18,G,maroon if j==10 else dark,n=8)
            self.rod((x,-41.32,75),(x+sin(radians(ang))*3,-41.32,75+cos(radians(ang))*3),.215,G,cream)
            self.rose(x,-41.27,75,1.14,.12,M,nickel)
        self.panel((0,-30.68,204),(79,1.4,4.75),M,nickel,.89,.18,True)
        for ix in range(22):
            self.box((-32+ix*2.42,-31.51,203.85),(.98,.47,2.31),L,lead)
        for x in (26,30.5,35):self.rose(x,-31.15,204,1.34,1.15,G,maroon if x==35 else bone)
        for sign in (-1,1):
            for x in (63.6,100.4):
                self.panel((sign*x,-6.54,196),(33.8,.63,81),W,(.128,.174,.114),1.4,.15,True)
                self.panel((sign*x,-6.91,196),(30.8,.39,78.4),W,(.193,.246,.168),.93,.11,True)
                for z in (164,226):self.panel((sign*(x+(-16.3 if x<80 else 16.3)),-7.38,z),(1.35,1.21,6.1),M,brass,.35,.11,True)
                xx=sign*x
                for dx in (-5,5):self.rose(xx+dx,-6.94,196,1.48,2.84,M,brass)
                R((xx-5.9,-9.75,196),(xx+5.9,-9.75,196),1.01,M,brass,18)
        self.points=[(Kitchen.cabinet(x*100)/100,y,z) for x,y,z in self.points]
    def ColdStore(self):
        Kitchen.cold(self)
    def TapSet(self):
        Kitchen.sink(self)
    def WaterStation(self):
        # Side columns and a real recess leave room for the spouts and the catch pan.
        panel=self.panel
        R=self.rod
        enamel=(.634,.668,.555)
        sea=(.104,.255,.215)
        panel((0,0,3.2),(48.5,45.5,6.4),L,lead,4.8,.68)
        panel((0,0,29.5),(52,49,50.2),G,enamel,4.2,.96)
        panel((0,0,54.65),(52,49,1.76),M,nickel,4,.42)
        panel((0,-7.4,72),(52,34.2,33.8),G,enamel,4,.75)
        for sign in (-1,1):
            panel((sign*21.78,15.14,72),(8.39,18.58,33.8),G,enamel,2.13,.45)
        panel((0,0,94.4),(52,49,13.8),G,enamel,4.3,1.2)
        panel((0,0,100.84),(52,49,2.1),M,chrome,4.3,.52)
        panel((0,10.1,72),(36.7,2,32.9),M,slate,1.83,.33,True)
        panel((0,11.38,70.96),(32,.79,29.8),G,(.206,.35,.334),1.5,.2,True)
        for x in (-8,8):
            self.rose(x,11,80.5,3,2.4,M,chrome,1)
            self.rose(x,12.8,80.5,1.8,6.41,M,chrome,1)
            self.turn(x,18.28,[(1.54,75.5),(1.74,76.4),(1.73,79),(2.03,80),(2.02,82.3),(1.41,83)],M,chrome)
            self.turn(x,18.28,[(1.01,75.28),(1.01,75.63)],L,black)
            panel((x,18.98,84.18),(4.74,7,2.83),G,blue if x<0 else maroon,1.36,.56)
            panel((x,22.27,84.16),(2.28,.49,.49),G,cream,.18,.08,True)
        panel((0,17.51,56.8),(36.9,14,3.1),M,nickel,1.2,.41)
        panel((0,17.7,58.31),(33.6,11.93,.56),L,black,1.8,.16)
        for i in range(-9,10):
            self.box((i*1.67,17.85,58.59),(.67,11.48,.45),M,chrome)
        for sign in (-1,1):
            self.box((0,17.7+5.53*sign,58.86),(33.74,.82,.46),M,chrome)
        panel((0,24.39,94.3),(25,.91,6.81),M,brass,.91,.24,True)
        panel((0,24.99,94.3),(23,.48,5.44),G,sea,.94,.14,True)
        for s in (-1,1):
            for j in (-1,0,1):self.box((s*7.2,25.37,94.3+j*.99),(6-abs(j)*1.9,.3,.4),M,cream)
            self.screw(s*11.91,24.87,94.3,direction=1)
        self.rose(0,25.1,94.3,2.8,.46,M,brass,1)
        self.rose(0,25.55,94.3,1.97,.17,G,bone,1)
        self.box((0,24.54,28),(42,.74,34),G,tint(enamel,.84))
        for j in range(10):
            panel((0,25,16+j*2.48),(35.4,.41,1.34),L,lead,.57,.11,True)
            self.box((0,25.36,16.55+j*2.48),(35.46,.63,.57),M,nickel)
        for s in (-1,1):
            for z in (13.,43.):self.screw(s*19.3,24.95,z,direction=1)
            for j in range(5):self.box((s*26,5.7,19+j*2.61),(.37,22,1.4),L,slate)
        self.turn(0,0,[(13,101.35),(13,102.95),(11,103.85)],L,lead)
        self.turn(0,0,[(8.9,102.6),(9.81,105.6),(14.9,108.82),(16.2,110.46),(16.86,112.4),(16.93,146.05),(16.4,148),(14.4,149.68),(12.85,149.95)],G,(.182,.427,.428),56)
        for z in (112,116.6,123,139,145.71):
            self.bead(0,0,z,16.98,.71,G,(.291,.48,.479),56)
        self.turn(0,0,[(17,126),(17.05,134.4)],C,paper,50)
        for z in (126.65,133.8):self.bead(0,0,z,17.08,.23,G,sea,51)
        for j in range(-1,2):
            self.rose(4.4*j,16.02,130,1.61,.99,G,sea if j!=0 else blue,1)
    def ReceiverBank(self):
        for index,x in enumerate((-69,0,69)):
            for s in (-1,1):
                self.panel((x,-26.47,115+6.44*s),(51,1.41,.92),M,chrome,.34,.18,True)
                self.box((x+s*25.05,-26.61,115),(.98,1.3,12.67),M,chrome)
                for z in (89,123):self.screw(x+27.42*s,-25.58,z,.54)
                for z in (92,106):
                    self.rose(x+s*25.66,-25.54,z,1.29,1.4,M,nickel)
                    self.rose(x+s*25.66,-26.7,z,.91,.51,G,maroon if s==1 else green)
            self.box((x+(-12,4,17)[index],-27.39,115),(.41,.34,10.9),G,red)
            for i in range(31):
                self.box((x-22.5+1.5*i,-27.03,110.7),(.16,.32,1.23 if i%5==0 else .68),G,cream)
            for j in (-18,-6,6,18):
                self.rose(x+j,-31.21,98,3.3,.38,M,lead)
                self.rose(x+j,-31.56,98,2.41,.33,L,black)
                alpha=.183*j+index*.67
                self.rod((x+j+cos(alpha),-31.96,98+sin(alpha)),(x+j+2.89*cos(alpha),-31.96,98+2.89*sin(alpha)),.19,G,bone)
                for h in range(12):
                    t=h*pi/6
                    self.rose(x+j+3.8*cos(t),-30.88,98+3.8*sin(t),.25,.37,M,nickel,n=6)
            for j in (-15,-5,5,15):
                for i in range(3):self.box((x+j,-25.65,87.65+1.15*i),(7,.47,.54),L,rubber)
            for j in range(9):
                self.box((x+j*4.3-17.2,-1,127.56),(2,22,.52),L,lead)
        # A coiled microphone lead stays over the worktop.
        path=[]
        for i in range(121):
            a=pi*i/6
            path.append((91-23*i/120,-31+1.41*sin(a),85.82+1.39*cos(a)))
        self.wavewire(path,.33,L,black,6)
        self.rod(path[0],(91,-31,85.8),.42,L,black)
        self.rod((91,-31,85.8),(94.8,-26,93),.36,L,black)
        self.panel((63,-30,87.3),(15,9,5.5),L,lead,2,.7)
        for j in range(4):self.box((63,-32.48+j*1.46,90.15),(9,.46,.41),M,nickel)
    def Carriage(self):
        for s in (-1,1):
            for i in range(3):
                a=s*(27.45+1.21*i)
                self.rod((a,15,21),(a+s*.51,15,21),4.58,M,nickel,25)
            self.rod((s*25,15,21),(s*25,10,26),.59,M,chrome)
        self.rod((-25,10,26),(-33,1,25),.71,M,nickel)
        self.rod((-33,1,25),(-33,-6,25),1.2,L,rubber)
        self.rod((-25,10,26),(25,10,26),.53,M,chrome,14)
        for i in (-17,-9,9,17):
            self.rod((i-1.97,10,26),(i+1.97,10,26),1.56,L,lead,18)
        for p,d,count in measure[hosts['Carriage']]['parts']:
            if p[1]<-5 and 2.8<d[0]<3.4 and 2.4<d[2]<2.7:
                self.bead(p[0],p[1],p[2]+1.1,1.56,.117,M,chrome,16)
                self.rod((p[0],p[1]+.38,7.74),(p[0],p[1],p[2]-.92),.58,M,nickel,10)
        for x in (-7,7):self.rod((x,-21,7.89),(x,-21,9.35),.64,M,nickel,10)
        for i in range(2):
            self.rod((0,3,20.61) if i==0 else (0,3,20.71),(0,3,20.71+i*.14),5.1-2.6*i,M,nickel if i==0 else lead,28)
    def PressedNickel(self):
        # Rim dimensions are set by the original 45 x 29 cm clear area.
        # The untouched upper rail contains the contact at local (4,14.8,2.58).
        seg=13 if self.hero else 8
        def ring(w,h,r,z):return self.edge(0,0,z,w,h,r,seg)
        floor=ring(39.5,23.5,2.75,-1.045)
        self.cell(floor,[tuple(range(len(floor)))],G,(.398,.431,.382))
        profile=[(39.5,23.5,2.75,-1.045),(40,24,3,-.969),(40.33,24.33,3.16,-.82),
            (40.86,24.86,3.4,-.8),(41.2,25.2,3.6,-.96),(41.88,25.88,3.61,-.96),
            (42.62,26.62,3.43,-.77),(43.4,27.4,3.15,-.29),(43.91,27.91,2.9,.36),
            (44.21,28.21,2.62,1.81),(44.48,28.48,2.51,2.21),(44.92,28.86,2.3,2.377)]
        colors=[nickel,chrome,bone,slate,lead,nickel,chrome,chrome,slate,nickel,milk]
        for i,(lo,hi) in enumerate(zip(profile,profile[1:])):
            self.layers([ring(*lo),ring(*hi)],G if i in (2,6,7,8) else M,colors[i],False,True)
        # Small-radius return to the original lip. Nothing projects through the hand.
        self.layers([ring(*profile[-1]),ring(44.985,28.975,.38,2.378)],M,nickel,False,True)
        # Depressed tool channels and polished scuffs in the bottom sheet.
        for j in range(-2,3):
            y=j*4.06
            self.layers([self.edge(0,y,z,wide,h,r,seg) for wide,h,r,z in
                [(32.4,1.61,.76,-1.043),(32.22,1.44,.69,-.998),(31.67,1.23,.57,-.957),
                 (31.12,.85,.39,-.932),(30.4,.55,.25,-.923)]],M,chrome,False)
            top=self.edge(0,y,-.923,30.4,.55,.25,seg)
            self.cell(top,[tuple(range(len(top)))],G,(.51,.555,.494))
        rng=random.Random(634)
        for j in range(34):
            x=rng.uniform(-14,14)
            y=rng.choice((-10,-6,-2,2,6,10))+rng.uniform(-.66,.66)
            self.box((x,y,-1.032),(rng.uniform(.4,4.8),rng.uniform(.021,.042),.033),
                M,nickel if j%3 else slate,rng.uniform(-12,12))
        for x,y,r in [(-17.72,9.24,.48),(-17.08,9.01,.21),(17.59,-9.52,.69),(18.2,-8.65,.25)]:
            self.bead(x,y,-1.037,r,.031,G,(.32,.281,.18),18)
    def ShutterBrass(self):
        for s in (-1,1):
            # Recessed panel borders and a riveted plate stop inside the existing handle.
            for x in (-46,46):
                for z in (-72,-18):
                    for u in (-1,1):
                        self.box((x+u*36.35,s*5.13,z),(1.23,.87,38.76),W,(.16,.088,.049))
                        self.box((x,s*5.13,z+u*18.81),(71.57,.87,1.17),W,(.16,.088,.049))
                for u in (-1,1):
                    self.box((x+u*41.15,s*5.25,50),(2.18,.79,74),M,nickel)
                    self.box((x,s*5.25,50+36.3*u),(83,.81,1.79),M,lead)
            self.panel((-83,s*5.11,-10),(9.7,1.21,38.5),M,(.464,.329,.185),1.38,.31,True)
            for x in (-86,-80):
                for z in (-26,6):self.screw(x,5.72*s,z,.47,s)
            self.rose(-83,s*5.51,-17,2.19,.74,M,brass,s)
            self.rose(-83,s*6.23,-17,.86,.22,L,lead,s)
            self.box((-83,s*6.46,-18),(.65,.21,1.65),L,black)
            self.panel((0,s*3.18,-101),(183,.92,11.2),M,(.29,.259,.207),.85,.18,True)
            for x in range(-85,90,17):self.screw(x,3.72*s,-100.6,.48,s)
            self.panel((0,s*3.12,98),(51,1.31,11),M,brass,1.3,.27,True)
            self.panel((0,s*3.82,98),(46,1.1,8),G,(.042,.125,.114),.84,.2,True)
            for j in (-1,1):
                self.box((j*13.4,4.47*s,98),(13.8,.37,.52),G,bone)
                self.screw(j*24.47,3.84*s,98,.49,s)
            self.box((0,4.61*s,98),(7,.57,2.37),G,bone)
            self.box((0,4.67*s,98),(2.37,.57,7),G,bone)
    def PrivacyScreen(self):
        # Continuous cloth, pinned header, narrow seams, bias cut, weighted hem.
        ny,nz=(384,83) if self.hero else (192,39)
        def drape(u,v,side):
            p=u*2*pi*12
            phase=p+.46*sin(11.3*u+1.8*v)+.218*sin(37*u+5*v)*(1-v)
            a=(5.25+.95*sin(21*u+v))*(.86+.14*v)
            x=a*sin(phase)+1.31*(1-v)*sin(25*u-5*v)+.41*sin(2*phase+v*6)
            y=(u-.5)*(359-2.2*v)+.71*sin(17*u+v*5)
            z=-117.6+235*v+(1-v)*1.21*sin(35*u)+.51*cos(phase)-1.1*(sin(12*pi*u)**2)*v
            return x+side*.116,y,z
        points=[drape(i/ny,j/nz,sign) for sign in (1,-1) for i in range(ny+1) for j in range(nz+1)]
        faces=[];colors=[]
        step=nz+1
        T=(ny+1)*step
        def quad(f,c):
            faces.append(f)
            colors.append(c)
        for i in range(ny):
            u=(i+.5)/ny
            for j in range(nz):
                v=(j+.5)/nz
                a=i*step+j
                f=(a,a+step,a+step+1,a+1)
                weight=.82+.07*sin(27*u+v)+.046*sin(u*81)
                damp=exp(-v*13)*(.45+.3*sin(31*u+.3)+.25*sin(109*u+1.4))
                tone=tuple(max(.02,t*weight-damp*e) for t,e in zip((.619,.689,.556),(.14,.23,.27)))
                if .837<v<.864 or .109<v<.137:tone=tint((.263,.431,.372),weight)
                if j==0 or j==nz-1:tone=tint((.339,.403,.314),weight)
                quad(f,tone)
                quad(tuple(index+T for index in reversed(f)),tone)
        # Closed perimeter, outside faces use matching oppositely wound edges.
        for i in range(ny):
            a=i*step
            quad((a,a+T,a+step+T,a+step),green)
            a+=nz
            quad((a,a+step,a+step+T,a+T),green)
        for j in range(nz):
            a=j
            quad((a,a+1,a+1+T,a+T),green)
            a=ny*step+j
            quad((a,a+T,a+1+T,a+1),green)
        start=len(self.tags)
        self.cell(points,faces,C,milk)
        self.tags[start:]=[(C,c) for c in colors]
        for v in (.035,.965):
            for s in (-1,1):
                self.wavewire([(x+s*.043,y,z) for x,y,z in (drape(i/ny,v,s) for i in range(ny+1))],.098,C,cream,5)
        for j in range(13):
            u=.003+j*.994/12
            x,y,z=drape(u,.994,1)
            self.rod((x-.43,y,z-1.89),(x+.43,y,z-1.89),1.33,M,brass,16)
            self.rod((x,y,z-1.31),(0,y,124.11),.29,M,chrome,10)
            self.rod((0,y-1.34,124.57),(0,y+1.34,124.57),1.31,M,nickel,14)

def stats(m):
    m.calc_loop_triangles()
    tri=np.array([list(t.vertices) for t in m.loop_triangles])
    xyz=np.array([tuple(v.co) for v in m.vertices])
    a,d,c=xyz[tri].transpose(1,0,2)
    area=np.linalg.norm(np.cross(d-a,c-a),axis=1)
    assert area.min()>1.e-13,(m.name,area.min())
    uv=np.array([tuple(t.uv) for t in m.uv_layers.active.data])
    x,y,z=uv[np.array([list(t.loops) for t in m.loop_triangles])].transpose(1,0,2)
    u,v=y-x,z-x
    assert np.isfinite(uv).all() and abs(u[:,0]*v[:,1]-u[:,1]*v[:,0]).min()>1.e-14,m.name
    ue=xyz*[100,-100,100]
    return dict(tris=len(tri),uv=len(m.uv_layers),verts=len(xyz),box=[ue.min(0).tolist(),ue.max(0).tolist()])
def triangulate(m):
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.normal_update()
    assert all(f.calc_area()>1e-13 for f in bm.faces),m.name
    bm.to_mesh(m)
    bm.free()
    m.update()
    # Map corner returns with singular UVs to short independent strips.
    t=m.uv_layers.active.data
    uv=np.array([tuple(v.uv) for v in t]).reshape(-1,3,2)
    a,c,d=uv.transpose(1,0,2)
    p,q=c-a,d-a
    indices=np.flatnonzero(abs(p[:,0]*q[:,1]-p[:,1]*q[:,0])<1.e-7)
    for j in indices:
        uv[j]=uv[j].mean(0)+np.asarray([[-.0008,-.0008],[.0008,-.0008],[0,.0008]])
    t.foreach_set('uv',uv.astype('f').ravel())
    m.update()
def dimensions(kind,stats):
    lo,hi=map(np.array,stats['box'])
    assert np.isfinite(lo).all() and (hi>lo).all()
    if kind=='Range':assert -96.01<=lo[0]<=-95.99 and hi[0]<=120.01
    if kind=='ColdStore':assert lo[1]>-45 and hi[1]<=43.1 and lo[0]>-53 and hi[0]<=47.01,(lo,hi)
    if kind=='TapSet':assert abs(lo[0]+169)<.1 and abs(hi[0]-169)<.1
    if kind=='PressedNickel':
        assert (lo>[-22.51,-14.5,-1.125]).all() and (hi<[22.51,14.5,2.45]).all()
    if kind=='ShutterBrass':
        assert (abs(np.array([lo,hi]))<[100.5,16.5,107.5]).all()
    if kind=='WaterStation':
        assert (lo>=[-26.5,-24.6,-.01]).all() and (hi<=[26.5,26,150.01]).all()
    if kind=='PrivacyScreen':
        assert max(abs(lo[0]),abs(hi[0]))<9.02 and lo[2]>-120.4 and hi[2]<127
def export(o,f):
    b.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    b.context.view_layer.objects.active=o
    b.context.view_layer.update()
    assert 'FINISHED' in b.ops.export_scene.fbx(filepath=str(f),use_selection=True,object_types={'MESH'},
        apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE',
        use_mesh_modifiers=False,bake_anim=False,colors_type='SRGB',path_mode='STRIP',embed_textures=False)
def pack(kind,tier):
    return 'SM_CH15_'+kind
rows={}
if options:
    reuse=Path(options[0])
    active=set(options[1:])
    assert active and active<=set(hosts)
    for name,item in json.loads((reuse/'Fittings.json').read_bytes()).items():
        if name.removeprefix('SM_CH15_') in active:continue
        assert item['hash']==measure[item['host']]['hash'] and item['sha']==sha(reuse/(name+'.fbx'))
        shutil.copyfile(reuse/(name+'.fbx'),target/(name+'.fbx'))
        rows[name]=item
for tier in ('Game','High'):
    b.ops.wm.read_factory_settings(use_empty=True)
    b.context.preferences.filepaths.save_version=0
    sc=b.context.scene
    sc.unit_settings.system='METRIC'
    sc.unit_settings.scale_length=1
    sc.render.engine='CYCLES'
    if options:
        b.ops.wm.open_mainfile(filepath=str(reuse/(tier+'.blend')),load_ui=False)
        sc=b.context.scene
        mats=b.data.materials
        for kind in active:b.data.objects.remove(b.data.objects[pack(kind,tier)],do_unlink=True)
    else:mats=surfaces(classic)
    if 'Granite' not in mats:surfaces(classic)
    for i,(kind,n) in enumerate(hosts.items()):
        if options and kind not in active:continue
        name=pack(kind,tier)
        source=measure[n]
        q=Tool(tier=='High')
        getattr(q,kind)()
        mesh=q.mesh([mats[m] for m in dict.fromkeys(t for t,_ in q.tags)])
        kitchen=kind in ('Range','ColdStore','TapSet')
        if kitchen:Kitchen.combine(kind,n,mesh)
        mesh.name=name+'_'+tier
        ob=b.data.objects.new(name,mesh)
        sc.collection.objects.link(ob)
        ob['UE host']=n
        ob['UE local cm']=json.dumps(source['instance']['world'])
        triangulate(mesh)
        row=rows.setdefault(name,dict(host=n,anchor=source['instance'],hash=source['hash'],
            slots=[mat.name for mat in mesh.materials],
            cover=kitchen or kind in ('WaterStation','PrivacyScreen'),follow=kind in ('ShutterBrass','PressedNickel')))
        stat=stats(mesh)
        dimensions(kind,stat)
        row[tier]=stat
        if tier=='Game':
            path=target/(name+'.fbx')
            export(ob,path)
            row['sha']=sha(path)
        print('ART15 fitted',name,tier,stat['tris'],flush=True)
        # A separated arrangement for inspection only. FBX pivots were exported at identity.
        ob.location=(3.8*(i%3-1),4*(i//3-1),-stat['box'][0][2]/100)
    b.ops.object.select_all(action='DESELECT')
    b.context.view_layer.objects.active=None
    assert 'FINISHED' in b.ops.wm.save_as_mainfile(filepath=str(target/(tier+'.blend')),compress=True)
    b.ops.wm.open_mainfile(filepath=str(target/(tier+'.blend')),load_ui=False)
    for name,r in rows.items():assert stats(b.data.objects[name].data)==r[tier]
b.ops.wm.read_factory_settings(use_empty=True)
for name,r in rows.items():
    if options and name.removeprefix('SM_CH15_') not in active:continue
    b.ops.import_scene.fbx(filepath=str(target/(name+'.fbx')),use_image_search=False)
    obj,=[o for o in b.context.selected_objects if o.type=='MESH']
    obj.data.transform(obj.matrix_world)
    obj.data.update()
    actual=stats(obj.data)
    assert actual['tris']==r['Game']['tris'] and abs(np.array(actual['box'])-np.array(r['Game']['box'])).max()<.003,name
    assert len(obj.data.color_attributes) and len(obj.material_slots)==len(r['slots'])
with (target/'Fittings.json').open('x') as f:json.dump(rows,f,indent=1)
print('ART15 FIT_OK',len(rows))
