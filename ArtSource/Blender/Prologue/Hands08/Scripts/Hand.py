"""Build Mercer's right hand, four contact poses and a split copy of the PR01 phone.
Blender 4.5 LTS --background --factory-startup --python-exit-code 1 --python Hand.py -- PR01_Game.blend NEW_DIRECTORY
"""
import bpy as b, bmesh, math, sys, json
from pathlib import Path
from math import pi, sin, cos, sqrt, exp, atan2, radians as rad
from mathutils import Vector as V, Matrix
import numpy as np

src,out=map(lambda s:Path(s).resolve(),sys.argv[sys.argv.index('--')+1:])
assert src.is_file() and not out.exists()
out.mkdir(parents=True)
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=1
def active(obj):
    b.ops.object.select_all(action='DESELECT')
    b.context.view_layer.objects.active=obj
    obj.select_set(True)
def edit(obj,op):
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    op(bm)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
def fbx(name,ob,rig=None):
    active(ob)
    if rig:rig.select_set(True)
    assert 'FINISHED' in b.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,
        object_types={'ARMATURE','MESH'},global_scale=1,apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_NONE' if rig else 'FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',
        mesh_smooth_type='FACE',use_mesh_modifiers=False,bake_anim=False,embed_textures=False,
        colors_type='SRGB',add_leaf_bones=False,path_mode='STRIP')
# Reuse the UVs and texture of the original phone. The two caps, rings and grip are disconnected islands.
with b.data.libraries.load(str(src),link=False) as (data,loaded):
    loaded.objects=['SM_CH_PR01_DeskPhone']
phone=loaded.objects[0]
def split(bm,take):
    left=set(bm.verts);discard=[];count=0
    while left:
        island={left.pop()};q=list(island)
        while q:
            for e in q.pop().link_edges:
                for p in e.verts:
                    if p in left:left.remove(p);island.add(p);q.append(p)
        receiver=(len(island) in (168,192,306) and max(p.co.z for p in island)>.078
                  and min(p.co.y for p in island)>.015)
        if receiver:count+=1
        if receiver!=take:discard.extend(island)
    assert count==5,count
    bmesh.ops.delete(bm,geom=discard,context='VERTS')
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
for take,name in enumerate(('SM_FP08_Cradle','SM_FP08_Receiver')):
    obj=b.data.objects.new(name,phone.data.copy());sc.collection.objects.link(obj)
    edit(obj,lambda bm:split(bm,bool(take)))
    obj.data.transform(Matrix.Rotation(pi,4,'Z'));obj.data.update()
    fbx(name,obj)
    b.data.objects.remove(obj,do_unlink=True)
b.data.objects.remove(phone,do_unlink=True)
b.data.orphans_purge(do_recursive=True)

# Coordinates are in gameplay centimetres from the wrist. Mirror Y into Blender space.
def loft(name,rings,kind,n=24,roll=0):
    vertices=[];faces=[]
    for i,(x,y,z,w,h) in enumerate(rings):
        for j in range(n):
            a=2*pi*j/n
            r=1
            if kind=='sleeve':
                r+=.028*sin(a*7+.22*x)+.034*sin(3*a-.6*x)+.044*cos(a*2+1.66*x)
            yy=w*r*cos(a);zz=h*r*sin(a)
            vertices.append((x*.01,-(y+yy*cos(roll)-zz*sin(roll))*.01,(z+zz*cos(roll)+yy*sin(roll))*.01))
            if i:
                u=(i-1)*n+j;v=(i-1)*n+(j+1)%n
                faces.append((u,v,v+n,u+n))
    faces.extend([tuple(range(n)),tuple(range(len(vertices)-n,len(vertices)))])
    me=b.data.meshes.new(name)
    me.from_pydata(vertices,[],faces);me.update()
    ob=b.data.objects.new(name,me);sc.collection.objects.link(ob)
    ob['part']=kind
    edit(ob,lambda bm:bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)))
    return ob
def join(group):
    active(group[0])
    for ob in group:ob.select_set(True)
    b.ops.object.join()
    return group[0]
def apply(ob,title,kind,**opts):
    active(ob);m=ob.modifiers.new(title,kind)
    for k,v in opts.items():setattr(m,k,v)
    b.ops.object.modifier_apply(modifier=m.name)
def oval(name,x,y,z,w,d,h,kind):
    return loft(name,[(x+w*sin(i*pi/16),y,z,d*cos(i*pi/16),h*cos(i*pi/16)) for i in range(-7,8)],kind,20)

skin=[loft('RightHand',[
 (-7,0,0,3.55,2.52),(-3,0,0,3.1,2.22),(-.7,.14,0,2.83,1.96),(.3,.08,0,2.9,1.96),
 (2,-.12,-.04,3.46,2.04),(4,-.15,.05,3.99,2.09),(6,0,.14,4.25,2.0),
 (7.9,0,.16,4.35,1.79),(9,-.22,.18,4.08,1.54),(10,-.67,.18,3.46,1.08),
 (10.55,-1.05,.18,2.78,.69)],'skin',48)]
skin+=[oval('Thenar',4.1,-2.44,-.67,4,2,1.76,'skin'),oval('Heel',4.43,2,-.67,4.4,2.05,1.32,'skin'),
       oval('Ulna',.16,2.26,.95,1.22,.72,.63,'skin')]
fingers=[(9.65,-3.03,7.9,1.03,-.047),(10.06,-.84,8.47,1.04,-.009),
         (9.62,1.34,7.88,.982,.045),(8.53,3.27,6.41,.84,.113)]
parts=[]
for i,(x,y,length,r,tilt) in enumerate(fingers):
    rows=[]
    for t,w,h in [(-.23,.86,1.14),(-.06,1,1.22),(.065,1.01,1.06),(.21,.948,.95),(.39,.87,.865),
                   (.445,.934,.943),(.49,.905,.91),(.535,.851,.852),(.68,.777,.796),(.746,.84,.836),
                   (.798,.76,.746),(.88,.79,.746),(.94,.742,.695),(.982,.52,.5),(1,.18,.22)]:
        rows.append((x+t*length,y+tilt*t*length,.27-.28*t,r*w,r*h))
    skin.append(loft('Finger',rows,'skin'))
    skin.append(oval('Knuckle',x-.21,y,.85,1.61,1.02*r,.78*r,'skin'))
    nail=oval('Nail',x+length*.89,y+tilt*.89*length,.608*r,.695*r,.544*r,.198*r,'nail')
    parts.append(nail)
skin.append(loft('Thumb',[(1.3,-2,-.69,1.1,1.03),(3,-3.2,-.83,1.47,1.43),(4.78,-4.51,-1,1.43,1.43),
 (5.61,-5.16,-1.19,1.365,1.308),(7.98,-6.18,-1.5,1.059,1.08),(8.66,-6.42,-1.62,1.13,1.12),
 (9.28,-6.55,-1.74,1,1.01),(10.5,-6.7,-1.83,1.05,1.087),(11.16,-6.66,-1.84,.822,.902),
 (11.59,-6.55,-1.8,.29,.33)],'skin'))
parts.append(loft('Thumbnail',[(x,-7.438,-1.516,w*.232,w*.644) for x,w in [(9.07,.22),(9.36,.85),(10.17,1),(10.9,.77),(11.12,.25)]],'nail',20,-.32))
hand=join(skin)
hand.data.remesh_voxel_size=.00094
hand.data.remesh_voxel_adaptivity=0
b.ops.object.voxel_remesh()
apply(hand,'Blend forms','SMOOTH',factor=.65,iterations=7)
# Dorsal extensor tendons, creases over joints and slight flattening of the nail beds.
def bell(t):return exp(-t*t)
for v in hand.data.vertices:
    x,y,z=v.co.x*100,-v.co.y*100,v.co.z*100
    if z<.28:continue
    for j,(k,cy,length,r,tilt) in enumerate(fingers):
        if x<k:
            v.co.z+=.00148*bell((y-cy*(.45+.55*x/k))/.32)*bell((x-5)/4.5)
        elif abs(y-cy-tilt*(x-k))<.81:
            t=(x-k)/length
            v.co.z-=.00051*sum(bell((t-c)/.009) for c in (.431,.464,.723,.75))
hand.data.update()
b.ops.wm.save_as_mainfile(filepath=str(out/'FP08_Sculpt.blend'),compress=True)
apply(hand,'Retain silhouette','DECIMATE',ratio=.252)
apply(hand,'Polish','SMOOTH',factor=.33,iterations=2)
# Work shirt with top stitching, overlapping turnback and a small four-hole button.
parts.append(loft('Oxford',[(x,.04,0,r,r*.89) for x,r in [
 (-52,6.5),(-41,6.35),(-32,6.57),(-29,6.17),(-25,6.53),(-23.7,6.62),(-22,6.13),(-20,6.04),(-18,6.33),
 (-16.8,6.19),(-15,5.96),(-13.7,5.31),(-12.3,5.88),(-10.6,5.97),(-9.3,5.47),(-8.55,4.15),(-7,3.7)]],'sleeve',64))
parts.append(loft('Turnback',[(x,0,0,w,w*.89) for x,w in [(-9.15,4.08),(-8.91,4.82),(-8.54,4.89),(-3.12,4.05),(-2.89,3.99),(-2.85,3.85),(-2.94,3.64)]],'cuff',64))
for x,r in [(-8.62,4.894),(-3.23,4.092),(-3.52,4.127)]:
    parts.append(loft('Stitch',[(x+i,0,0,w,w*.89) for i,w in [(-.048,r-.016),(0,r+.026),(.041,r-.03)]],'thread',64))
parts.append(oval('Horn',-5.37,1.24,3.945,.674,.667,.174,'button'))
for x in [-5.53,-5.21]:
    for y in [1.1,1.38]:parts.append(oval('Eye',x,y,4.094,.087,.087,.042,'hole'))

# Skin coloration is vertex painted. A repeating cross-grain normal map adds small scale relief.
tex=b.data.images.new('T_FP08_Grain_N',width=512,height=512)
tex.colorspace_settings.name='Non-Color'
y,x=np.mgrid[0:512,0:512]
noise=np.random.default_rng(182).normal(0,.029,x.shape)
h=noise+.031*np.cos(x*pi/4)*np.cos(y*pi/4)+.035*np.sin((x+y)*pi/32)
pixels=np.stack([.5+np.roll(h,1,1)-h,.5+np.roll(h,1,0)-h,1-2*h*h,np.ones_like(h)],axis=-1)
tex.pixels.foreach_set(pixels.astype('f').ravel())
tex.filepath_raw=str(out/'T_FP08_Grain_N.png');tex.file_format='PNG';tex.save();tex.pack()
mat=b.data.materials.new('M_FP08_Mercer');mat.use_nodes=True
nt=mat.node_tree;shader=nt.nodes.get('Principled BSDF')
col=nt.nodes.new('ShaderNodeVertexColor');col.layer_name='Paint'
nt.links.new(col.outputs['Color'],shader.inputs['Base Color'])
nt.links.new(col.outputs['Alpha'],shader.inputs['Roughness'])
im=nt.nodes.new('ShaderNodeTexImage');im.image=tex
nm=nt.nodes.new('ShaderNodeNormalMap')
nt.links.new(im.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],shader.inputs['Normal'])
palette={'sleeve':(.093,.155,.208,.78),'cuff':(.149,.221,.278,.72),'thread':(.318,.413,.477,.77),
         'nail':(.574,.28,.193,.33),'button':(.134,.071,.039,.3),'hole':(.019,.013,.009,.53)}
for o in [hand]+parts:
    kind=o.get('part','skin')
    me=o.data
    for p in me.polygons:p.use_smooth=True
    paint=me.color_attributes.new('Paint','FLOAT_COLOR','POINT')
    for v in me.vertices:
        x,y,z=v.co.x*100,-v.co.y*100,v.co.z*100
        rgba=palette.get(kind)
        if not rgba:
            flush=sum(bell((x-k)/1.45)*bell((y-cy)/.87) for k,cy,*_ in fingers)
            flush+=.64*bell((x-14)/1.5)+.8*bell((x-17)/1.36)
            vein=bell((y-1.7*sin(.42*x))/.185)*bell((x-1.9)/4)
            m=.98+.024*sin(x*1.74+y*4.4)+.012*sin(y*6.31-z*12)
            rgba=(.468*m-.061*vein,.215*m-.061*flush-.01*vein,.136*m-.036*flush,.505+.05*sin(.58*x))
        paint.data[v.index].color=rgba
    me.materials.clear();me.materials.append(mat)
hand=join([hand]+parts)
hand.name='SK_FP08_Mercer'
edit(hand,lambda bm:bmesh.ops.triangulate(bm,faces=list(bm.faces)))
me=hand.data
uv=me.uv_layers.new(name='Grain')
# Box project the tile in centimetres on the dominant plane.
for poly in me.polygons:
    i=max(range(3),key=lambda i:abs(poly.normal[i]))
    for j in poly.loop_indices:
        p=me.vertices[me.loops[j].vertex_index].co
        uv.data[j].uv=(p[(i+1)%3]*12,p[(i+2)%3]*12*(1 if poly.normal[i]>0 else -1))
hand.shape_key_add(name='Basis')
# Angles are absolute tangents of each phalanx, including the distal pad.
poses={'Relax':([(8,21,24),(11,26,33),(16,34,42),(22,42,55)],(11.95,-5.87,-3.17)),
       'Cup':([(20,76,100),(18,68,98),(21,72,103),(30,85,107)],(10.7,-6.55,-5.48)),
       'Paper':([(10,24,36),(9,20,31),(15,21,27),(19,25,28)],(13.26,-3.6,-3.18)),
       'Phone':([(32,97,143),(37,103,149),(38,99,147),(40,94,135)],(9.81,-3.97,-5.58)),
       'Write':([(14,71,120),(37,98,143),(45,112,149),(50,114,151)],(12.48,-5.29,-4.16))}
stats={}
def ease(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
for name,(bends,end) in poses.items():
    key=hand.shape_key_add(name=name,from_mix=False)
    tip=[]
    for v in key.data:
        x,y,z=v.co.x*100,-v.co.y*100,v.co.z*100
        if x<=3.6:continue
        if y<-4.38 and z<.36:
            t=ease((x-3.6)/7.7)*ease((-y-4.38)/1.18)
            if name=='Phone':
                # Opposition rotates the pad around the base of the first metacarpal.
                a=.66*ease((x-4)/5.5)*ease((-y-4.38)/1.1)
                u=x-5.1;w=y+5.0
                v.co=V((5.1+cos(a)*u-sin(a)*w-.9*t,5.-sin(a)*u-cos(a)*w,z-3.64*t))*.01
                continue
            v.co+=V((end[0]-11.59,-end[1]-6.55,end[2]+1.8))*(.01*t)
            continue
        i=min(range(4),key=lambda j:abs(y-fingers[j][1]))
        x0,cy,length,r,tilt=fingers[i]
        t=(x-x0)/length
        if t<-.12:continue
        xx=x0;zz=.27;angle=0
        for a,bound,degrees in zip([0,.45,.738],[.45,.738,1.15],bends[i]):
            u=max(0,min(t,bound)-a)*length
            xx+=cos(rad(degrees))*u
            zz-=sin(rad(degrees))*u
            angle+=(rad(degrees)-angle)*ease(.5+(t-a)/.14)
        if t<0:xx=x
        dy=0
        if name=='Cup':dy=(.85 if i==3 else -.33)*ease(t*2)
        if name=='Write' and i==0:dy=-.11*ease(t*1.7)
        z0=z-.27+.28*t
        v.co=V((xx+sin(angle)*z0,-y-dy,zz+cos(angle)*z0))*.01
        if t>.66:tip.append([i,*(round(a*100,3) for a in v.co)])
    stats[name]=[min((p[1:] for p in tip if p[0]==j),key=lambda p:p[2]) for j in range(4)]
# One anchored bone. Curve weights are driven by the contact clock in C++.
b.ops.object.armature_add()
rig=b.context.object;rig.name='Armature'
rig.data.bones[0].name='wrist_r'
hand.parent=rig
hand.vertex_groups.new(name='wrist_r').add(list(range(len(me.vertices))),1.,'REPLACE')
hand.modifiers.new('Wrist','ARMATURE').object=rig
fbx(hand.name,hand,rig)
stats.update(vertices=len(me.vertices),triangles=len(me.polygons),dimensions=list(hand.dimensions))
(out/'Contact.json').write_text(json.dumps(stats,indent=1))
print(stats,flush=True)
sc.render.engine='CYCLES';sc.cycles.samples=10;sc.cycles.use_denoising=True
sc.world=b.data.worlds.new('Daylight');sc.world.color=(.26,.29,.33)
for pos,power,size in [((.14,.18,.35),2.63,.27),((.08,-.29,.13),1.13,.19)]:
    b.ops.object.light_add(type='AREA',location=pos)
    light=b.context.object;light.data.energy=power;light.data.shape='DISK';light.data.size=size
    light.rotation_euler=(-light.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(-.154,.198,.365))
cam=b.context.object;sc.camera=cam
cam.rotation_euler=(V((.041,0,-.016))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=63;cam.data.clip_start=.005
sc.render.resolution_x=960;sc.render.resolution_y=720;sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
active(hand)
me.shape_keys.key_blocks['Relax'].value=1
b.ops.wm.save_as_mainfile(filepath=str(out/'FP08_Right.blend'),compress=True)
for pose in ['Relax','Cup','Paper','Phone','Write']:
    for name in poses:me.shape_keys.key_blocks[name].value=float(name==pose)
    sc.render.filepath=str(out/(pose+'.png'))
    b.ops.render.render(write_still=True)
b.ops.wm.open_mainfile(filepath=str(out/'FP08_Right.blend'),load_ui=False)
assert len(b.data.objects['SK_FP08_Mercer'].data.shape_keys.key_blocks)==6
print('FP08 reopen OK')
