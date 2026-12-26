"""Cedar Hollow | independent south court lighting study. Run with Blender 4.5.3.
Input: frozen CH06_High.blend. Output: new self-contained lighting file only.
The camera dressing never enters the UE import path.
"""
import bpy as b, json, random, sys, math, time, hashlib
from pathlib import Path
from math import sin, cos, pi, radians
from mathutils import Vector as V
args=sys.argv[sys.argv.index('--')+1:]
source=Path(args[0]).resolve()
target=Path(args[1]).resolve()
assert source.is_file() and target.suffix=='.blend' and not target.exists()
expected=hashlib.sha256(source.read_bytes()).hexdigest()
assert expected=='4f9a355d8b38b7573f3f4214b5d3a3ad18debbc2655e98280c48679991df3dd4'
target.parent.mkdir(parents=True,exist_ok=True)
b.ops.wm.open_mainfile(filepath=str(source))
sc=b.context.scene
assert len(sc.objects)==19 and sc.unit_settings.scale_length==1 and sc.unit_settings.system=='METRIC'
b.context.preferences.filepaths.save_version=0
rand=random.Random(2841); u=rand.uniform; choice=rand.choice
for o in sc.objects:
 o.pass_index=1
 # No global bevel clamp. A small moulding must not suppress the highlight of the whole ward.
 o.modifiers[0].width=.0032
 o.modifiers[0].segments=2
 o.modifiers[0].use_clamp_overlap=False
def group(name):
 global co
 co=b.data.collections.new(name)
 sc.collection.children.link(co)
def obj(name,data):
 ob=b.data.objects.new(name,data)
 co.objects.link(ob)
 return ob
def node(nt,name,x,y):
 n=nt.nodes.new('ShaderNode'+name);n.location=(x,y);return n
def plug(nt,dst,value):
 if isinstance(value,b.types.NodeSocket):nt.links.new(value,dst)
 else:dst.default_value=value
def calc(nt,x,y,op,a,c):
 n=node(nt,'Math',x,y);n.operation=op
 plug(nt,n.inputs[0],a);plug(nt,n.inputs[1],c);return n.outputs[0]
def ramp(nt,x,y,src,stops):
 n=node(nt,'ValToRGB',x,y);r=n.color_ramp;r.interpolation='EASE'
 r.elements.remove(r.elements[1])
 for i,(pos,color) in enumerate(stops):
  e=r.elements.new(pos) if i else r.elements[0];e.position=pos;e.color=(*color,1)
 plug(nt,n.inputs[0],src);return n.outputs[0]
def mix(nt,x,y,f,a,c,blend='MIX'):
 n=node(nt,'MixRGB',x,y);n.blend_type=blend
 for i,v in enumerate((f,a,c)):plug(nt,n.inputs[i],v)
 return n.outputs[0]
def noise(nt,x,y,vec,k,detail=4.,rough=.62,warp=0):
 n=node(nt,'TexNoise',x,y)
 for name,val in [('Vector',vec),('Scale',k),('Detail',detail),('Roughness',rough),('Distortion',warp)]:plug(nt,n.inputs[name],val)
 return n.outputs[0]
def scale(nt,x,y,vec,factor):
 n=node(nt,'VectorMath',x,y);n.operation='MULTIPLY';plug(nt,n.inputs[0],vec);n.inputs[1].default_value=factor
 return n.outputs[0]
def paint(label,rgb,rough=.62,metal=0,lit=None):
 m=b.data.materials.new('CH07_'+label);m.use_nodes=True
 nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*rgb,1)
 p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if lit:
  p.inputs['Emission Color'].default_value=(*lit[0],1);p.inputs['Emission Strength'].default_value=lit[1]
 return m
def bump(nt,p,fac,amp,dist,x=-480,y=-480):
 n=node(nt,'Bump',x,y);n.inputs[0].default_value=amp;n.inputs[1].default_value=dist
 plug(nt,n.inputs['Height'],fac)
 if p.inputs['Normal'].is_linked:plug(nt,n.inputs['Normal'],p.inputs['Normal'].links[0].from_socket)
 plug(nt,p.inputs['Normal'],n.outputs[0])
# Preserve scanned UV scale. Add non-repeating rain wash, soft soot and pitted surfaces, in metres.
for k in ('Clay','Ashlar','Cast','Pane','Iron'):
 m=b.data.materials['M_CH06_'+k];nt=m.node_tree
 p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 src=p.inputs['Base Color'].links[0].from_socket
 for n in nt.nodes:n.location.x-=1100 if n.type not in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL') else 0
 pos=node(nt,'NewGeometry',-2280,-1080).outputs['Position']
 wash=noise(nt,-1610,-950,scale(nt,-1940,-895,pos,(1,1,.115)),2.15,6,.61,.22)
 age=noise(nt,-1640,-1300,pos,.36,6,.73)
 dark=ramp(nt,-1200,-965,wash,[(.23,(.32,.29,.26)),(.42,(.55,.57,.56)),(.6,(.93,.96,.99)),(.73,(1.,.96,.88))])
 dust=ramp(nt,-1210,-1340,age,[(.26,(.29,.33,.38)),(.48,(.73,.77,.86)),(.62,(1,.94,.83)),(.76,(1.12,1.06,.98))])
 col=mix(nt,-760,480,.69,src,dark,'MULTIPLY')
 col=mix(nt,-480,460,.68,col,dust,'MULTIPLY')
 plug(nt,p.inputs['Base Color'],col)
 if k=='Pane':
  p.inputs['Coat Weight'].default_value=.256;p.inputs['Coat Roughness'].default_value=.172
  plug(nt,p.inputs['Roughness'],calc(nt,-360,-227,'MULTIPLY',wash,.37))
 else:
  pores=noise(nt,-1050,-1790,pos,105,2,.65)
  bump(nt,p,pores,.23,.00105,-110,-400)
  p.inputs['Coat Weight'].default_value=.065 if k=='Clay' else .11
  p.inputs['Coat Roughness'].default_value=.36
stone=paint('Limestone',(.18,.16,.13))
soil=paint('Black earth',(.027,.03,.019))
iron=paint('Blackened bronze',(.036,.041,.038),.33,.74)
collar=paint('Burnished brass',(.14,.085,.044),.44,.66)
warm=paint('Gas lamp',(.86,.45,.141),.25,0,((1,.39,.095),4.8))
ice=paint('Window cavity',(.009,.014,.021),.83)
bark=paint('Riven oak',(.058,.047,.04),.85)
grass=[paint('Field_%d'%i,c) for i,c in enumerate([(.15,.127,.047),(.045,.047,.018),(.215,.14,.061),(.10,.079,.026)])]
leaves=[paint('October_%d'%i,c,.56) for i,c in enumerate([(.26,.092,.021),(.39,.135,.042),(.21,.11,.032),(.411,.25,.09),(.118,.042,.013),(.102,.081,.016),(.045,.052,.017)])]
for m in [stone,bark,soil,iron]:
 nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
 pos=node(nt,'NewGeometry',-1770,-830).outputs['Position']
 vec=scale(nt,-1510,-320,pos,(1,1,.17 if m==bark else .92))
 tex=noise(nt,-1190,-230,vec,12,5,.73,1)
 col=ramp(nt,-925,210,tex,[(.17,(.18,.15,.12)),(.42,(.46,.39,.35)),(.74,(1.23,1.08,.89))])
 plug(nt,p.inputs['Base Color'],mix(nt,-515,340,.9,p.inputs['Base Color'].default_value[:],col,'MULTIPLY'))
 bump(nt,p,tex,.56,.031 if m==bark else .009)
# Broken wet pavement, very shallow reflecting pools. The same roughness mask suppresses microrelief.
road=paint('Rain cut asphalt',(.12,.12,.12))
nt=road.node_tree;p=nt.nodes.get('Principled BSDF')
pos=node(nt,'NewGeometry',-2030,-850).outputs['Position']
macro=noise(nt,-1760,350,pos,.517,6,.56,.23)
fine=noise(nt,-1680,-136,pos,42,3,.69)
grit=noise(nt,-1670,-530,pos,173,2,.61)
tide=ramp(nt,-1210,60,macro,[(.396,(.12,)*3),(.435,(.41,)*3),(.468,(.72,)*3),(.525,(1,)*3)])
aggregate=ramp(nt,-1130,389,fine,[(.28,(.017,.017,.014)),(.42,(.063,.062,.056)),(.64,(.117,.119,.112)),(.79,(.31,.317,.29))])
plug(nt,p.inputs['Base Color'],mix(nt,-630,430,.78,aggregate,tide,'MULTIPLY'))
rough=calc(nt,-604,230,'MULTIPLY',tide,.48)
plug(nt,p.inputs['Roughness'],calc(nt,-366,160,'ADD',rough,.049))
p.inputs['Coat Weight'].default_value=.13;plug(nt,p.inputs['Coat Roughness'],rough)
h=calc(nt,-897,-490,'ADD',fine,calc(nt,-1240,-650,'MULTIPLY',grit,.61))
bump(nt,p,calc(nt,-645,-620,'MULTIPLY',tide,h),.56,.0095,-363,-536)
# Batch static geometry by semantic object to keep BVH setup short.
def start():
 global vs,fs,idx,slots
 vs=[];fs=[];idx=[];slots=[]
def add(mat,verts,faces):
 if mat not in slots:slots.append(mat)
 k=len(vs);vs.extend(verts);idx.extend([slots.index(mat)]*len(faces))
 fs.extend([tuple(k+i for i in face) for face in faces])
def finish(name,index,bev=0):
 me=b.data.meshes.new(name);me.from_pydata(vs,[],fs)
 for mat in slots:me.materials.append(mat)
 me.polygons.foreach_set('material_index',idx)
 me.update();ob=obj(name,me);ob.pass_index=index
 if bev:
  mod=ob.modifiers.new('Worn edges','BEVEL');mod.width=bev;mod.segments=2
 print('GEO',name,len(fs),flush=True)
 return ob
def box(mat,x,y,z,w,d,h):
 add(mat,[(x+a*w/2,y+e*d/2,z+j*h/2) for j in [-1,1] for a,e in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def rod(m,a,c,ra,rb,n=8):
 if m==bark:
  ra*=.825;rb*=.83
  n=20 if ra>.17 else 12 if ra>.068 else n
 a=V(a);c=V(c);z=(c-a).normalized()
 x=z.orthogonal().normalized();y=z.cross(x)
 if m==bark:
  a-=z*ra*.52;c+=z*rb*.52
 ring=[(x*cos(2*pi*i/n)+y*sin(2*pi*i/n))*(1+.103*sin(i*3.25) if m==bark and n>7 else 1) for i in range(n)]
 add(m,[a+ra*o for o in ring]+[c+rb*o for o in ring],[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]+[tuple(reversed(range(n))),tuple(range(n,n*2))])
def taper(mat,x,y,z0,z1,a,c,n=12):rod(mat,(x,y,z0),(x,y,z1),a,c,n)
group('07 | Wet court')
start()
box(soil,0,0,-.19,260,270,.28)
box(ice,0,39,6,71,1,12.02)
box(ice,0,24,1.48,6,.5,3.1)
box(ice,-34,0,1.6,.35,22,3.3)
box(ice,34,0,1.6,.35,17,3.3)
box(ice,0,36,3.51,71.5,32,.19)
box(ice,0,36,7.06,71.6,33,.17)
finish('Interior shadow cards',6)
start()
for j in range(25):
 for i in range(5):
  box(road,(i-2)*1.64,-68+2*j, -.078+u(-.002,.001),1.634,1.994,.155)
for i in range(24):
 for j in range(19):box(road,2*i-23,2*j-18,-.082,1.99,1.99,.16)
for s in [-1,1]:
 for k in range(49):box(stone,s*4.17,-67.5+k,.006,.18,.984,.155)
for k in range(52):
 a=pi*k/26;x=3*cos(a);y=3*sin(a)
 taper(stone,x,y,-.025,.20,.208,.19,7)
finish('Rain pavement | granite kerbs',2,.009)
def light(name,kind,loc,energy,rgb,size,aim=None):
 data=b.data.lights.new(name,kind);data.energy=energy;data.color=rgb
 ob=obj(name,data);ob.location=loc
 if kind=='SUN':data.angle=size
 elif kind=='AREA':data.shape='DISK';data.size=size
 else:data.shadow_soft_size=size
 if aim:ob.rotation_euler=(V(aim)-V(loc)).to_track_quat('-Z','Y').to_euler()
 return ob
group('07 | Avenue practicals')
start()
for side in [-1,1]:
 for i in range(5):
  x,y=side*4.54,-57.3+8.25*i
  for z,t,r,s in [(0,.12,.31,.31),(.12,.17,.27,.24),(.17,.23,.25,.25),(.23,.31,.215,.19),(.31,.88,.185,.137),(.88,.94,.162,.15),(.94,1.12,.145,.089),(1.12,2.98,.085,.058),(2.98,3.11,.08,.091),(3.11,3.26,.084,.173),(3.26,3.33,.20,.22),(3.91,3.96,.335,.35),(3.96,4.22,.36,.065),(4.22,4.32,.07,.026),(4.32,4.395,.05,.001)]:
   taper(iron,x,y,z,t,r,s,6 if z>=3.26 else 14)
  for z,r in [(.16,.25),(.78,.163),(.9,.17),(1.16,.11),(2.86,.086),(3.14,.119),(3.33,.23),(3.917,.359)]:
   taper(collar,x,y,z,z+.026,r,r)
  for k in range(6):
   c=cos(k*pi/3);s=sin(k*pi/3)
   rod(iron,(x+.22*c,y+.22*s,3.29),(x+.337*c,y+.337*s,3.94),.017,.022)
  taper(warm if (side,i)!=(-1,4) else ice,x,y,3.33,3.915,.195,.307,6)
  if i>=2 and (side,i)!=(-1,4):light('Tungsten_%s_%s'%(side,i),'POINT',(x,y-.253,3.216),124,(1,.47,.155),.365)
finish('Cast iron lamps',3)
group('07 | October garden')
def leaf(mat,v,w,h,angle,tilt):
 a=V((cos(angle)*w,sin(angle)*w,h*tilt))
 c=V((-sin(angle)*h*.51,cos(angle)*h*.51,h*tilt*.2))
 add(mat,[v-a,v-c,v+a,v+c],[(0,1,2,3)])
start()
for side in [-1,1]:
 for i in range(6900):
  x=side*(4.28+rand.random()**1.8*10);y=u(-53,-19)
  z=u(.16,.49);v=V((x,y,-.05))
  m=choice(grass)
  for k in range(4):
   h=z*u(.55,1.01)
   l=V((u(-.019,.019),u(-.018,.018),0))
   p=v+V((u(-.28,.28),u(-.20,.20),h))
   add(m,[v-l,v+l,p],[(0,1,2)])
 for j in range(2600):
  x=side*(4.09-4.09*rand.random()**4);y=u(-51,-17)
  v=V((x,y,u(.004,.014)))
  leaf(choice(leaves[:5]),v,u(.034,.079),u(.031,.085),u(0,6.28),u(-.1,.17))
finish('Russet leaves and sedges',4)
def oak(pos,H,seed,amount=1):
 start();rand.seed(seed)
 o=V(pos);h=H
 p=o
 for i in range(9):
  a=2*pi*i/9
  v=o+V((h*.047*cos(a),h*.045*sin(a),h*(.024+.009*sin(i*21))))
  rod(bark,o+V((0,0,h*(.069+.028*cos(i*5)))),v,h*.021,h*.015,8)
  rod(bark,v,o+V((h*.106*cos(a+.23),h*.088*sin(a+.23),-.12)),h*.016,h*.004,7)
 knots=[]
 for i in range(9):
  q=p+V((h*u(-.012,.012),h*u(-.01,.01),h*.065))
  rod(bark,p,q,h*(.046-.0029*i),h*(.043-.0029*i),11)
  knots.append(q);p=q
 def branch(p,d,mag,level,r):
  vec=V(d).normalized()
  for step in range(3):
   tip=p+(vec+V((u(-.28,.28),u(-.27,.27),u(-.21,.24))))*(mag/3)
   rod(bark,p,tip,r*(1-step*.16),r*(.85-step*.16),6 if level>=2 else 4)
   p=tip
   if step==1 and level>=2 and rand.random()>.24:
    q=V((u(-1,1),u(-1,1),u(.13,.97)))
    branch(p,vec+q*1.17,mag*.48,level-1,r*.33)
  if level:
   for i in range(2 if level!=2 or rand.random()<.69 else 3):
    branch(p,vec*.74+V((u(-1,1),u(-1,1),u(-.45,1))),mag*u(.51,.795),level-1,r*u(.42,.59))
  else:
   hue=choice([0,1,2,2,3,4,5] if seed==88 else [0,0,2,2,4,5,6])
   r0=h*.021
   for j in range(int(amount*u(8,21))):
    v=p+V((rand.gauss(0,r0),rand.gauss(0,r0),rand.gauss(0,r0*.66)))
    leaf(leaves[hue if j%4 else rand.randrange(7)],v,u(.043,.111),u(.06,.169),u(0,6.28),u(-1,1))
 for j in range(16):
  a=j*2.4+u(-.44,.44);dir=(cos(a),sin(a),u(.23,1.33))
  branch(knots[3+j//3],dir,h*u(.14,.24),4 if seed==88 else 3,h*u(.009,.02))
 for j in range(4):branch(p,(u(-.57,.57),u(-.5,.5),1),.21*h,3,h*.008)
 ob=finish('Oak_%s'%seed,4)
 for poly in ob.data.polygons:
  if poly.material_index==0 and poly.loop_total==4:poly.use_smooth=True
 return ob
oak((0,0,-.05),13.9,88,1.78)
for s in [-1,1]:
 for j,y in enumerate([-39.7,-30.2,-21.6,-10.1,10.6]):
  tree=oak((s*u(12.2,15.71),y,-.09),u(11.1,15.3),135+s*(j+1),1.25)
# A broken line of distant conifers carries the silhouette past both wing ends.
pine=paint('Pine silhouette',(.027,.046,.049))
start()
for i in range(222):
 x=u(-114,114);y=u(55,94);h=u(6,12)+2*sin(x/12)
 taper(pine,x,y,-1,h,.16,.015,6)
 for t in range(125):
  a=2.4*t;z=h*(.1+t/141);radius=(h-z)*u(.16,.28)
  v=V((x,y,z));p=V((cos(a),sin(a),0))*radius
  edge=V((-sin(a),cos(a),0))*radius*.37
  add(pine,[v+V((0,0,radius*.49)),v+p*.65+edge,v+p,v+p*.65-edge,v-V((0,0,radius*.38))],[(0,1,2),(0,2,3),(1,4,2),(2,4,3)])
finish('Distant tree line',5)
# Sky with a soft band of cloud light under the rain front. Sun stays on camera right.
group('07 | Light and negative fill')
world=sc.world=b.data.worlds.new('Southwest rain light');world.use_nodes=True
nt=world.node_tree;bg=nt.nodes.get('Background');bg.inputs[1].default_value=.59
direction=node(nt,'TexCoord',-1850,0).outputs['Generated']
sep=node(nt,'SeparateXYZ',-1570,480);plug(nt,sep.inputs[0],direction)
z=sep.outputs['Z']
sky=ramp(nt,-1170,560,z,[(.0,(1.14,.95,.75)),(.075,(1.91,1.38,.93)),(.22,(.84,.86,.96)),(.51,(.34,.437,.55)),(.91,(.21,.25,.36))])
weather=noise(nt,-1200,-125,scale(nt,-1570,-85,direction,(1.,1.,3.68)),2.57,7,.595,.28)
bank=ramp(nt,-910,-120,weather,[(.19,(.21,.23,.32)),(.38,(.29,.38,.54)),(.52,(.7,.76,.85)),(.67,(1.05,1.03,.98)),(.85,(1.6,1.33,1.01))])
cloud=mix(nt,-604,92,1.,sky,bank,'MULTIPLY')
plug(nt,bg.inputs[0],cloud)
world.mist_settings.start=9;world.mist_settings.depth=123;world.mist_settings.falloff='LINEAR'
light('Last break in the storm','SUN',(81,-37,31),2.08,(1,.686,.432),.133,(0,14,11))
light('Blue open sky','AREA',(-17,0,29),3470,(.57,.74,1.),22,(0,18,10))
light('Evening edge','AREA',(5,14,17),4600,(1,.565,.255),15,(0,-4,6))
group('07 | Lenses')
def camera(name,pos,aim,lens,shift,fstop):
 c=b.data.cameras.new(name);ob=obj(name,c)
 ob.location=pos;ob.rotation_euler=(V(aim)-V(pos)).to_track_quat('-Z','Y').to_euler()
 c.lens=lens;c.clip_end=900;c.sensor_width=36;c.shift_y=shift
 c.dof.use_dof=bool(fstop);c.dof.focus_distance=(V(aim)-V(pos)).length
 c.dof.aperture_fstop=fstop or 8;c.dof.aperture_blades=9
 return ob
cam=camera('01 | Storm court',(0,-44.2,1.56),(0,18,6.57),27.7,.068,8)
camera('02 | CH06 comparison',(0,-57,6.2),(0,19,12.5),33,0,0)
camera('03 | Bell tower',(-9,-7,16),(0,18,23.1),53,0,8)
camera('04 | Masonry',(-14,4.65,8.3),(-19.8,18.7,11.95),64,0,7.1)
sc.camera=cam;sc.render.engine='CYCLES'
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=.18;sc.display_settings.display_device='sRGB'
sc.cycles.use_adaptive_sampling=True;sc.cycles.samples=48;sc.cycles.adaptive_min_samples=8;sc.cycles.adaptive_threshold=.024
sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
sc.cycles.denoising_prefilter='ACCURATE';sc.cycles.preview_samples=12
sc.cycles.filter_width=1.07;sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=3;sc.cycles.glossy_bounces=3
sc.cycles.caustics_reflective=False;sc.cycles.caustics_refractive=False
sc.cycles.sample_clamp_indirect=6;sc.cycles.use_auto_tile=True;sc.cycles.tile_size=1024
sc.cycles.device='GPU';sc.cycles.seed=67
sc.render.resolution_x=3840;sc.render.resolution_y=2016;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER'
sc.render.image_settings.color_depth='16';sc.render.image_settings.exr_codec='ZIP'
sc.render.filepath='//Frames/CH07_####'
sc.render.use_compositing=True;sc.render.use_overwrite=False
sc.render.compositor_device='CPU'
vl=sc.view_layers[0];vl.name='Court'
for k in ('z','mist','normal','diffuse_direct','diffuse_indirect','diffuse_color','glossy_direct','glossy_indirect','glossy_color','emit','environment','ambient_occlusion','object_index','cryptomatte_object','cryptomatte_material'):
 setattr(vl,'use_pass_'+k,True)
vl.pass_cryptomatte_depth=4;vl.cycles.denoising_store_passes=True;vl.cycles.pass_debug_sample_count=True
sc.use_nodes=True;nt=sc.node_tree;nt.nodes.clear()
def comp(kind,label,x,y):
 n=nt.nodes.new('CompositorNode'+kind);n.location=(x,y);n.name=n.label=label;n.width=208;return n
rl=comp('RLayers','01 | Scene linear',-1050,170)
fac=comp('Math','02 | Range haze',-766,-188);fac.operation='MULTIPLY';fac.inputs[1].default_value=.188
plug(nt,fac.inputs[0],rl.outputs['Mist'])
air=comp('MixRGB','03 | Thin blue air',-473,106);plug(nt,air.inputs[0],fac.outputs[0]);plug(nt,air.inputs[1],rl.outputs['Image'])
air.inputs[2].default_value=(.134,.166,.198,1)
grade=comp('ColorBalance','04 | Amber on slate',-157,150)
grade.lift=(.989,1.0,1.015);grade.gamma=(1.,1.004,1.01);grade.gain=(1.036,1.014,.995)
plug(nt,grade.inputs['Image'],air.outputs[0])
glow=comp('Glare','05 | Practical halation',360,170)
glow.glare_type='FOG_GLOW';glow.quality='HIGH'
for k,v in [('Threshold',2.15),('Strength',.135),('Size',.33)]:glow.inputs[k].default_value=v
plug(nt,glow.inputs[0],grade.outputs[0])
end=comp('Composite','06 | Print to AgX',680,184);plug(nt,end.inputs[0],glow.outputs[0])
for scr in b.data.screens:
 for a in scr.areas:
  if a.type=='VIEW_3D':
   a.spaces.active.region_3d.view_perspective='CAMERA'
   a.spaces.active.overlay.show_overlays=False
   a.spaces.active.clip_end=900
sc['CH07_Input']=expected;sc['CH07_Usage']='F12 | 3840 x 2016 multilayer EXR. Ctrl+B to set a camera region; Ctrl+Alt+B clears it.'
assert all(im.packed_file for im in b.data.images if im.source=='FILE' and im.users>0 and im.type=='IMAGE')
assert 'FINISHED' in b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
print('CINEMA_OK',target,len(sc.objects),len(b.data.images),flush=True)
