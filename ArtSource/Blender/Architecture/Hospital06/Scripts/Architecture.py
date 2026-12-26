"""Cedar Hollow 06 | Blender 4.5.3. Metric. All architectural dimensions below in UE cm.
Generate in a new directory after Materials.py. No input .blend or UE asset is written.
"""
import sys, bpy as b, json, math, random, numpy as np
from math import sin,cos,pi
from mathutils import Matrix, Vector
from pathlib import Path
dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
survey=json.loads(Path(__file__).with_name('Survey.json').read_text())
export=dest/'Exports'
assert not export.exists() and not list(dest.glob('*.blend'))
export.mkdir()
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
scene.render.engine='CYCLES'
b.context.preferences.filepaths.save_version=0
rng=random.Random(1908)
rnd=rng.uniform
CL,AS,CS,IR,GL='Clay Ashlar Cast Iron Pane'.split()
spans=dict(zip([CL,AS,CS,IR,GL],[3.6,2.4,1.5,1.2,1.8]))
mats={}
for key in spans:
 mat=mats[key]=b.data.materials.new('M_CH06_'+key)
 mat.use_nodes=True
 nt=mat.node_tree;nt.nodes.clear()
 def node(kind,x,y):
  n=nt.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
 def link(a,o,b,i):nt.links.new(a.outputs[o],b.inputs[i])
 bs=node('BsdfPrincipled',440,100);link(bs,0,node('OutputMaterial',760,130),0)
 tex=[]
 for i,tag in enumerate(('BaseColor','Normal_DX','ORM')):
  t=node('TexImage',-1040,420-i*330)
  im=b.data.images.load(str(dest/'Textures'/('T_CH06_'+key+'_'+tag+'.png')))
  if i:im.colorspace_settings.name='Non-Color'
  t.image=im;tex.append(t);im.pack()
 vc=node('VertexColor',-670,600);vc.layer_name='Age'
 tint=node('MixRGB',-210,480);tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1
 link(tex[0],0,tint,1);link(vc,'Color',tint,2);link(tint,0,bs,'Base Color')
 split=node('SeparateXYZ',-650,80);link(tex[1],0,split,0)
 flip=node('Math',-470,65);flip.operation='SUBTRACT';flip.inputs[0].default_value=1;link(split,1,flip,1)
 comb=node('CombineXYZ',-280,120);link(split,0,comb,0);link(flip,0,comb,1);link(split,2,comb,2)
 nm=node('NormalMap',30,10);link(comb,0,nm,1);link(nm,0,bs,'Normal')
 orm=node('SeparateXYZ',-300,-200);link(tex[2],0,orm,0)
 link(orm,1,bs,'Roughness');link(orm,2,bs,'Metallic')
manifest={'unit':'cm','axis':'Blender (-X,+Y,+Z) to UE (+X,+Y,+Z) after FBX export correction','meshes':{},'survey':survey}
# (u,d,z) with d toward viewer normal. Keep the source vertices local to each reusable group.
def begin(label,pivot,collection='Building'):
 global pv,vs,fs,slots,colors,name,group
 name=label;pv=pivot;vs=[];fs=[];slots=[];colors=[];group=collection
def face(x,y,dx=1,dy=0):
 global axis
 axis=x,y,dx,dy
def point(u,d,z):
 x,y,du,dv=axis
 return (-(x+du*u+dv*d-pv[0])*.01,(y+dv*u-du*d-pv[1])*.01,(z-pv[2])*.01)
def prism(m,poly,back,front,t=1):
 assert front>back and len(poly)>2
 if not isinstance(t,tuple):t=(t,t,t)
 n=len(poly);i=len(vs)
 if sum(x*poly[(j+1)%n][1]-z*poly[(j+1)%n][0] for j,(x,z) in enumerate(poly))<0:poly=poly[::-1]
 vs.extend(point(x,d,z) for d in [back,front] for x,z in poly)
 fs.append(tuple(range(i,i+n)));fs.append(tuple(reversed(range(i+n,i+2*n))))
 for k in range(n):
  a=i+k;r=i+(k+1)%n;fs.append((a,a+n,r+n,r))
 slots.extend([m]*(n+2));colors.extend([t]*(2*n))
def slab(m,x0,x1,d0,d1,z0,z1,t=1):
 assert x1>x0 and z1>z0,(name,x0,x1,z0,z1)
 prism(m,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],d0,d1,t)
def box(m,x,d,z,w,h,l,t=1):
 slab(m,x-w*.5,x+w*.5,d-h*.5,d+h*.5,z-l*.5,z+l*.5,t)
def stroke(m,x,z,X,Z,d,r,t=1):
 a,b=X-x,Z-z;g=.5*r/math.hypot(a,b);u=-b*g;v=a*g
 prism(m,[(x-u,z-v),(X-u,Z-v),(X+u,Z+v),(x+u,z+v)],d,d+2.55,t)
def wedge(m,x,z,a,b,ri,ro,d,h,t=1):
 prism(m,[(x+cos(k)*r,z+sin(k)*r) for k,r in [(a,ri),(a,ro),(b,ro),(b,ri)]],d,d+h,t)
def ring(m,x,z,ri,ro,d,h,n,t=1,mortar=.0):
 for i in range(n):wedge(m,x,z,i*2*pi/n+mortar,(i+1)*2*pi/n-mortar,ri,ro,d,h,t)
def build(collision=False):
 key=('REF_' if collision else 'SM_')+'CH06_'+name
 me=b.data.meshes.new(key);me.from_pydata(vs,[],fs);me.update()
 assert not me.validate(verbose=True),key
 ob=b.data.objects.new(key,me)
 co=b.data.collections.get(group)
 if not co:co=b.data.collections.new(group);scene.collection.children.link(co)
 co.objects.link(ob)
 ob.location=Vector((-pv[0],pv[1],pv[2]))*.01
 ob['UE_Pivot_cm']=list(pv)
 if collision:return ob
 unique=list(dict.fromkeys(slots))
 for s in unique:me.materials.append(mats[s])
 me.polygons.foreach_set('material_index',np.array([unique.index(s) for s in slots],dtype='i'))
 vert=np.asarray(vs,dtype='f')
 loops=np.empty(len(me.loops),dtype='i');me.loops.foreach_get('vertex_index',loops)
 normal=np.empty(3*len(fs),dtype='f');me.polygons.foreach_get('normal',normal)
 fi=np.repeat(np.arange(len(fs)),[len(row) for row in fs])
 normal=normal.reshape(-1,3)[fi];dominant=np.argmax(np.abs(normal),axis=1)
 uvs=me.uv_layers.new(name='UVMap')
 coords=vert[loops]+np.array(ob.location)
 # Project across the whole building so brick bonds continue around arches and piers.
 x,y,z=coords.T
 uv=np.column_stack((np.where(dominant==0,y,x),np.where(dominant==2,y,z)))
 uv/=np.array([spans[m] for m in slots])[fi,None]
 uvs.data.foreach_set('uv',uv.astype('f').ravel())
 col=me.color_attributes.new(name='Age',type='BYTE_COLOR',domain='CORNER')
 rgba=np.column_stack((np.array(colors)[loops],np.ones(len(loops)))).astype('f')
 col.data.foreach_set('color',rgba.ravel());me.update()
 me.calc_loop_triangles()
 tri=np.empty(3*len(me.loop_triangles),dtype='i');me.loop_triangles.foreach_get('loops',tri)
 a,bb,c=uv[tri.reshape(-1,3)].transpose(1,0,2);v=bb-a;w=c-a
 areas=abs(v[:,0]*w[:,1]-v[:,1]*w[:,0])
 assert areas.min()>1e-11,(name,areas.min())
 xyz=vert*[-100,100,100]
 manifest['meshes'][key]=dict(pivot=pv,lo=xyz.min(0).round(4).tolist(),hi=xyz.max(0).round(4).tolist(),
   slots=unique,triangles=len(tri)//3,verts=len(vs),minUV=float(areas.min()),group=group)
 print('BODY',key,len(vs),len(fs),flush=True)
 return ob
def save(label):
 file=dest/('CH06_'+label+'.blend');assert not file.exists()
 assert 'FINISHED' in b.ops.wm.save_as_mainfile(filepath=str(file),compress=True)
# Section through a typical institutional sash. One central vertical rail, meeting rail, operable lights.
def sash(x,z,w,h,d,kind='open',arches=True,bars=False):
 a=x-w/2;r=x+w/2;top=z+h
 shadow=(.27,.26,.24);chalk=rnd(.55,.91)
 if kind!='open':
  box(IR,x,d-14,z+h/2,w+2,3,h+2,.21)
  for i in range(2):
   for j in range(4):
    tint=rnd(.18,.89)
    if rng.random()<.13:tint=.006
    box(GL,a+(i+.5)*w/2,d-11.4,z+(j+.5)*h/4,w/2-.4,2.0,h/4-.3,(tint*.77,tint*.87,tint))
 # Dark jamb returns, narrow raw abutments, baserail and double stone sill with a broken drip nose.
 for side in [-1,1]:
  X=x+side*(w/2-2.45)
  box(IR,X,d-8,z+h/2,5.3,14,h,.68)
  box(CS,X,d-1.5,z+h/2,6,3,h+6,(.26,.27,.255))
  box(CL,x+side*(w/2+6.6),d+1,z+h/2,13,5,h+1,rnd(.59,.93))
  box(CS,x+side*(w/2+2),d-6,z+h/2,4.0,13,h,.41)
 for j in range(5):
  box(CS,x,d-5.2,z+h*j/4,w,6,7.3 if j%2==0 else 2.6,(.205,.21,.206))
 box(CS,x,d-4.85,z+h/2,3.2,7,h,(.18,.22,.19))
 # Mineral and iron wash follow the bond below isolated leaking returns.
 if z>300:
  for sign in (-1,1):
   if rng.random()>.74:continue
   X=x+sign*(w/2+6)
   for n in range(4):
    xx=X+sign*(n-2)*4.9
    w0=rnd(3,7)
    q=z-9
    k=rnd(.46,.84)
    prism(CL,[(xx,q),(xx+w0,q),(xx+.73*w0,q-rnd(18,58)),(xx+.2*w0,q-rnd(38,75))],d-.65,d+.48+n*.059,(k,k+.05,k+.02))
  if kind=='upper' and rng.random()<.092:
   for j in range(2):
    sz=z+39+j*49
    stroke(CS,a-5,sz,r+6,sz+rnd(-30,30),d+3,16,(.19,.117,.072))
 if bars:
  for n in range(6):box(IR,a+(n+.5)*w/6,d+3,z+h/2,1.7,2,h,.38)
  for j in [.29,.78]:box(IR,x,d+4,z+h*j,w,3,3,.5)
 box(CS,x,d-4,z-6,w+35,35,12,chalk)
 box(CS,x,d+5,z-13.3,w+28,10,3.6,.36)
 for side in [-1,1]:
  X=x+side*(w/2-11)
  prism(CS,[(X-8,z-13),(X+8,z-13),(X+6,z-24),(X-6,z-24)],d-1,d+8,chalk*.78)
 if arches:
  # Nine independent voussoirs in the shallow gauged jack arch.
  for k in range(-4,5):
   left=k-.472;right=k+.472
   b0=(w+18)/9;b1=(w+53)/9
   key=(k==0)
   prism(CS if key else CL,[(x+left*b0,top-1),(x+right*b0,top-1),(x+right*b1,top+(29 if key else 23)),(x+left*b1,top+(29 if key else 23))],d-3,d+(9 if key else 4.2),rnd(.64,.95))
  box(CS,x,d+1,top+25,w+61,10,4.6,.55)
 else:box(CS,x,d,top+7,w+32,20,15,.78)
 if kind=='blind' and rng.random()<.105:
  for j in range(rng.randrange(1,4)):
   t=z+h*.19+j*39
   stroke(CS,a-3,t,r+2,t+rnd(-22,22),d+1.2,14,(.28,.17,.088))
def window_wall(left,right,bottom,height,windows,d,z0=92,h=195,style='open',inside=5,iron=False):
 start=left
 for x,w in windows:
  l,r=x-w/2,x+w/2
  assert l>start and r<right,(left,right,start,l,r)
  slab(CL,start,l,inside,d,bottom,bottom+height,.965)
  slab(CL,l,r,inside,d,bottom,bottom+z0,.96)
  slab(CL,l,r,inside,d,bottom+z0+h,bottom+height,.975)
  sash(x,bottom+z0,w,h,d,style,True,iron)
  start=r
 slab(CL,start,right,inside,d,bottom,bottom+height,.965)
def stringcourse(l,r,z,d,large=False):
 for off,h,pr,t in [(-11,7,6,.52),(-6,5,11,.7),(1,10,16,.86),(8,4,19,.62)]:
  slab(CS,l-2,r+2,d-5,d+pr,z+off-h/2,z+off+h/2,t)
 if large:slab(AS,l-1,r+1,d-3,d+3,z-40,z-14,.78)
def cornice(l,r,z,d,large=True):
 slab(CL,l,r,-9,d,z-70,z+28,.84)
 for dz,h,depth,t in [(-57,8,9,.61),(-50,5,15,.85),(-17,11,23,.7),(-9,5,31,.53),(0,14,39,.93),(11,8,44,.78),(25,22,12,.69),(40,10,21,.75)]:
  slab(CS if h<20 else AS,l-depth*.5,r+depth*.5,d-3,d+depth,z+dz-h/2,z+dz+h/2,t)
 if large:
  n=round((r-l)/39)
  for i in range(n):
   x=l+(i+.5)*(r-l)/n
   box(CS,x,d+7,z-33,19,28,25,rnd(.54,.79))
def pier(x,d,z0,z1,w=48):
 box(CL,x,d+4,(z0+z1)/2,w,16,z1-z0,.88)
 for k in [-1,1]:box(CL,x+k*(w*.5-5),d+11,(z0+z1)/2,10,9,z1-z0,.73)
 for z in (z0+11,z1-11):
  box(CS,x,d+6,z,w+15,29,21,.75)
  box(CS,x,d+10,z,w+22,31,6,.82)
def drain(x,d,z):
 box(IR,x,d+13,z/2,12,13,z,.67)
 for j in range(55,int(z),198):
  box(IR,x,d+11,j,23,19,5,.85)
  box(IR,x,d+14,j+4,16,17,7,.53)
 box(IR,x,d+12,z-12,27,27,24,.8)
def base(l,r,d,t=62):
 slab(AS,l,r,2,d+4,0,t,.67)
 slab(CS,l,r,d-1,d+9,t,t+8,.78)
 slab(AS,l,r,d-3,d+11,.5,18,.45)
# Courtyard front. Three projecting pavilions, otherwise the surveyed wall at Y=1900.
main=survey['Main'];assert main['floors'][0]==[-3600,1900,-18,3600,5300,0]
assert survey['pitch']==list(range(92,2160,360))
lo,front,_,hi,back,_=main['floors'][0]
centres=main['windows']
lobby=[(-3008,-2752),(-266,266),(2752,3008)]
assert [(d[0],d[3]) for d in main['doors']]==lobby
for i,(l,r,d) in enumerate([(-3600,-2400,30),(-2400,-1600,80),(-1600,-500,30),(-500,500,76),(500,1600,30),(1600,2400,80),(2400,3600,30)]):
 mid=(l+r)/2
 begin(('Central' if i==3 else ('Pavilion' if i%2 else 'Ward')+str(i)),(mid,front,0),'North_Ward')
 face(0,front)
 bay=[x for x in centres if l<x<r]
 if i in (1,5):bay=[mid-223,mid,mid+223]
 if i==3:bay=[-274,0,274]
 for level in range(1,6):
  z=360*level
  windows=[(x,119 if i in (1,5) else 131 if i==3 else 134) for x in bay]
  # Unlike the old flat plaster masks, the second floor has open, unclad window apertures.
  assert all(l<x-w/2 and x+w/2<r for x,w in windows)
  window_wall(l,r,z,360,windows,d,94,194,'open' if level==1 else 'upper')
 # Lower story stays tight to the original collision wall. Preserve each connecting gallery.
 gaps=[(p,q) for p,q in lobby if p>=l and q<=r]
 start=l
 for end,newstart in gaps+[(r,r)]:
  xs=[(x,127) for x in bay if start+102<x<end-102 and abs(x)>500]
  window_wall(start,end,0,360,xs,23,88,177,'blind',iron=True)
  base(start,end,23)
  if end<r:
   slab(CL,end,newstart,3,23,253,360,.81)
   box(CS,(end+newstart)/2,22,265,newstart-end+6,17,21,.74)
  start=newstart
 for z in (362,1811):
  stringcourse(l,r,z,d,True)
 slab(AS,l,r,3,d+3,313,357,.65)
 if i%2:
  for side in [-1,1]:
   X=mid+side*((r-l)*.5-35)
   pier(X,d,382,1795,45)
   pier(X,d,1829,2136,45)
   for k in range(4):
    box(CS,X,d-12*k,304+11*k,40-4*k,19,19,.76)
  cornice(l,r,2185,d)
  slab(CL,l+24,r-24,-15,d-8,2228,2306,.91)
  slab(AS,l+12,r-12,-20,d+2,2299,2319,.77)
  for x in [l+44,r-44]:box(CS,x,d-19,2280,56,45,78,.68)
 else:
  cornice(l,r,2155,d)
  drain(-3200 if mid<-2000 else 3200 if mid>2000 else -1200 if mid<0 else 1200,d,2091)
  if i in (0,6):
   x=l+42 if i==0 else r-42
   pier(x,d,375,2100,59)
 build()
# A distinct, square clock tower with corbel course, recessed panels, concentric rings and raised Roman numerals.
begin('ClockTower',(0,front,2160),'North_Ward')
face(0,front)
slab(CL,-570,570,-738,119,2160,2770,.98)
slab(AS,-577,577,-740,141,2204,2266,.82)
for side in [-1,1]:
 for x in [side*516,side*323]:
  pier(x,119,2274,2712,78 if abs(x)>400 else 49)
 slab(CL,*sorted([side*462,side*367]),117,125,2295,2704,.53)
 box(CS,side*415,132,2683,95,20,14,.57)
 box(CS,side*415,132,2310,95,20,14,.61)
for z in [2255,2730]:
 stringcourse(-576,576,z,142,False)
cornice(-592,592,2782,150)
for z,w,y,dep,h,m in [(2781,1272,-292,925,32,CS),(2806,1242,-292,907,25,AS),(2850,987,-285,799,66,CL),(2893,1021,-285,832,24,CS),(2926,462,-296,503,51,AS),(2965,489,-296,532,31,CS)]:
 box(m,0,y,z,w,dep,h,.84)
for s in (-1,1):
 face(s*570,front,0,s)
 for y in [620,325,34]:
  at=s*y
  assert -118 < s*at < 738
  pier(at,2,2265,2725,64)
  # Edge pilasters continue around both returns.
 face(0,front)
zc=2489
ring(CL,0,zc,178,222,119,13,68,.75,.003)
ring(CS,0,zc,157,181,127,21,48,.74,.003)
ring(IR,0,zc,147,161,140,15,80,.55)
ring(CS,0,zc,141,146,148,9,80,(.71,.51,.25))
prism(CS,[(143*cos(a*pi/60),zc+143*sin(a*pi/60)) for a in range(120)],126,151,(1.,.89,.68))
ring(IR,0,zc,93,96,151,2,72,.66)
for k in range(60):
 a=pi/2-k*pi/30
 wedge(IR,0,zc,a-.009,a+.009,129 if k%5 else 124,139,151,3,.17)
# Dial reads correctly from south, with positive world X on screen left.
for k,s in enumerate(('XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI')):
 angle=k*pi/6
 def dial(x,y):
  return (-sin(angle)*y-cos(angle)*x,zc+cos(angle)*y-sin(angle)*x)
 for n,char in enumerate(s):
  x=(n-(len(s)-1)*.5)*14
  for l,r in {'X':[(-6,6),(6,-6)],'V':[(-6,0),(6,0)],'I':[(0,0)]}[char]:
   stroke(IR,*dial(x+l,122),*dial(x+r,99),152,3.55,.13)
for a,r,w in [(pi,121,6),(-13.75*pi/30,84,11)]:
 stroke(IR,-19*cos(a),zc-19*sin(a),r*cos(a),zc+r*sin(a),157,w,.11)
prism(IR,[(10*cos(k*pi/12),zc+10*sin(k*pi/12)) for k in range(24)],157,166,.39)
build()
# Main portico. No new steps in the route. Four masonry wraps reference the existing supports.
begin('Entry',(0,1290,0),'Portico')
face(0,1290)
for side in [-1,1]:
 X=side*764
 for z,h,w,k in [(18,36,93,.48),(43,14,89,.67),(60,20,85,.79),(270,17,83,.73),(286,18,94,.85),(298,9,103,.77)]:
  box(CS,X,0,z,w,w,h,k)
 box(AS,X,0,165,79,80,193,.85)
 for q in [-1,1]:box(CS,X+q*30,40,165,7,6,185,.9)
 box(AS,side*863,-238,318,41,705,50,.72)
 box(CS,side*871,-238,355,61,720,19,.85)
 # rear stone door reveals at the old inner pair
 box(AS,side*360,-525,149,69,207,287,.71)
 box(CS,side*360,-524,29,82,211,57,.61)
 box(CS,side*360,-524,271,84,214,31,.72)
for z,w,h,d,t in [(285,1776,31,99,.54),(312,1788,27,110,.86),(342,1810,32,119,.81),(363,1824,14,126,.64),(379,1832,20,138,.85)]:
 box(CS if h<30 else AS,0,d-22,z,w,49,h,t)
for k in range(-23,24):
 if abs(k)>7:box(CS,k*38,117,339,18,25,24,rnd(.53,.9))
for k in range(-10,11):
 box(AS,k*84,77,389,83.5,64,29,rnd(.57,.84))
box(CS,0,88,414,1789,65,21,.78)
# Original cast entrance name panel set above the old decorative sign.
box(IR,0,119,321,570,20,81,.36)
for z in [284,357]:box(CS,0,133,z,578,10,6,.72)
for side in [-1,1]:box(CS,side*287,133,320,8,10,79,.75)
glyphs={'C':'4160512024110410','E':'414404004040|0222','D':'000440514000','A':'002440|1131','R':'000434433302|1240','H':'0004|4044|0242','O':'103041433414031310','L':'040040','W':'0410223044'}
glyphs.update(C='4334140301103041',E='44040040|0232',D='00043443413000',R='00043443423202|1240',O='103041433414030110',A='002440|1232',W='0410223044')
for i,ch in enumerate('CEDAR HOLLOW'):
 for line in glyphs.get(ch,'').split('|'):
  p=[((5.5-i)*42-(int(line[k])-2)*6,303+int(line[k+1])*8.8) for k in range(0,len(line),2)]
  for q,r in zip(p,p[1:]):stroke(CS,*q,*r,130,4.9,(.97,.81,.56))
build()
# The north return follows all 108 surveyed bays. No new doors or windows punched through the original fabric.
begin('NorthReturn',(0,back,0),'Returns');face(0,back,-1,0)
for k in range(6):
 window_wall(-3600,3600,k*360,360,[(x,154) for x in centres],30,95,192,'open' if k<2 else 'upper')
base(-3600,3600,30)
for z in (360,1810):stringcourse(-3600,3600,z,30,True)
for x in [-3200,-1200,1200,3200]:drain(x,30,2078)
cornice(-3600,3600,2155,30)
build()
for side,key in ((-1,'West'),(1,'East')):
 begin(key+'Return',(side*3600,3600,0),'Returns');face(side*3600,3600,0,side)
 for k in range(6):
  window_wall(-1730,1730,k*360,360,[(x,142) for x in range(-1400,1401,400)],30,94,191,'blind')
 base(-1730,1730,30)
 for z in (360,1810):stringcourse(-1730,1730,z,30,True)
 for x in [-1668,-800,800,1668]:pier(x,30,380,2090)
 cornice(-1730,1730,2155,30)
 build()
# Roof, returns, and raised capstones inside the existing roof projection
begin('Coping',(0,3600,2160),'Returns');face(0,3600)
box(IR,0,0,2188,7205,3404,6,.44)
for s in (-1,1):
 box(AS,s*1999,1644,2260,787,102,86,.84)
 box(CS,s*1999,1644,2309,816,139,21,.75)
 for x in [s*1624,s*2366]:box(AS,x,1675,2249,43,269,89,.77)
build()
def low_cap(l,r,d,z=363):
 for h,w,s,m,t in [(-38,4,23,AS,.76),(-23,9,10,CS,.54),(-12,16,12,CS,.84),(-1,10,10,IR,.68),(11,18,16,CS,.75),(27,5,17,CL,.9),(40,13,11,CS,.88)]:
  slab(m,l-w*.45,r+w*.45,-7,d+w,z+h-s*.5,z+h+s*.5,t)
 for j in range(int(l+20),int(r),62):box(CS,j,d+7,z-34,24,18,21,.66)
def worn(x,z,d,wide=7):
 # Broken lime reveal with individual toothed brick ends. Erosion is local to the splash zone.
 for row in range(9):
  amount=min(wide,1+min(row,8-row)*2+rng.choice([0,1,2]))
  off=rng.choice([-10,0,10])
  for n in range(amount):
   if rng.random()<.18:continue
   xx=x+(n-amount/2)*22.5+off
   a=z+row*7.5
   p=rnd(1,4.2)
   prism(CL,[(xx,a+.25),(xx+18,a+.3),(xx+21.5,a+p),(xx+21.2,a+6.7),(xx+p,a+6.8),(xx,a+5.2)],d-.4,d+rnd(.36,1.38),rnd(.49,.86))
   if rng.random()<.2:
    prism(CS,[(xx,a),(xx+11,a+1),(xx+7,a+4),(xx+2,a+5)],d+1,d+1.7,rnd(.44,.71))
 for k in range(4):
  xx=x+rnd(-42,42);zz=z+rnd(0,40)
  for i in range(4):
   tx=xx+rnd(-6,7);tz=zz+rnd(6,15)
   stroke(IR,xx,zz,tx,tz,d-.46,rnd(.46,1.15),.43)
   xx,zz=tx,tz
for side,room,wing in [(-1,'Clinic','West'),(1,'Workshop','East')]:
 data=survey[room];windows=data['windows']
 l=data['floors'][0][0];r=data['floors'][0][3] if side<0 else data['floors'][1][3]
 end=data['floors'][0][4]
 assert (r-l,end*2)==((4200,1800) if side<0 else (4600,2400))
 door=data['doors'][0];assert door[1:3]==[-161,230] and door[4]==161
 begin(wing+'Wing',((l+r)/2,0,0),'Cloisters')
 face(0,-end)
 window_wall(l,r,0,345,[(x,176) for x in windows],29,94,173,'open',iron=True)
 base(l,r,29);low_cap(l,r,29)
 for x in [l+53,(l+r)/2,r-53]:pier(x,29,72,309,51)
 for x in [windows[i]+(r-l)/20 for i in (1,6,8)]:drain(x,29,304)
 worn(windows[2]+194,82.5,29)
 # Back of wing, leave the site of the original north link completely clear.
 face(0,end,-1,0)
 at=-side*2880
 for p,q in [(-r,at-302),(at+302,-l)]:
  if q<=p:continue
  xx=int((q-p)/384)
  window_wall(p,q,0,345,[(p+(j+.5)*(q-p)/xx,139) for j in range(xx)],24,88,179,'blind')
  base(p,q,24)
 low_cap(-r,-l,24)
 # Outer gable
 edge=l if side<0 else r
 face(edge,0,0,side)
 n=4 if side<0 else 6
 window_wall(-end-25,end+25,0,345,[((j+.5)*end*2/n-end,149) for j in range(n)],23,88,179,'blind')
 base(-end-25,end+25,23);low_cap(-end-25,end+25,23)
 face(0,0)
 box(IR,(l+r)/2,0,361,r-l,2*end,5,.52)
 build()
 # Main portals face the original central path. Do not cover room signage over the doors.
 begin(wing+'Portal',(side*2400,0,0),'Cloisters')
 face(side*2400,0,0,-side)
 for s in [-1,1]:
  p,q=sorted((s*161,s*(end+29)))
  mid=(p+q)/2
  count=2 if side<0 else 3
  window_wall(p,q,0,344,[(p+(q-p)*(i+.5)/count,131) for i in range(count)],21,86,176,'blind',iron=True)
  base(p,q,21,59)
  for x in [s*199,s*(end-8)]:pier(x,22,56,318,49)
  # Rusticated banding ends before the door sweep.
  for k in range(7):
   box(AS,s*190,34,18+k*34,54 if k<6 else 56,18,33.4,rnd(.61,.9))
  box(CS,s*195,22,248,68,33,22,.76)
  drain(s*(end-67),19,304)
  worn(s*(end-139),75,21,4)
 # Central recess protects the old sign at 236.5 .. 261.5, existing doorway 322 wide.
 slab(CL,-161,161,2,21,269,345,.88)
 box(CS,0,24,282,460,29,19,.8)
 for j in range(-7,8):
  box(CS,j*29,31,302,16,27,18,.67)
 box(CS,0,20,321,473,56,20,.86)
 low_cap(-end-28,end+28,24)
 build()
 # Masonry parapets and piers placed on the original 24 cm parapet and original pier centres.
 left,y,_,right,stop,_=data['floors'][-1]
 assert stop==1900 and right-left==580
 begin(wing+'Gallery',((left+right)*.5,y,0),'Cloisters')
 for s,X in [(-1,left),(1,right)]:
  face(X,y,0,s)
  p,q=sorted([0,s*(stop-y)])
  slab(CL,p,q,-10,16,0,98,.81);base(p,q,14,30)
  slab(CS,p,q,-17,20,95,102,.83)
  slab(CL,p,q,-10,15,307,355,.89)
  low_cap(p,q,17,364)
  for yy in (y+36,1510,1864):
   at=s*(yy-y)
   box(CL,at,0,201,37,33,211,.91)
   box(AS,at,0,112,45,38,25,.74)
   box(CS,at,0,292,47,39,20,.89)
   box(CS,at,0,307,59,41,11,.85)
 face(0,0)
 box(IR,(right+left)*.5,-(y+stop)*.5,347,580,stop-y,6,.46)
 build()
# Structural references are explicitly non-exportable. Use only the audited boxes at route interfaces.
begin('OpeningReference',(0,0,0),'Reference_only')
face(0,0)
for key in ['Main','Clinic','Workshop']:
 for x0,y0,z0,x1,y1,z1 in survey[key]['doors']+survey[key]['floors']:
  slab(AS,x0,x1,-y1,-y0,z0,z1)
for x0,y0,z0,x1,y1,z1 in survey['porch']:slab(AS,x0,x1,-y1,-y0,z0,z1)
reference=build(True)
obs=[ob for ob in scene.objects if ob!=reference]
for ob in obs:scene.collection.children[ob.users_collection[0].name].objects.unlink(ob)
save('CollisionReference')
for ob in obs:scene.collection.children[manifest['meshes'][ob.name]['group']].objects.link(ob)
b.data.objects.remove(reference,do_unlink=True)
scene.collection.children.unlink(b.data.collections['Reference_only'])
for ob in obs:
 bevel=ob.modifiers.new('Hand dressed edges','BEVEL')
 bevel.width=.008;bevel.segments=3;bevel.limit_method='ANGLE';bevel.harden_normals=True;bevel.use_clamp_overlap=True
 ob.modifiers.new('Planar highlights','WEIGHTED_NORMAL')
save('High')
for ob in obs:ob.modifiers.clear()
save('Game')
for ob in obs:
 b.ops.object.select_all(action='DESELECT')
 b.context.view_layer.objects.active=ob;ob.select_set(True)
 ob.location=(0,0,0)
 md=ob.modifiers.new('Triangulate for FBX','TRIANGULATE')
 b.ops.object.modifier_apply(modifier=md.name)
 ob.data.transform(Matrix.Rotation(math.pi,4,'Z'));ob.data.update()
 key=ob.name
 assert len(ob.data.polygons)==manifest['meshes'][key]['triangles']
 assert 'FINISHED' in b.ops.export_scene.fbx(filepath=str(export/(key+'.fbx')),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE',use_mesh_modifiers=False,bake_anim=False,embed_textures=False,path_mode='STRIP',colors_type='SRGB')
with (export/'Hospital06.json').open('x') as fp:json.dump(manifest,fp,indent=2)
print('ARCH_OK',len(obs),sum(row['triangles'] for row in manifest['meshes'].values()))
