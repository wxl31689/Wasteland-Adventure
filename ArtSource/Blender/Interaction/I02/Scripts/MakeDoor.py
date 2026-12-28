"""I02 police records joinery. Run from Blender 4.5.3 with -- <unused output directory>."""
import sys
from pathlib import Path
import json
import math
import hashlib
import bpy as b
import bmesh
from mathutils import Vector as V, Matrix
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from Joinery import paint, SIZE, TILES

root = Path(sys.argv[sys.argv.index('--')+1]).resolve()
if root.exists():
    raise FileExistsError("Use a fresh output directory")
root.mkdir(parents=True)
paint(root/'Textures')
(root/'Exports').mkdir()
(root/'Review').mkdir()
b.ops.wm.read_factory_settings(use_empty=True)
sc = b.context.scene
sc.unit_settings.system = 'METRIC'
sc.unit_settings.scale_length = 1
sc.render.engine = 'CYCLES'
sc.cycles.samples = 18
sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = 0
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.world = b.data.worlds.new("Overcast")
sc.world.color = (.12, .145, .165)
def pt(xyz):
    x, y, z = xyz
    return V((x*.01, -y*.01, z*.01))
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def material():
    m = b.data.materials.new('I02_AgedOakAndBrass')
    m.use_nodes = True
    n, link = m.node_tree.nodes, m.node_tree.links.new
    bs = n.get('Principled BSDF')
    def tex(key, y, space):
        a = n.new('ShaderNodeTexImage')
        a.location = (-900,y)
        a.image = b.data.images.load(str(root/'Textures'/('T_I02_'+key+'.png')))
        a.image.colorspace_settings.name = space
        a.image.pack()
        return a.outputs[0]
    link(tex('Wood', 520, 'sRGB'), bs.inputs['Base Color'])
    split = n.new('ShaderNodeSeparateColor')
    split.location = (-480,150)
    link(tex('ORM', 155, 'Non-Color'), split.inputs[0])
    link(split.outputs[1], bs.inputs['Roughness'])
    link(split.outputs[2], bs.inputs['Metallic'])
    normal = n.new('ShaderNodeNormalMap')
    normal.location = (-450,-280)
    flip = n.new('ShaderNodeRGBCurve')
    flip.location = (-680,-280)
    flip.mapping.curves[1].points[0].location = (0,1)
    flip.mapping.curves[1].points[-1].location = (1,0)
    flip.mapping.update()
    link(tex('Normal', -245, 'Non-Color'), flip.inputs['Color'])
    link(flip.outputs['Color'], normal.inputs['Color'])
    link(normal.outputs['Normal'], bs.inputs['Normal'])
    return m

mat = material()
hinge = (9.6, -54.65, 0)
spindle = (4,43,104)
bolt = (6.3,54.5,104)
anchors = dict(Frame=(0,0,0), Leaf=hinge, Lever=spindle, Bolt=bolt, Hall=(0,0,0))
# Geometry in door space. Local box centres are exported relative to each FBX origin.
fixtures = dict(
    Frame=[((5,y,109.5),(13,35.5,219)) for y in (-73.25,73.25)]+[((5,0,229),(13,182,20))],
    Leaf=[((6.3,0,109.5),(4.6,109,217))],
    Lever=[((-4.4,34,104),(3.7,16,3.7)),((17,34,104),(3.7,16,3.7))],
    Bolt=[],
    Hall=[((274,0,-5),(548,396,10)),((549,0,150),(12,396,300)),
          ((276,-196,150),(540,12,300)),((276,196,150),(540,12,300)),
          ((276,0,300),(540,396,12))] +
         [part for side in (-1,1) for part in (
             ((417,side*132,23.75),(194,47,47.5)),
             ((417,side*154,75.25),(194,5,55.5)))])
oak, edge, brass, patina, black, glass, teal, ivory, tile = range(9)

def add_shape(bm, loc, finish, bevel=0, direction=None, rim=False):
    if bevel:
        edges = [e for e in bm.edges if not rim or abs(e.verts[0].co[direction]-e.verts[1].co[direction])<.0001]
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=segments,
                        affect='EDGES', profile=.5, clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()
    bm.verts.index_update()
    start = len(vertices)
    off = pt(loc)-pt(anchor)
    vertices.extend(tuple(off + v.co*.01) for v in bm.verts)
    extent = [max(abs(v.co[j]) for v in bm.verts)+.0001 for j in range(3)]
    # Grain follows the long edge. Dominant-plane projection keeps bevel UVs non-degenerate.
    i, j, w, h = TILES[finish]
    for face in bm.faces:
        drop = max(range(3), key=lambda k:abs(face.normal[k]))
        s, t = [k for k in range(3) if k!=drop]
        if direction==s or (direction is None and extent[s]>extent[t]):
            s, t = t, s
        us = .62+.34*((start*23)%97)/97
        vs = .7+.28*((start*13)%89)/89
        if finish in (glass,tile): us = vs = 1.
        shift = ((start*17)%113)/113
        faces.append([start+p.index for p in face.verts])
        for v in face.verts:
            u = (.5+.5*v.co[s]/extent[s])*us+(1-us)*shift
            q = (.5+.5*v.co[t]/extent[t])*vs+(1-vs)*(1-shift)
            uv.append(((i+4+(w-8)*u)/SIZE,1-(j+4+(h-8)*(1-q))/SIZE))
    bm.free()


def box(loc, size, finish=oak, bevel=.12, direction=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, verts=list(bm.verts), vec=V(size))
    add_shape(bm,loc,finish,min(bevel,min(size)*.4),direction)


def rod(loc, radius, length, axis='X', finish=brass, bevel=.07, r2=None, sides=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides or radial,
                          radius1=radius, radius2=radius if r2 is None else r2, depth=length)
    if axis != 'Z':
        bmesh.ops.rotate(bm, verts=list(bm.verts),cent=V((0,0,0)),
                         matrix=Matrix.Rotation(math.pi/2,3,'Y' if axis=='X' else 'X'))
    add_shape(bm,loc,finish,min(bevel,length*.32),dict(X=0,Y=1,Z=2)[axis],True)


def label(text, loc, size, finish):
    font = b.data.curves.new("Letterform",'FONT')
    font.body = text
    font.size = size
    font.space_character = 1.18
    font.align_x = 'CENTER'
    font.align_y = 'CENTER'
    font.extrude = .031
    font.resolution_u = 5 if high else 3
    ob = b.data.objects.new("Foundry",font)
    sc.collection.objects.link(ob)
    b.context.view_layer.update()
    bm = bmesh.new()
    evaluated = ob.evaluated_get(b.context.evaluated_depsgraph_get())
    bm.from_mesh(evaluated.to_mesh())
    evaluated.to_mesh_clear()
    for v in bm.verts:
        x,y,z = v.co
        v.co = (-z,-x,y)
    add_shape(bm,loc,finish)
    b.data.objects.remove(ob,do_unlink=True)
    b.data.curves.remove(font)


def surround(x,y,z,w,h,d,t,finish,r=.13):
    for side in (-1,1):
        box((x,y+side*(w-t)/2,z),(d,t,h),finish,r,2)
        box((x,y,z+side*(h-t)/2),(d,w-2*t,t),finish,r,1)


def fastener(x,y,z,sign=-1):
    rod((x,y,z),.315,.12,'X',brass,.028,sides=12)
    box((x+sign*.065,y,z),(.022,.41,.066),black,.004)


def knuckles(moving):
    for z in [24,108,194]:
        for j in range(-2,3):
            if (abs(j)==1)==moving:
                rod((9.6,-54.65,z+j*2.35),.825,2.29,'Z',brass,.085)
                # Each tang only contacts its own knuckle. Keep the other plates
                # outside the cylinder when the two leaves rotate independently.
                box((9.02 if moving else 10.41, -53.96 if moving else -55.37,
                     z+j*2.35),(.43 if moving else 1.05,1.11,1.86),patina,.085)
        if not moving:
            for s in (-1,1):
                rod((9.6,-54.65,z+s*6.21),.94,.59,'Z',patina,.12)
        y = -52.0 if moving else -57.2
        box((8.77 if moving else 10.68,y,z),(.39,3.55 if moving else 4.35,11.7),patina,.08)
        for i in (-4,0,4):
            fastener(8.99 if moving else 10.9,y,z+i,1)


def frame():
    for s in [-1,1]:
        y = s*73.25
        box((5,y,48),(9.8,35.5,96),oak,.38,2)
        box((-.25,y,48),(1.1,26,75),edge,.24,2)
        box((-.91,y,48),(.36,22,71),oak,.11,2)
        for yy in [s*58, s*88.5]:
            if yy == 58:
                # Mortise and a thin four-piece brass strike around the opening.
                for lo,hi in [(0,102.25),(105.75,219)]:
                    box((5,yy,(lo+hi)/2),(11,5,hi-lo),oak,.07,2)
                for lo,hi in [(-.5,4.85),(7.75,10.5)]:
                    box(((lo+hi)/2,yy,104),(hi-lo,5,3.5),oak,.04)
                box((6.3,58.85,104),(2.9,3.3,3.5),black,.03)
                for z in (101.125,106.875):
                    box((6.3,55.42,z),(4.5,.18,2.25),patina,.045)
                for x in (4.45,8.15):
                    box((x,55.42,104),(.8,.18,3.5),patina,.03)
            else:
                box((5,yy,109.5),(11,5,219),oak,.31,2)
            box((-1.14,yy,109.5),(1.3,2.7,219),edge,.21,2)
        box((5,y,157.5),(1.3,25.5,123),glass,.19,2)
        for z in (98,157,216):
            box((5,y,z),(10,25.5,4.5),oak,.26,1)
        for yy in (y-5.9,y+5.9):
            box((3,yy,158),(3,1.08,112),patina,.1,2)
        for a in (-1,1):
            x = 5+a*7.5
            box((x,s*96,114.5),(3.1,11,229),oak,.39,2)
            box((x+a*1.7,s*92.4,114.5),(1.25,2.3,229),edge,.21,2)
            box((x,s*96,8),(5.4,12,16),oak,.4)
        box((-.9,s*55.25,110),(3.8,1.55,218),patina,.12)
    for x in (-2.4,12.4):
        box((x,0,235),(4,203,12),oak,.46,1)
        box((x,0,242),(6,204,3),edge,.26,1)
    box((5,0,228.8),(11,182,19.6),oak,.31,1)
    for z in (220.7,227.5):
        box((-1,0,z),(2.4,180,1.3),edge,.18,1)
    knuckles(False)


def leaf():
    box((6.3,0,109.5),(4.6,109,217),oak,.33,2)
    for s in (-1,1):
        face = 6.3+s*2.3
        for z,h in [(53.5,79),(150.5,111)]:
            for y in (-21,21):
                box((face+s*.14,y,z),(.3,35,h),edge,.1,2)
                box((face+s*.33,y,z),(.48,31.8,h-3.2),black,.12,2)
                box((face+s*.55,y,z),(.65,30.3,h-4.7),oak,.25,2)
                surround(face+s*.46,y,z,34.6,h-.4,1.04,1.23,oak,.32)
                surround(face+s*.84,y,z,28.6,h-6.4,.48,.94,edge,.14)
        for z in [9.5,94.2,211.7]:
            box((face+s*.21,0,z),(.45,85.2,4),oak,.1,1)
        box((face+s*.32,0,8.2),(.66,103,11.5),patina,.22,1)
        for yy in (-49,0,49):
            for zz in (4.6,11.9):
                fastener(face+s*.69,yy,zz,s)
        y = 43
        box((face+s*.41,y,98.4),(.92,8.25,24.8),patina,.34,2)
        box((face+s*.89,y,98.4),(.26,7.53,23.9),brass,.107,2)
        box((face+s*1.08,y,98.4),(.16,6.76,23.18),patina,.062,2)
        for h in (88.5,108.5):
            for j in (-2.34,2.34):fastener(face+s*1.2,y+j,h,s)
        rod((face+s*1.34,y,104),2.84,.48,'X',brass,.12)
        rod((face+s*1.74,y,104),2.3,.43,'X',patina,.11)
        rod((face+s*1.29,y,94.4),1.95,.53,'X',brass,.095)
        rod((face+s*1.59,y,94.6),.67,.15,'X',black,.04)
        box((face+s*1.6,y,93.85),(.17,.58,1.28),black,.06)
    box((2.47,0,154),(1.1,39,12),patina,.33,1)
    box((1.82,0,154),(.3,37.5,10.8),brass,.12,1)
    box((1.61,0,154),(.16,36.3,9.65),black,.061,1)
    label("RECORDS",(1.47,0,154),4.9,brass)
    for s in (-1,1):fastener(1.51,s*16.86,154)
    knuckles(True)

def lever():
    for s in (-1,1):
        x = 6.3 + s*10.7
        rod((6.3+s*7.55,43,104),1.35,6.61,'X',brass,.16)
        rod((6.3+s*4.8,43,104),1.76,1.01,'X',brass,.15)
        rod((x,42.02,104),1.72,4.69,'Y',brass,.35)
        rod((x,39.81,104),1.84,.59,'Y',patina,.16)
        # The grip thickens under the first two fingers and narrows beside the little finger.
        rod((x,33,104),1.88,13.1,'Y',black,.24,1.754)
        for y in (26.78,39.24):
            rod((x,y,104),1.93,.39,'Y',brass,.085)
        rod((x,26.09,104),1.82,1.09,'Y',brass,.28)
        rod((x,25.36,104),1.34,.46,'Y',patina,.13)


def latch():
    box((6.3,55.2,104),(2.17,1.98,2.83),brass,.32)


def hallway():
    # Edges buried in the room shell don't need sub-millimetre bevels.
    box((274,0,-5.31),(548,396,10),tile,0,0)
    box((549,0,150),(12,396,300),ivory,0)
    box((276,0,300),(540,396,12),ivory,0)
    for s in (-1,1):
        box((276,s*196,150),(540,12,300),ivory,0)
        box((276,s*188.4,50),(540,3.2,100),teal,0)
        for z,h in [(9,18),(103,7),(286,13)]:
            box((276,s*186.76,z),(540,6.51,h),oak,.21)
        for x in range(22,542,58):
            box((x,s*185.7,58),(4.5,3.7,80),teal,.17)
    box((540.9,0,52),(4.3,380,104),teal,0)
    box((537.6,0,104),(6,378,5.5),oak,.24)
    for y in (-138,138):
        box((540,y,170),(5.5,69,89),oak,.24)
        box((536,y,170),(3.1,58,78),teal,.15)
        for z in range(149,200,11):
            box((534.1,y,z),(.9,42,2.2),ivory,.16)
    for y in (-68,0,68):
        box((538,y,173),(7,65,132),glass,.13,2)
        surround(532,y,173,67,133,7,4,oak,.32)
        box((529,y,173),(5,3.5,128),patina,.23,2)
        for z in (152,194):
            box((529,y,z),(4.8,64,3.74),oak,.26,1)
    box((531,0,106),(15,216,6.6),edge,.36,1)
    for x in (128,392):
        rod((x,0,286),1.5,18,'Z',patina,.12)
        rod((x,0,275),18,6,'Z',teal,.19,9)
        rod((x,0,270),13.4,6,'Z',ivory,.86)
    for s in (-1,1):
        for z,w in [(45,47),(72,5),(96,5)]:
            box((417,s*(132 if z==45 else 154),z),(194,w,5 if z==45 else 14),oak,.66,0)
        for x in (340,495):
            for y in (117,150):
                box((x,s*y,22),(6,6,44),teal,.22)
            box((x,s*155,74),(5,6,59),teal,.16)


def save(name):
    p = root/(name+'.blend')
    assert not p.exists()
    assert 'FINISHED' in b.ops.wm.save_as_mainfile(filepath=str(p), compress=True, check_existing=False)


def screen(col, name, loc, target, size, power):
    data = b.data.lights.new(name,'AREA')
    data.energy = power
    data.shape = 'DISK'
    data.size = size
    data.color = col
    a = b.data.objects.new(name,data)
    sc.collection.objects.link(a)
    a.location = pt(loc)
    a.rotation_euler = (pt(target)-a.location).to_track_quat('-Z','Y').to_euler()


def render():
    camera = b.data.objects.new("Review",b.data.cameras.new("Review"))
    sc.collection.objects.link(camera)
    sc.camera = camera
    screen((1,.80,.60),'Front softbox',(-196,-110,212),(0,0,122),2.15,154)
    screen((.69,.85,1),'Door light',(-98,148,182),(0,0,130),1.16,69)
    screen((1,.74,.43),'Side bounce',(-48,-116,71),(0,0,95),1.45,32)
    for name,eye,focus,lens,res in [
        ('Door',(-321,-88,149),(0,0,122),43,(850,1040)),
        ('Grip',(-36,53,119),(-2,36,101),49,(996,716))]:
        camera.location = pt(eye)
        camera.rotation_euler = (pt(focus)-camera.location).to_track_quat('-Z','Y').to_euler()
        camera.data.lens = lens
        camera.data.clip_start = .005
        sc.render.resolution_x,sc.render.resolution_y=res
        sc.render.filepath=str(root/'Review'/(name+'.png'))
        b.ops.render.render(write_still=True)


spec={}
for high in (False,True):
    segments, radial = (4,48) if high else (2,24)
    for part,fn in zip(anchors, [frame,leaf,lever,latch,hallway]):
        anchor=anchors[part]
        vertices, faces, uv = [], [], []
        fn()
        name=('HP_' if high else 'SM_')+'I02_'+part
        mesh = b.data.meshes.new(name)
        mesh.from_pydata(vertices,[],faces)
        mesh.materials.append(mat)
        u = mesh.uv_layers.new(name="Joinery")
        assert len(uv)==len(mesh.loops)
        u.data.foreach_set("uv",[v for pair in uv for v in pair])
        mesh.update()
        ob=b.data.objects.new(name,mesh)
        sc.collection.objects.link(ob)
        ob.location=pt(anchor)
        b.context.view_layer.objects.active=ob
        # Lock topology before checking UVs or exporting.
        md=ob.modifiers.new('Triangulation','TRIANGULATE')
        b.ops.object.modifier_apply(modifier=md.name)
        mesh=ob.data
        lo=[round(min(p.co[j]*s for p in mesh.vertices),4) for j,s in enumerate((100,-100,100))]
        hi=[round(max(p.co[j]*s for p in mesh.vertices),4) for j,s in enumerate((100,-100,100))]
        uv=mesh.uv_layers[0].data
        area_min=min(p.area for p in mesh.polygons)
        uv_min=min(abs((uv[i+1].uv.x-uv[i].uv.x)*(uv[i+2].uv.y-uv[i].uv.y)-
                       (uv[i+1].uv.y-uv[i].uv.y)*(uv[i+2].uv.x-uv[i].uv.x))
                   for i in range(0,len(mesh.loops),3))
        assert area_min>0 and uv_min>0,(part,area_min,uv_min)
        print('I02',name,len(mesh.polygons),lo,hi,area_min,uv_min,flush=True)
        if high:
            spec[part]['high_tris']=len(mesh.polygons)
            continue
        target=root/'Exports'/(name+'.fbx')
        b.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        ob.location=(0,0,0)
        b.context.view_layer.update()
        assert 'FINISHED' in b.ops.export_scene.fbx(filepath=str(target),use_selection=True,object_types={'MESH'},
            global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',
            mesh_smooth_type='FACE',use_mesh_modifiers=False,bake_anim=False,embed_textures=False,path_mode='STRIP')
        ob.location=pt(anchor)
        boxes=[dict(center=[round(a-d,4) for a,d in zip(p,anchor)],size=sz) for p,sz in fixtures[part]]
        spec[part]=dict(name=name,pivot=anchor,boxes=boxes,lo=lo,hi=hi,triangles=len(mesh.polygons),
                          min_area=area_min,min_uv=uv_min,sha256=digest(target))
    if high:render()
    save('I02_High' if high else 'I02_Game')
    for ob in list(sc.objects):b.data.objects.remove(ob,do_unlink=True)
for part,rows in fixtures.items():
    for i,(pos,size) in enumerate(rows):
        b.ops.mesh.primitive_cube_add(size=1,location=pt(pos))
        ob=b.context.active_object
        ob.name='UBX_SM_I02_'+part+'_%02d'%i
        ob.dimensions=V(size)*.01
        b.ops.object.transform_apply(location=False,rotation=False,scale=True)
save('I02_Collision')
for kind in ('High','Game','Collision'):
    b.ops.wm.open_mainfile(filepath=str(root/('I02_'+kind+'.blend')),load_ui=False)
    obs=[ob for ob in b.context.scene.objects if ob.type=='MESH']
    assert len(obs)==(sum(map(len,fixtures.values())) if kind=='Collision' else 5)
    print('REOPENED',kind,len(obs),flush=True)
(root/'Exports'/'I02.json').write_text(json.dumps(spec,indent=2),encoding='utf8')
print('I02 BUILD OK',flush=True)
