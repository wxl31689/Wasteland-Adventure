"""Set dressing in centimetres. Interiors follow PR02 local +X right, +Y ahead.
Campus uses the approved architectural convention (-X,Y,Z)."""
from Craft import Parts
from math import pi,cos,sin,exp
from mathutils import Vector
from pathlib import Path
import bpy as b,random
W,G,M,C,A,L='Walnut Glaze Steel Canvas Granite Leather'.split()
oak=(.37,.143,.054)
dark=(.068,.039,.024)
green=(.113,.259,.207)
blue=(.065,.14,.22)
red=(.49,.077,.045)
rust=(.23,.107,.058)
cream=(.873,.761,.54)
milk=(.87,.848,.74)
paper=(.79,.72,.57)
brass=(.69,.42,.172)
chrome=(.64,.69,.68)
black=(.035,.042,.046)
def surfaces(root):
    mats={}
    for name in (W,G,M,C,A,L):
        mat=mats[name]=b.data.materials.new(name)
        mat.use_nodes=True
        tree=mat.node_tree
        link=tree.links.new
        def node(n,x,y):
            obj=tree.nodes.new('ShaderNode'+n)
            obj.location=x,y
            return obj
        def image(t,y):
            src=node('TexImage',-960,y)
            src.image=b.data.images.load(str(root/'Textures'/f'T_CH14_{name}_{t}.png'))
            if t!='Color':src.image.colorspace_settings.name='Non-Color'
            src.image.pack()
            return src.outputs[0]
        bs=tree.nodes.get('Principled BSDF')
        bs.location=(150,280)
        tree.nodes.get('Material Output').location=(520,280)
        col=node('VertexColor',-600,560)
        col.layer_name='Age'
        mix=node('MixRGB',-300,330)
        mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=1
        link(col.outputs[0],mix.inputs[1])
        link(image('Color',370),mix.inputs[2])
        link(mix.outputs[0],bs.inputs['Base Color'])
        sep=node('SeparateColor',-450,20)
        link(image('ORM',10),sep.inputs[0])
        link(sep.outputs[1],bs.inputs['Roughness'])
        link(sep.outputs[2],bs.inputs['Metallic'])
        inv=node('VectorMath',-600,-340)
        inv.operation='MULTIPLY_ADD'
        inv.inputs[1].default_value=(1,-1,1)
        inv.inputs[2].default_value=(0,1,0)
        link(image('DX',-335),inv.inputs[0])
        norm=node('NormalMap',-310,-310)
        link(inv.outputs[0],norm.inputs[1])
        link(norm.outputs[0],bs.inputs['Normal'])
    return mats

class Shop(Parts):
    def cushion(self,x,y,z,w,d,h,tone,seed=0,cloth=C):
        # A welted cloth shell with gradual compression near the four seams.
        # z is the bottom of the compressed centre. No hidden duplicate caps.
        nx,ny=(24,32) if self.hero else (12,16)
        pts,faces=[],[]
        stride=nx+1
        total=(ny+1)*stride
        for side in (-1,1):
            for j in range(ny+1):
                v=2*j/ny-1
                for i in range(nx+1):
                    u=2*i/nx-1
                    bulge=max(0,(1-u**4)*(1-v**4))**.44
                    tuck=sin(17*v+seed+2*u)*exp(-8*(1-abs(u)))+sin(22*u+v)*exp(-9*(1-abs(v)))
                    X=.5*w*u*(1-.052*v**6)
                    Y=.5*d*v*(1-.064*u**6)
                    H=h*(.46+.023*tuck+side*(.045+.414*bulge))
                    if side>0:H+=h*bulge*(.045*sin(6*u+seed+2*v)-.112*exp(-6*(u*u+v*v)))
                    pts.append((x+X,y+Y,z+H))
                    if i and j:
                        k=len(pts)-1
                        q=(k-stride-1,k-stride,k,k-1)
                        faces.append(q if side>0 else q[::-1])
        border=list(range(nx))+[nx+j*stride for j in range(ny)]+[total-1-i for i in range(nx)]+[j*stride for j in range(ny,0,-1)]
        for u,v in zip(border,border[1:]+border[:1]):
            faces.append((u,v,v+total,u+total))
        self.cell(pts,faces,cloth,tone)
    def coverlet(self,x,y,z):
        # The top and hanging sides share a continuous hem. Unequal folds on the two sides.
        nx,ny=(80,38) if self.hero else (48,22)
        pts,faces=[],[]
        for i in range(nx+1):
            u=i/nx
            X=x-100+149*u
            for j in range(ny+1):
                v=2*j/ny-1
                a=abs(v)
                drop=max(0,(a-.64)/.36)
                wave=sin(35*u+v*2.2+x*.021)+.38*sin(94*u-4*v)
                Y=(1 if v>=0 else -1)*(45.4*min(a/.64,1)+3.7*sin(1.74*drop)+1.42*wave*drop)
                Z=64.2+.62*wave+.32*sin(10*v+u*9)-21*drop**1.52+drop*sin(17*u+v*6)
                pts.append((X,y+Y,z+Z))
        n=len(pts)
        pts.extend((a,b-(.65 if b>y else -.65)*max(0,min(1,(abs(b-y)-40)/4)),c-1.3) for a,b,c in pts[:n])
        for i in range(nx):
            for j in range(ny):
                p=i*(ny+1)+j
                face=(p,p+ny+1,p+ny+2,p+1)
                faces.extend([face,tuple(v+n for v in reversed(face))])
        edge=[i*(ny+1) for i in range(nx)]+[nx*(ny+1)+j for j in range(ny)]+[i*(ny+1)+ny for i in range(nx,0,-1)]+list(range(ny,0,-1))
        faces.extend((i,i+n,j+n,j) for i,j in zip(edge,edge[1:]+edge[:1]))
        first=len(self.tags)
        self.cell(pts,faces,C,(.213,.31,.277))
        for i in (nx-6,nx-4,nx-3):
            for j in range(ny):self.tags[first+2*(i*ny+j)]=(C,(.58,.61,.50))
    def iv_stand(self,x,y,z):
        self.can(x,y,z+10,1.42,114,M,chrome)
        self.can(x,y,z+118,.88,76,M,chrome)
        self.can(x,y,z+113,2,6,L,black)
        for i in range(5):
            a=2*pi*i/5
            X,Y=x+24*cos(a),y+24*sin(a)
            self.rod((x,y,z+12),(X,Y,z+6),1.55,M,chrome)
            self.rod((X-1.3,Y,z+3.3),(X+1.3,Y,z+3.3),3.3,L,black,12)
        self.rod((x-16,y,z+193),(x+16,y,z+193),.58,M,chrome)
        for s in (-1,1):
            for j in range(8):
                def tip(k):return (x+s*(16+3*sin(k*pi/6)),y,z+190+3*cos(k*pi/6))
                self.rod(tip(j),tip(j+1),.56,M,chrome)
    def rim(self,x,y,z,r,wire,t,c,n=48):
        super().rim(x,y,z,r,wire,t,n,c)
    def can(self,x,y,z,r,h,mat,tone,top=None,n=26):
        self.rod((x,y,z),(x,y,z+h),r,mat,tone,n,top)
    def bottle(self,x,y,z,r=2.5,h=14,tone=rust):
        c=self.can
        c(x,y,z,.91*r,h*.05,G,tone,r)
        c(x,y,z+h*.05,r,h*.61,G,tone)
        c(x,y,z+h*.66,r,h*.13,G,tone,r*.48)
        c(x,y,z+h*.79,r*.48,h*.14,G,tone)
        c(x,y,z+h*.91,r*.57,h*.09,M,chrome)
        c(x,y,z+h*.17,r+.025,h*.31,C,paper)
        c(x,y,z+h*.39,r+.057,h*.041,C,red)
        for j in range(2):c(x,y,z+h*(.24+.06*j),r+.045,.16,C,blue)
    def files(self,x,y,z,n=4,w=26):
        for j in range(n):
            a=(j%3-1)*3.4
            self.box((x,y,z+.66+j*1.36),(w,18,1.17),C,paper,a)
            self.box((x,y,z+1.27+j*1.36),(w+.6,18.4,.16),L,(green,red,cream,blue)[j%4],a)
            self.box((x+w*.22,y-9.3,z+1.26+j*1.36),(6,1.86,.14),C,paper,a)
    def pot(self,x,y,z,r=7,h=13):
        c=self.can
        c(x,y,z,r*.85,h*.17,G,green,r*.94)
        c(x,y,z+h*.17,r*.94,h*.72,G,green,r*1.05)
        self.rim(x,y,z+h*.9,r,.63,G,cream)
        c(x,y,z+h*.86,r*.96,.2,A,dark)
        for i in range(18):
            a=i*2.399
            p=(x,y,z+h*.9)
            for j in range(4):
                d=(j+1)*r*(.24+.026*(i%7))
                t=(x+d*cos(a),y+d*sin(a),z+h*.9+r*(j+1)*(.51+.045*(i%6))-.19*j*j*r)
                self.rod(p,t,r*(.047,.13,.199,.14)[j],G,(.07,.19+(i%4)*.037,.075),6,r*(.13,.199,.14,.009)[j])
                p=t
    def chair(self,x,y,z,style=0):
        B,R=self.box,self.rod
        tint=(green,blue,rust)[style%3]
        for s in (-1,1):
            for j in (-1,1):
                p=(x+s*21,y+j*20,z+1)
                R(p,(x+s*19,y+j*17,z+44),1.44,M,chrome,12)
                self.can(p[0],p[1],z,1.78,3,L,black,n=12)
            R((x+s*19,y+17,z+43),(x+s*19,y+25,z+89),1.5,M,chrome,12)
            R((x+s*19,y-17,z+39),(x+s*19,y+17,z+39),1.27,M,chrome)
        B((x,y,z+43),(44,41,4),L,tint)
        self.cushion(x,y,z+44,43,40,2.6,tint,x,L)
        B((x,y+21.9,z+75),(45,5.6,22),L,tint)
        for s in (-1,1):
            for h in (69,80):
                R((x+s*18.8,y+18.9,z+h),(x+s*18.8,y+18.5,z+h),.57,M,chrome)
    def table(self,x,y,z,w,depth,h=76):
        B=self.box
        B((x,y,z+h-2.4),(w,depth,4.8),W,oak)
        B((x,y,z+h-5.45),(w-2,depth-2,1.35),M,brass)
        for j in (-1,1):
            B((x,y+j*(depth/2-7),z+h-10),(w-13,3.4,9),W,dark)
            for s in (-1,1):
                xx=x+s*(w/2-7)
                yy=y+j*(depth/2-7)
                B((xx,yy,z+h*.48),(6.8,6.8,h*.92),W,oak)
                B((xx,yy,z+3),(7,7,6),M,brass)
    def trolley(self,x,y,z):
        for s in (-1,1):
            for j in (-1,1):
                i=x+s*40
                k=y+j*23
                self.can(i,k,z+7,1.38,88,M,chrome,n=12)
                self.rod((i-1.6,k,z+5),(i+1.6,k,z+5),5,L,black,16)
                self.rod((i-2,k,z+5),(i+2,k,z+5),2.5,M,chrome,12)
            self.rod((x+s*40,y-23,z+95),(x+s*40,y+23,z+95),1.42,M,chrome)
        for h in (19,56,86):
            self.box((x,y,z+h),(82,48,2),M,chrome)
            for s in (-1,1):self.box((x,y+s*23,z+h+1.8),(82,1.7,3.6),M,chrome)
        for j in range(4):self.bottle(x-29+j*8,y+6,z+87,2.8,14+j%2*4)
        self.can(x+19,y,z+87,10.5,6,G,milk,12)
        self.can(x+19,y,z+93,11.45,.25,G,(.22,.45,.42))
        self.rim(x+19,y,z+93,11.7,.55,M,chrome)
        for i in range(4):self.box((x-12,y,z+59.6+i*5.1),(36,30,5),C,milk if i%2 else green)
    def cot(self,x,y,z):
        B,R=self.box,self.rod
        B((x,y,z+44),(204,89,6),M,green)
        B((x,y,z+54),(202,87,14),L,cream)
        self.coverlet(x,y,z)
        self.cushion(x+73,y,z+61,44,67,13,(.66,.61,.46),x)
        self.iv_stand(x+139,y+50,z)
        for s in (-1,1):
            for j in (-1,1):
                xx=x+s*103
                yy=y+j*43
                self.can(xx,yy,z+8,2.26,87,M,green,n=16)
                R((xx-2.5,yy,z+6),(xx+2.5,yy,z+6),6,L,black,16)
                R((xx-2.7,yy,z+6),(xx+2.7,yy,z+6),3,M,chrome)
            R((x+s*103,y-43,z+94),(x+s*103,y+43,z+94),2.24,M,green)
            for i in range(-3,4):self.can(x+s*103,y+i*10,z+48,1.18,46,M,green,n=10)
            # Short rail gussets and tube ferrules.
            for j in (-1,1):
                self.can(x+s*103,y+j*43,z+37,2.62,8,M,chrome,n=16)
                R((x+s*102,y+j*43,z+30),(x+s*91,y+j*43,z+43),1.26,M,green)
    def chart(self,x,y,z):
        self.box((x,y,z),(26,1.5,36),W,oak)
        self.box((x,y-1,z),(23,.72,31),C,paper)
        self.box((x,y-1.59,z+15),(11,.61,5),M,chrome)
        for j in range(8):self.box((x,y-1.4,z+8-j*2.57),(19,.16,.14),C,blue)
        self.box((x-7,y-1.64,z+11),(6,.17,.61),C,red)
    def lamp(self,x,y,z):
        self.can(x,y,z,12,2.4,M,brass,10)
        self.can(x,y,z+2,1.45,36,M,brass)
        self.can(x,y,z+30,16,19,C,cream,9)
        self.rim(x,y,z+30,16,.49,M,brass)
        self.rim(x,y,z+49,9,.39,M,brass)
    def mug(self,x,y,z,tint):
        self.can(x,y,z,3.6,8.3,G,tint,4.35)
        self.rim(x,y,z+8.38,4.2,.22,G,cream)
        self.can(x,y,z+8.32,3.97,.065,G,dark)
        for i in range(11):
            def at(k):return (x+3.79+3.3*sin(k*pi/11),y,z+4.38+2.56*cos(k*pi/11))
            self.rod(at(i),at(i+1),.53,G,tint)
    def lathe_bowl(self,x,y,z):
        for j in range(5):
            self.can(x,y,z+j*1.6,6+j*1.36,1.6,G,milk,7.36+j*1.36)
        self.rim(x,y,z+8,12.8,.47,G,green)
        for i in range(6):
            X=x+6.99*cos(i*pi/3)
            Y=y+6.99*sin(i*pi/3)
            pts,faces=[],[]
            n=32 if self.hero else 18
            profile=[(.26,0),(1.42,.04),(2.28,.66),(2.94,1.84),(3.3,3.35),(3.2,4.27),(2.89,5.12),(2.14,5.71),(1.45,5.93),(.76,5.81),(.26,5.42)]
            for j,(r,h) in enumerate(profile):
                for k in range(n):
                    t=2*pi*k/n
                    rr=r*(1+.025*sin(t*5+i))
                    pts.append((X+rr*cos(t),Y+rr*sin(t),z+7.89+h+.14*sin(5*t+i)*r/3))
                    if j:
                        m=(j-1)*n
                        l=(k+1)%n
                        faces.append((m+k,m+l,m+l+n,m+k+n))
            faces.extend([tuple(reversed(range(n))),tuple(range(len(pts)-n,len(pts)))])
            self.cell(pts,faces,G,(.41,.047+.023*i,.02) if i%3 else (.29,.42,.074))
            self.rod((X,Y,z+13.14),(X+.54,Y-.42,z+14.98),.156,W,dark,8,.1)
    def bags(self,x,y,z):
        self.box((x,y,z+12),(37,21,24),L,dark)
        self.box((x,y-10.55,z+16),(36,1.35,14),L,oak)
        for s in (-1,1):
            self.box((x+s*11,y-11.48,z+12),(2.25,.96,23),L,dark)
            self.box((x+s*11,y-12.18,z+10),(3.47,.57,4.74),M,brass)
            self.can(x+s*6,y,z+23,.86,5,M,brass)
        self.rod((x-6,y,z+28),(x+6,y,z+28),1.27,L,dark,12)
def objects(zone,q):
    B,R,T=q.box,q.rod,q.rim
    if zone=='Breakfast':
        q.lathe_bowl(-30,25,78)
        q.mug(26,47,78,green)
        q.mug(-53,25,78,blue)
        for i in range(2):
            x=45+i*7
            q.can(x,22,78,2.7,7,G,milk,2.23)
            q.can(x,22,85,2.25,2,M,chrome,1.78)
            for j in range(7):q.can(x+sin(j*.898),22+cos(j*.898),87,.17,.044,L,black,n=6)
        for j in range(5):T(-30,25,78.22,13.2+j*.62,.33,C,cream if j%2 else rust)
    if zone=='House':
        q.mug(229,-222,45.86,cream)
        q.bags(-310,-713,82)
        q.files(-220,-718,82,2)
        for j in range(4):q.can(-350+6*j,-490,80,2.71,7,C,(cream,green,red,blue)[j])
        q.files(276,279,75.4,2,21)
        for x in (-324,-293):
            q.can(x,642,184,10,12,G,cream,9)
            T(x,642,196,9,.48,M,brass)
            q.can(x,642,196,8.9,2,W,oak)
        for i in range(3):q.bottle(63+i*10,668,85,3.7,16+3*i,green)
        q.lathe_bowl(-134,644,85)
        q.pot(99,659,85,7.1,12)
        # Reading nook fitted outside the path from the front door to the table.
        q.table(332,-560,0,88,62,65)
        q.lamp(353,-548,65)
        q.files(315,-558,65,3,29)
        q.chair(307,-619,0,2)
    if zone=='Desk':
        q.mug(76,24,83.5,cream)
        q.files(-97,22,83.5,4,29)
        B((-71,24,85.6),(15,11,4.2),W,dark)
        for x in (-75,-67):
            q.can(x,24,87.7,2.33,4,L,black,2.05)
            q.can(x,24,91.7,1.7,5.9,W,oak,1.45)
            q.can(x,24,97.6,2.44,2.82,W,oak)
        q.can(62,-23,83.5,4.5,9.6,M,chrome)
        for i in range(9):
            R((62,-23,84.1),(62+cos(i*2.3)*5,-23+sin(i*2.3)*5,98+i%4),.45,W,red if i%3==0 else oak,8)
        q.files(116,-22,83.5,2,20)
        q.bags(360,-366,48)
        q.files(-367,-641,104,4,34)
        q.mug(-354,-559,104,blue)
        for j in range(4):q.bottle(242+j*9,598,85,2.41,12,green)
        q.bags(-399,-100,187)
        q.pot(-163,483,0,17,42)
        for j in range(3):q.chart(-175-j*32,627,158)
    if zone=='Records':
        q.table(198,240,0,168,78)
        q.chair(213,181,0,0)
        q.files(151,247,76,6)
        q.lamp(250,258,76)
        q.mug(225,234,76,milk)
        q.bags(141,227,84.15)
        q.files(268,222,76,3,21)
    if zone=='Clinic':
        q.cot(5740,-740,0)
        q.trolley(5552,-714,0)
        q.trolley(3260,-633,0)
        q.table(6210,-480,0,165,76)
        q.chair(6243,-545,0)
        q.files(6248,-481,76)
        q.lamp(6152,-466,76)
        for j in range(3):q.bottle(6186+j*10,-461,76)
        for x in (3590,4010,4740,5320,6100):q.chart(x,226,161)
        for x in (3590,3940,4850):q.chair(x,185,0)
        for j in range(4):q.bottle(4480+j*11,-660,96,3.91,19)
    if zone=='Infirmary':
        for i in range(3):
            q.cot(-5990-i*352,-906,0)
            q.trolley(-5817-i*352,-922,0)
        q.trolley(-4360,-918,0)
        q.files(-3380,-938,84,5)
        for j in range(6):q.bottle(-3504+j*12,-942,84)
        for x in (-4300,-4780,-5380):q.chart(x,-331,161)
        q.trolley(-5560,-930,-360)
    if zone=='Lobby':
        for s in (-1,1):
            q.table(s*3180,3320,0,168,75)
            q.lamp(s*3230,3320,76)
            q.files(s*3156,3323,76)
            for j in (-1,1):q.chair(s*3180+j*39,3257,0)
        q.trolley(2040,2300,360)
        q.files(-2210,4850,444,4)
        for i in range(3):q.bottle(811+i*18,2866,84)
def dress(hero,root):
    b.ops.wm.read_factory_settings(use_empty=True)
    sc=b.context.scene
    sc.unit_settings.system='METRIC'
    sc.unit_settings.scale_length=1
    sc.render.engine='CYCLES'
    materials=surfaces(root)
    for zone in ('Breakfast','House','Desk','Records','Clinic','Infirmary','Lobby'):
        q=Shop(hero)
        objects(zone,q)
        mesh=q.mesh([materials[k] for k in dict.fromkeys(i for i,c in q.tags)])
        o=b.data.objects.new('SM_CH14_'+zone,mesh)
        sc.collection.objects.link(o)
        bevel=o.modifiers.new('Rolled and eased edges','BEVEL')
        bevel.limit_method='ANGLE'
        bevel.angle_limit=1.15
        bevel.width=.0013
        bevel.segments=3 if hero else 1
        bevel.use_clamp_overlap=False
        bevel.harden_normals=True
        b.context.view_layer.objects.active=o
        b.ops.object.modifier_apply(modifier=bevel.name)
        o.location.x=0 if zone in ('Breakfast','House') else 18 if zone in ('Desk','Records') else 0
        yield o
