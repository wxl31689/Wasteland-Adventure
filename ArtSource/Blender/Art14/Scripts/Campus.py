"""Cedar Hollow castings, wall returns, weathering and planting at measured UE anchors."""
import random, math, json
from pathlib import Path
from math import sin,cos,pi
from Craft import Parts
survey=json.loads((Path(__file__).resolve().parents[2]/'Architecture/Hospital06/Scripts/Survey.json').read_bytes())
def fitted(n,p):
    name=n.removeprefix('SM_CH06_')
    B,R=p.box,p.rod
    rnd=random.Random(name)
    # Thin extruded brick tips, separate vertical mortar joints and chipped stone noses.
    def opening(x,z,w,h,d):
        for side in (-1,1):
            cx=x+side*(w/2+7.1)
            for i in range(0,int(h/7.6),2):
                k=.55+rnd.random()*.38
                if rnd.random()<.055:continue
                B((cx,-d-3.51,z+3.85+7.6*i),(11.4,rnd.uniform(.7,2.4),6.4),'Clay',(k,.88*k,.79*k))
            B((x+side*(w/2-6.3),-d+1,z+.5*h),(1.7,3.6,h-4),'Iron',.61)
            B((x+side*(w/2+6.4),-d-12.4,z-4.8),(13.5,3.55,7.8),'Cast',.8)
        # Double stepped, wet stone drip edge with softly worn ends.
        B((x,-d-13.6,z-3),(w+24,1.7,1.7),'Ashlar',(.45,.41,.36))
        for dx in (-.33,.33):B((x+dx*w,-d-13.64,z-6.2),(.59,1.26,10.9),'Cast',.31)
        B((x,-d-9.18,z+h+12),(7.7,1.62,16),'Cast',.83)
        B((x,-d-9.4,z+h+20),(12,2,2.6),'Ashlar',.68)
    spans=[(-3600,-2400,30),(-2400,-1600,80),(-1600,-500,30),(-500,500,76),(500,1600,30),(1600,2400,80),(2400,3600,30)]
    if name.startswith(('Ward','Pavilion')) or name=='Central':
        i=3 if name=='Central' else int(name[-1])
        l,r,d=spans[i]
        mid=(l+r)/2
        bay=[x for x in survey['Main']['windows'] if l<x<r]
        if i%2:
            dist=274 if i==3 else 223
            bay=[mid-dist,mid,mid+dist]
        for x in bay:
            for floor in range(1,6):
                opening(mid-x,floor*360+94,119 if i in (1,5) else 131 if i==3 else 134,194,d)
            if abs(x)>500 and l+102<x<r-102 and abs(abs(x)-2880)>220:opening(mid-x,88,127,177,23)
        for x in (l+50,r-50):
            for z in (385,1783,1845,2120):
                B((mid-x,-d-2,z),(37,10,5.2),'Ashlar',.83)
    if name.endswith('Wing'):
        west=name=='WestWing'
        mid,end=(-4500,900) if west else (4700,1200)
        for x in survey['Clinic' if west else 'Workshop']['windows']:
            opening(mid-x,94,176,173,end+29)
        for s in (-1,1):
            x=(2058 if west else 2258)*s
            for j in range(8):
                B((x,-end-31,74+30*j),(68 if j%2 else 55,9,28.8),'Ashlar',rnd.uniform(.47,.84))
    if name=='ClockTower':
        for s in (-1,1):
            x=s*415
            B((x,-126.1,332),(81,4,337),'Iron',.11)
            for i in range(21):
                z=174+i*15.86
                B((x,-129,z),(78,7,5.6),'Iron',.8)
                B((x,-132,z-3.21),(78,4,2.93),'Cast',.48)
            for side in (-1,1):
                B((x+side*41,-132,332),(5,12,334),'Cast',.69)
        for j in range(60):
            a=2*pi*j/60
            x,z=208*cos(a),329+208*sin(a)
            R((x,-131,z),(x,-136,z),3.8 if j%5==0 else 2.35,'Cast',.68,8)
    if name=='Entry':
        for s in (-1,1):
            x=s*764
            for j in range(7):
                B((x,-40.13,84+j*26),(52,2.5,24.3),'Cast',rnd.uniform(.62,.85))
            for dx in (-30,30):
                for z in (86,243):p.stud(x+dx,-43,z,2.67,'Iron',.68)
        for s in (-1,1):
            for x in range(340,859,70):B((s*x,-106,309),(55,11,4.6),'Cast',.75)
    if name.endswith('Gallery'):
        length=1000 if name=='WestGallery' else 700
        for side in (-1,1):
            for y in range(61,length-50,76):
                B((side*309,y,88),(4.3,71,9),'Ashlar',rnd.uniform(.48,.81))
                B((side*310,y,317),(4.7,72,4.6),'Cast',.44)
            for y in (36,length-390,length-36):
                for z in (119,285):
                    B((side*290,y,z),(51,49,6),'Ashlar',.71)
    if name.endswith('Portal'):
        s=1 if name=='EastPortal' else -1
        for side in (-1,1):
            for z in (57,121,185,238):
                R((s*41,side*192,z),(s*46,side*192,z),2.21,'Iron',.8,12)
            B((s*32,side*168,133),(5,4,164),'Cast',.58)
    if name=='Coping':
        # Only sculpt the existing roof faces. No solid collision or upper floor.
        pass

def landscape(region,hero):
    q=Parts(hero)
    B,R,T=q.box,q.rod,q.rim
    rnd=random.Random(2881)
    if region=='South':
        for s in (-1,1):
            # Header hardware outside the text and clear of the swept gate.
            for x in (276,293):
                for z in (337,355):q.stud(s*x,-6221.9,z,1.49,'Iron',.94)
            for y in (-5730,-4905,-4080,-3255,-2430):
                x=s*454
                for z,r,h,r2 in [(-5,21,12,21),(7,21,17,17),(24,17,24,11),(48,11,12,9),(60,9,247,9),(307,9,10,12),(317,13,6,13)]:
                    R((x,y,z),(x,y,z+h),r,'Iron',(.49,.55,.46),16,r2)
                for z,r in ((9,20),(25,17),(52,11),(70,9),(299,9),(321,13)):
                    T(x,y,z,r,1.36,'Cast',24,.48)
                for side in (-1,1):
                    R((x,y,305),(x+side*29,y,358),1.96,'Iron',.75)
                    for off in (-16,16):R((x+side*29,y+off,358),(x+side*21,y+off*.75,330),1.47,'Iron',.64)
                B((x,y,329),(45,28,3.5),'Iron',.77)
                B((x,y,380),(72,47,6),'Iron',.6)
                for j in range(5):B((x,y,385+j*3),(64-j*9,41-j*6,3.2),'Iron',.78)
                R((x,y,398),(x,y,407),4.5,'Cast',.54,10,1.87)
            # Keep all grates, curbs and leaf litter out of the central clue strip.
            for i in range(49):
                y=-6110+i*84
                B((s*409,y,1.2),(10,82.7,6.4),'Ashlar',rnd.uniform(.42,.77))
                if i%10==3:
                    B((s*390,y,.38),(19,57,.86),'Iron',.27)
                    for j in range(12):B((s*390,y-24.8+4.5*j,.91),(18,1.57,.8),'Iron',.87)
            for i in range(410):
                x=s*rnd.uniform(262,401)
                y=rnd.uniform(-6070,-1970)
                leaf(q,rnd,(x,y,.6),rnd.uniform(4,13),rnd.uniform(0,6.28),False)
            for i in range(60):
                x=s*(398+i*18.8)
                for j in range(4):
                    h=rnd.uniform(7,36)
                    y=-6225-rnd.uniform(3,17)
                    R((x,y,-4),(x+cos(i+j)*6,y-4,h),.64,'Cast',(.21,.27,.10),5,.12)
                if i%7==1:
                    vine(q,rnd,x,-6226,rnd.uniform(72,199))
    if region=='Grounds':
        # Root flares and woody shoots at the original axes. No trunk has been displaced.
        for x,y,z in [(0,0,17)]+[(s*1330,k,0) for s in [-1,1] for k in (-1030,1020)]:
            for i in range(16):
                a=i*pi/8+rnd.uniform(-.13,.13)
                r=rnd.uniform(65,124) if not x else rnd.uniform(43,74)
                p=(x+36*cos(a),y+36*sin(a),z+73)
                for j in range(1,5):
                    rr=32+(r-32)*j/4
                    h=z+73*(1-j/4)**3-3
                    end=(x+rr*cos(a+j*.054),y+rr*sin(a+j*.054),h)
                    R(p,end,18-3.95*(j-1),'Cast',(.23,.15,.088),8,18-3.95*j)
                    p=end
                if x==0:vine(q,rnd,46*cos(a),46*sin(a),rnd.uniform(95,230))
        for i in range(340):
            a=rnd.uniform(0,6.28)
            r=rnd.uniform(149,475)
            if abs(r*cos(a))>140:leaf(q,rnd,(r*cos(a),r*sin(a),.73),rnd.uniform(5,12),a,False)
    if region=='Ward':
        # Capped skirting, ceramic wainscot edging, service clips and conduit along surveyed rooms.
        runs=[(-6600,-235,-3370,[(-5850,211),(-4360,210)]),(-6600,237,-3370,[(-5490,188),(-3740,188)]),
              (2400,-320,7000,[(3310,222),(5620,212)]),(5520,210,7000,[(6490,219)])]
        for left,y,right,doors in runs:
            start=left+13
            for x,w in doors+[(right-13,0)]:
                end=x-w*.5-12
                L=end-start
                if L>24:
                    for s in (-1,1):
                        for z,h,breadth in [(13,24,5),(102,4,4),(113,5,4),(285,8,7)]:
                            B((-(start+end)/2,y+s*10.8,z),(L,breadth,h),'Cast',(.43,.51,.42) if z>20 else .35)
                        for j in range(max(1,int(L/35))):
                            xx=start+16+j*35
                            B((-xx,y+s*10.56,56),(33.8,2.44,81.2),'Ashlar',(.43,.56,.47))
                start=x+w*.5+12
            for z in (310,319):
                R((-left-19,y+14,z),(-right+19,y+14,z),2.5,'Iron',.59)
            for x in range(left+41,right-28,110):B((-x,y+14,314.5),(5,7,18),'Cast',.42)
        for x in (-4540,-4050,3380):
            y=-235 if x<0 else -320
            B((-x,y-13,229),(56,6,62),'Iron',.43)
            for i in range(12):B((-x,y-17,204+4.5*i),(48,5,1.95),'Cast',.51)
        # Lobby return panels, placed inside the side walls, never across door openings.
        for s in (-1,1):
            for j in range(21):
                y=2050+150*j
                B((s*3588,y,57),(5,148,112),'Ashlar',(.44,.52,.44))
                B((s*3586,y,115),(8,149,6),'Cast',.46)
    return q

def leaf(q,rnd,p,L,a,wall):
    # A folded, tapered lamina with a raised spine, thickness and a brown underside.
    x,y,z=p
    def pt(u,v,h):
        X=x+L*(u*cos(a)-v*sin(a))
        Y=L*(u*sin(a)+v*cos(a))
        return (X,y-h,z+Y) if wall else (X,y+Y,z+h)
    top=[pt(u,v,h*L) for u,v,h in [(0,0,.02),(.29,-.18,.005),(.71,-.21,.03),(1,0,.096),(.69,.22,.01),(.28,.17,.025),(.47,0,.094)]]
    base=[(x,y+.14,z) if wall else (x,y,z-.13) for x,y,z in top]
    faces=[(i,(i+1)%6,6) for i in range(6)]+[(i+7,13,(i+1)%6+7) for i in range(6)]
    faces+=[(i,i+7,(i+1)%6+7,(i+1)%6) for i in range(6)]
    q.cell(top+base,faces,'Cast',(.17,rnd.uniform(.21,.39),.09) if wall else (rnd.uniform(.32,.65),.23,.069))
def vine(q,rnd,x,y,height):
    p=(x,y,-3)
    for j in range(14):
        pt=(x+6*sin(j*.54),y,height*(j+1)/14)
        q.rod(p,pt,.73,'Cast',(.17,.135,.08),6,.57)
        for s in (-1,1):leaf(q,rnd,pt,rnd.uniform(6,14),rnd.uniform(-.45,1.08)+(pi if s==-1 else 0),True)
        p=pt
