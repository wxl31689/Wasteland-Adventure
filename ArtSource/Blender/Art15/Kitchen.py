"""Counter openings, cabinet clearance and fridge joinery. Keep the actual ART14 atlas UVs."""
from pathlib import Path
from math import pi,sin,cos,radians
import json,hashlib
import bpy as b, bmesh
from mathutils import Vector as V, Matrix
from Furnish import W,G,M,C,A,L,chrome,blue,red,milk,black,brass,cream

root=Path(__file__).resolve().parents[3]
rooms=root/'ArtSource/Blender/Art14/Rooms'
index=json.loads((root/'Docs/Development/ART14/Inventory.json').read_bytes())['sha256']
lead=(.054,.065,.066)
nickel=(.432,.471,.451)
door=(.732,.738,.621)
green=(.256,.409,.378)
lining=(.09,.109,.118)
body=(.517,.612,.496)
def proof(path):
    h=index[path.relative_to(root).as_posix()]
    with path.open('rb') as f:assert h==hashlib.file_digest(f,'sha256').hexdigest(),path
    return path

def atlas():
    material=b.data.materials.get('Town')
    if material:return material
    with b.data.libraries.load(str(proof(rooms/'Rooms_Game.blend')),link=False) as (old,used):
        assert 'PR02_TownInteriors' in old.materials
        used.materials=['PR02_TownInteriors']
    mat=used.materials[0]
    mat.name='Town'
    assert mat.use_nodes
    for node in mat.node_tree.nodes:
        if node.type in ('UVMAP','NORMAL_MAP'):node.uv_map='UVMap'
        if node.type=='TEX_IMAGE':assert node.image.packed_file
    return mat

def islands(bm):
    left=set(bm.verts)
    while left:
        found=[left.pop()]
        for v in found:
            for edge in v.link_edges:
                n=edge.other_vert(v)
                if n in left:
                    left.remove(n)
                    found.append(n)
        pts=[(v.co.x*100,-v.co.y*100,v.co.z*100) for v in found]
        lower,upper=[V([func(c) for c in zip(*pts)]) for func in (min,max)]
        yield found,(lower+upper)*.5,upper-lower

def cabinet(x):
    return -44+(x+44)*(52/76) if x<-44 else x

def fit_sink_cabinet(bm, group):
    # Keep the two painted ends and the rails below the countertop. The tub
    # occupies only the centre. All sizes here are metres in Blender axes.
    faces={face for vertex in group for face in vertex.link_faces}
    edges={edge for face in faces for edge in face.edges}
    geometry=list(group)+list(edges)+list(faces)
    def fit(vertices,x0,x1,y0,y1,z0,z1):
        for vertex in vertices:
            x,y,z=vertex.co
            vertex.co=(x0+(x+1.68)*(x1-x0)/3.36,
                       y0+(y+.335)*(y1-y0)/.67,
                       z0+(z-.05)*(z1-z0)/.79)
    for bounds in [(-1.68,-.45,-.335,.335,.05,.821),
                   (.45,1.68,-.335,.335,.05,.821),
                   (-.457,.457,.293,.334,.612,.821),
                   (-.457,.457,-.334,-.245,.612,.821)]:
        copy=bmesh.ops.duplicate(bm,geom=geometry)
        fit([element for element in copy['geom'] if isinstance(element,bmesh.types.BMVert)],*bounds)
    fit(group,-.452,.452,-.335,.335,.05,.625)

def combine(kind,host,detail):
    mat=atlas()
    f=proof(rooms/(host+'.fbx'))
    keep=set(b.data.images)
    before_materials=set(b.data.materials)
    b.ops.import_scene.fbx(filepath=str(f),use_image_search=False)
    ob,=[o for o in b.context.selected_objects if o.type=='MESH']
    m=ob.data
    m.transform(ob.matrix_world)
    m.update()
    bm=bmesh.new()
    bm.from_mesh(m)
    dead=[]
    for group,(x,y,z),(w,d,h) in list(islands(bm)):
        if kind=='Range':
            if x<-44:
                # Keep cylindrical jars circular as the shelf gets shorter.
                dry=85<z<115
                for v in group:
                    if dry:
                        v.co.x+=.01*(-54+12*round((x+59)/13)-x)
                    else:v.co.x=cabinet(v.co.x*100)/100
        elif kind=='TapSet':
            if abs(x)<49 and z>82:
                dead+=group
            elif w>334 and h>75:
                assert abs(w-336)<.01 and abs(d-67)<.01 and abs(h-79)<.01
                fit_sink_cabinet(bm,group)
        elif kind=='ColdStore':
            # The picture and both original magnets. Keep the image region from the atlas.
            if abs(z-131)<.1 or abs(z-149)<.1:
                for v in group:v.co.y-=.058 if z<140 else .059
            else:dead+=group
    if kind=='ColdStore':assert len(bm.verts)-len(dead)==104
    if dead:bmesh.ops.delete(bm,geom=dead,context='VERTS')
    bm.normal_update()
    bm.to_mesh(m)
    bm.free()
    m.update()
    assert len(m.uv_layers)==1
    m.uv_layers.active.name=detail.uv_layers.active.name
    m.materials.clear()
    for orphan in set(b.data.materials)-before_materials:
        if not orphan.users:b.data.materials.remove(orphan)
    for orphan in set(b.data.images)-keep:
        if not orphan.users:b.data.images.remove(orphan)
    m.materials.append(mat)
    if not m.color_attributes.get('Age'):
        color=m.color_attributes.new(name='Age',type='BYTE_COLOR',domain='CORNER')
        for q in color.data:q.color=(1.,1.,1.,1.)
    fit=b.data.objects.new('KitchenJoin',detail)
    b.context.scene.collection.objects.link(fit)
    ob.matrix_world=Matrix.Identity(4)
    b.ops.object.select_all(action='DESELECT')
    for obj in (ob,fit):obj.select_set(True)
    b.context.view_layer.objects.active=fit
    before=len(m.polygons)+len(detail.polygons)
    assert 'FINISHED' in b.ops.object.join()
    assert len(fit.data.polygons)==before and len(fit.data.uv_layers)==1
    assert fit.data.materials[-1]==mat
    if not m.users:b.data.meshes.remove(m)
    b.data.objects.remove(fit,do_unlink=True)
    return detail

def cold(q):
    # Draw doors in the frontal plane, then turn the unit to face local -X.
    # The old wall-facing side now carries the house drawing, facing the kitchen entrance.
    q.panel((0,3,4),(81,83,8),L,lead,4,.8)
    q.panel((0,6.5,93.75),(86,80,180.5),G,body,5.8,1.42)
    q.panel((0,-33.6,94.4),(83.5,2.05,176.6),L,lead,3.55,.6,True)
    for s in (-1,1):
        q.panel((s*21.0,-39.55,97.1),(41.3,10.65,171.8),G,door,4.1,1.6,True)
        q.panel((s*21.0,-44.7,97),(37.7,.88,166.4),G,(.758,.748,.635),3.2,.38,True)
        q.panel((s*21.,-45.11,67.95),(41,.38,.77),M,brass,.3,.1,True)
        q.panel((s*20.7,-45.08,66.94),(40,.33,.65),M,nickel,.25,.08,True)
        for z in (23,93,169):
            q.panel((s*40.6,-41.4,z),(3.7,5.4,7.6),M,nickel,.96,.28,True)
            q.rod((s*41.75,-41.8,z-4.6),(s*41.75,-41.8,z+4.6),1.14,M,chrome,18)
            for k in (-1,1):q.screw(s*39.8,-44.,z+2.37*k,.36)
        for z in (87,121):
            q.panel((s*6.3,-45.45,z),(5.3,1.16,6.18),M,nickel,1.37,.43,True)
            q.rose(s*6.3,-45.7,z,1.65,5.4,M,chrome,n=20)
        q.rod((s*6.3,-50.89,85.2),(s*6.3,-50.89,122.8),1.56,M,chrome,24)
        q.rod((s*6.3,-50.89,90.1),(s*6.3,-50.89,117.9),1.68,L,green,24)
        for z in (90.4,117.6):q.rod((s*6.3,-50.89,z-.4),(s*6.3,-50.89,z+.4),1.75,M,brass,24)
    q.panel((0,-39.2,7.59),(79.8,11.2,6.77),M,nickel,2.1,.62,True)
    for j in range(39):q.box((-36.1+1.9*j,-44.85,7.56),(.85,.25,4.85),L,lead)
    # Small shield with enamel inset, gently swept moulding, neatly set screw heads.
    q.panel((22,-45.33,159),(20,.65,5.83),M,brass,2.6,.23,True)
    q.panel((22,-45.72,159),(18.9,.44,4.55),G,green,2.03,.18,True)
    for j in range(-2,3):
        q.rod((21.27+2.4*j,-46.03,158),(22.73+2.4*j,-46.03,160),.36,M,chrome,9)
    for z in (18,):
        q.box((43.1,16,z),(.55,36,17.5),G,green)
        for j in range(6):
            q.box((43.5,16,z-5.1+2*j),(.3,30,.94),L,lead)
            q.box((43.7,16,z-4.5+2*j),(.62,30,.43),M,nickel)
        for sign in (-1,1):
            for k in (-1,1):q.rod((43.1,16+16*sign,z+6.9*k),(43.64,16+16*sign,z+6.9*k),.4,M,chrome,12)
    q.points=[(-y,x,z) for x,y,z in q.points]
    # The -X door faces world +Y. 52 cm minimum clear gap before opening.
    reach=max((abs(x*100+41.8)**2+(abs(y*100)-41.75)**2)**.5
              for x,y,z in q.points if x<-.34 and z>.11)
    assert reach<48 and -301+41.8+reach<-199,reach

def sink(q):
    edge=lambda x,y,z,w,d,r:q.edge(x,y,z,w,d,r,12 if q.hero else 6)
    # A closed counter ring. The centre is clear from the top down to the bowl.
    counter=[edge(0,0,81.4,336.8,69.8,1.5),edge(0,0,81.95,338,71,2.1),
             edge(0,0,84.56,338,71,2.1),edge(0,0,85,337.15,70.15,1.67),
             edge(0,-3,85,86,45,6.2),edge(0,-3,81.4,86,45,6.2)]
    q.layers(counter+counter[:1],A,(.882,.817,.659),False)
    # Rolled rim with both the exterior sheet and the sloping interior.
    def loop(w,d,z,r):return edge(0,-3,z,w,d,r)
    curve=[(68,29,65.21,5),(75,33,65.83,5.55),(78,37,67,6),(80,39,69.16,6.2),
           (83.4,42.8,84.77,6.5),(88.5,47.56,85.12,6.5),(89,48,85.48,6.72),
           (88.64,47.63,85.91,6.56),(83.8,43.1,85.92,6.5),(82.3,41.7,85.21,6.5),
           (78.7,37.8,69.7,6),(76.9,35.6,67.92,5.64),(74.6,33.9,66.97,5.41),
           (68,29.6,66.36,4.99)]
    rings=[loop(*row) for row in curve]
    q.layers(rings,M,nickel,False)
    q.cell(rings[0],[tuple(reversed(range(len(rings[0]))))],M,lead)
    # Draw the bottom into the stamped outlet. Ring correspondence avoids a fan of slivers.
    a=rings[-1]
    disk=[]
    for x,y,z in a:
        d=((x/34)**2+((y+3)/14.8)**2)**.5
        disk.append((4.28*x/(34*d),-8+4.28*(y+3)/(14.8*d),65.74))
    q.layers([a,disk],M,(.337,.39,.382),False)
    q.turn(0,-8,[(4.2,65.12),(4.81,65.85),(4.52,66.12)],M,chrome)
    q.turn(0,-8,[(3.64,66.03),(3.54,66.21)],M,nickel)
    q.bead(0,-8,66.24,3.25,.14,M,chrome)
    for j in range(10):
        phi=2*pi*j/10
        q.rod((2.41*cos(phi),-8+2.41*sin(phi),66.16),(2.41*cos(phi),-8+2.41*sin(phi),66.27),
              .51,L,black,12)
    q.turn(0,-8,[(.61,66.12),(.6,66.67)],M,brass,14)
    # The actual window ledge starts at Y 22 cm, with its upper face at Z 90.
    # Seat all three escutcheons on that face, clear of the basin rim.
    first_fitting=len(q.points)
    for side in (-1,1):
        x=side*16
        q.turn(x,24.3,[(4.12,84.85),(4.42,85.4),(4.08,85.85),(3.1,86.12),
                      (2.65,86.6),(2.26,90.5),(1.78,91.73),(1.78,92.33)],M,chrome)
        q.turn(x,24.3,[(2.11,91.87),(1.87,92.65)],L,lead)
        q.turn(x,24.3,[(2.95,92.25),(3.21,93.1),(2.85,94.25),(2.13,94.65)],M,chrome)
        q.turn(x,24.3,[(1.56,94.55),(1.27,94.93)],G,red if side==1 else blue)
        for j in range(4):
            a=pi*j/2+.12
            p=(x+6.03*cos(a),24.3+6.03*sin(a),93.49)
            q.rod((x,24.3,93.35),p,.78,M,chrome,16,1.04)
            q.rod(p,(x+6.81*cos(a),24.3+6.81*sin(a),93.55),1.07,G,milk,16,.91)
    q.turn(0,24,[(4.07,84.76),(4.24,85.37),(3.77,86.31),(2.83,86.93),(2.69,89.4)],M,nickel)
    q.turn(0,24,[(2.49,88.95),(2.42,91.8),(1.97,92.65)],M,chrome)
    seg=42 if q.hero else 25
    # The YZ bend keeps a stable orthonormal frame even along the two straight ends.
    bend=[(24,90,0),(24,102,0)]+[(10+14*cos(pi*j/seg),102+14*sin(pi*j/seg),pi*j/seg)
              for j in range(1,seg+1)]+[(-4,99,pi)]
    cross=28 if q.hero else 18
    pipe=[[(1.66*cos(2*pi*i/cross),y+1.66*cos(a)*sin(2*pi*i/cross),z+1.66*sin(a)*sin(2*pi*i/cross))
           for i in range(cross)] for y,z,a in bend]
    q.layers(pipe,M,chrome)
    q.turn(0,-4,[(1.73,97.12),(2.13,97.5),(2.15,100.44),(1.74,100.9)],M,nickel)
    q.turn(0,-4,[(1.62,96.81),(1.76,97.22)],L,lead)
    q.bead(0,-4,99.35,2.13,.105,M,chrome)
    for index in range(first_fitting,len(q.points)):
        x,y,z=q.points[index]
        # Move the stems back 4 cm, keeping the outlet over the strainer.
        shift=.04*max(0,min(1,(-y+.016)/.22))
        q.points[index]=(x,y-shift,z+.05)
    # Overflow slots on the back wall, below the rim.
    for j in range(-2,3):q.rose(j*1.5,17.32,80.57,.54,.32,L,lead,n=16)
