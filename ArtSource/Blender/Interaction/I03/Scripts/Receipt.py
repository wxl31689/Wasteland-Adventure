"""Blender 4.5 background --python Receipt.py -- PR01_Game.blend Print.bmp NEW_FOLDER
The print plate comes from Lettering.ps1. Geometry is a local copy of the
existing breakfast slip, with the PR01 export convention baked into its axes.
"""
from pathlib import Path
import hashlib
import sys
import json
import math
import struct
import bpy as b
import bmesh
import numpy as np
from mathutils import Vector

sys.dont_write_bytecode = True
base = Path(__file__).resolve().parents[2]/'I02Hand/Scripts'
sys.path.insert(0,str(base))
from Skin import write_png, field, bell

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def paper(plate,out):
    bits = plate.read_bytes()
    assert bits[:2]==b'BM' and struct.unpack_from('<iiHH',bits,18)==(2048,2048,1,24)
    offset, = struct.unpack_from('<I',bits,10)
    # First and second impressions, each occupies one half of the sheet.
    ink = np.frombuffer(bits,'B',2048*2048*3,offset).reshape(2,1024,2048,3)[::-1,::-1,:,::-1].astype('f')
    colors = np.empty_like(ink)
    normal = np.empty_like(ink)
    packed = np.empty_like(ink)
    rng = np.random.default_rng(481)
    v,u = np.mgrid[:1024,:2048].astype('f')
    x,y = (u-32)/1984,(v-30)/964
    for i in range(2):
        grain = rng.standard_normal(x.shape,dtype='f')
        mote = field(rng,x,y,644,271)
        blot = field(rng,x,y,25,16)
        paper_fibre = field(rng,x,y,149,675)
        edge = np.minimum(np.minimum(x,1-x)*16,np.minimum(y,1-y)*8.4)
        wear = (17+2.22*blot+2*grain)*bell(edge/.135)
        fold = x-.493-.009*y-.0006*blot
        crease = -11*bell(fold/.005)+8*bell((fold-.008)/.006)
        perf = bell((x-.759)/.0018)*np.maximum(0,np.sin(201*y))
        fibre = 3.6*grain+2.6*blot+1.7*mote+1.9*paper_fibre
        ghost = np.mean((255-ink[1-i,::-1]),axis=2)*.043
        pigment = (255-ink[i])*(.965-.057*grain-.038*mote-.02*blot)[...,None]
        tint = fibre+crease-ghost-27*perf
        colors[i] = [242,226,191]+tint[...,None]-wear[...,None]*[.69,1,1.12]-pigment*[.97,.95,.83]
        height = .024*grain+.037*paper_fibre+.12*crease-.31*perf-.00029*pigment.mean(axis=2)
        dy,dx = np.gradient(height)
        n = np.stack([-dx,-dy,np.ones_like(dx)],axis=2)
        normal[i] = 127.5*(1+n/np.linalg.norm(n,axis=2,keepdims=True))
        packed[i,:,:,0] = 252-perf*16
        packed[i,:,:,1] = 196+grain*5+paper_fibre*7-.134*pigment.mean(axis=2)
        packed[i,:,:,2] = 0
    for key,values in [('BaseColor',colors),('Normal',normal),('ORM',packed)]:
        write_png(out/('T_I03_'+key+'.png'),values.reshape(2048,2048,3).clip(0,255).astype('B'))


def parchment(out):
    mat = b.data.materials.new('M_I03_Paper')
    mat.use_nodes = True
    nodes,link = mat.node_tree.nodes,mat.node_tree.links.new
    bs = nodes.get('Principled BSDF')
    def tex(key,y):
        node = nodes.new('ShaderNodeTexImage')
        node.location = (-880,y)
        node.image = b.data.images.load(str(out/('T_I03_'+key+'.png')))
        node.image.colorspace_settings.name = 'sRGB' if key=='BaseColor' else 'Non-Color'
        node.image.pack()
        return node.outputs[0]
    link(tex('BaseColor',485),bs.inputs['Base Color'])
    split = nodes.new('ShaderNodeSeparateColor')
    split.location = (-430,31)
    link(tex('ORM',88),split.inputs[0])
    link(split.outputs[1],bs.inputs['Roughness'])
    normal = nodes.new('ShaderNodeNormalMap')
    normal.location = (-375,-355)
    flip = nodes.new('ShaderNodeRGBCurve')
    flip.location = (-627,-355)
    flip.mapping.curves[1].points[0].location = (0,1)
    flip.mapping.curves[1].points[-1].location = (1,0)
    flip.mapping.update()
    link(tex('Normal',-243),flip.inputs['Color'])
    link(flip.outputs['Color'],normal.inputs['Color'])
    link(normal.outputs['Normal'],bs.inputs['Normal'])
    return mat


def master(src,out):
    with b.data.libraries.load(str(src),link=False) as (raw,loaded):
        loaded.objects = [name for name in raw.objects if name.endswith('_PickupSlip')]
    original, = loaded.objects
    assert len(original.data.vertices)==210
    mesh = original.data.copy()
    mesh.name = 'SM_I03_Receipt'
    for vert in mesh.vertices:
        vert.co.x *= -1
        vert.co.y *= -1
    mesh.materials.clear()
    mesh.materials.append(parchment(out))
    while mesh.uv_layers:
        mesh.uv_layers.remove(mesh.uv_layers[0])
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert bm.calc_volume(signed=True)>0
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    layer = mesh.uv_layers.new(name='PrintedFaces')
    for face in mesh.polygons:
        face.material_index = 0
        face.use_smooth = False
        for index,loop in enumerate(face.loop_indices):
            p = mesh.vertices[mesh.loops[loop].vertex_index].co
            # Local -X runs to the right when read. The reverse turns on X.
            u = .5-p.x/.16
            v = .5+p.y/.084
            px = 32+1984*u
            py = 30+964*v if face.normal.z>0 else 1054+964*(1-v)
            if abs(face.normal.z)<.6:
                px,py = [(15,448),(15,550),(24,549)][index]
            layer.data[loop].uv = (px/2048,1-py/2048)
        a,c,d = [layer.data[j].uv for j in face.loop_indices]
        assert abs((c-a).cross(d-a))>1.e-9
    assert not mesh.validate()
    obj = b.data.objects.new(mesh.name,mesh)
    b.context.collection.objects.link(obj)
    b.context.view_layer.objects.active = obj
    obj.select_set(True)
    return obj


def review(obj,out):
    sc = b.context.scene
    sc.world = b.data.worlds.new('Studio')
    sc.world.color = (.17,.18,.22)
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 16
    sc.cycles.use_denoising = True
    sc.render.resolution_x = 1184
    sc.render.resolution_y = 1296
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    obj.location = (0,-.049,0)
    back = obj.copy()
    back.name = 'Back_Proof'
    b.context.collection.objects.link(back)
    back.location = (0,.049,.00418)
    back.rotation_euler = (math.pi,0,0)
    b.ops.mesh.primitive_plane_add(size=2)
    mat = b.data.materials.new('Studio_Slate')
    mat.diffuse_color = (.045,.064,.073,1)
    b.context.object.data.materials.append(mat)
    for pos,power,w,color in [((.26,.12,.293),4.7,.232,(1,.89,.76)),
                              ((-.16,-.17,.199),1.41,.267,(.81,.903,1))]:
        b.ops.object.light_add(type='AREA',location=pos)
        lamp = b.context.object
        lamp.rotation_euler = (-lamp.location).to_track_quat('-Z','Y').to_euler()
        lamp.data.energy,lamp.data.size,lamp.data.color = power,w,color
    b.ops.object.camera_add(location=(.019,.032,.435))
    sc.camera = b.context.object
    # Front reads with -X to the right and -Y up in Blender.
    sc.camera.rotation_euler = (math.radians(4.2),math.radians(-2.5),math.pi)
    sc.camera.data.lens = 72
    sc.camera.data.clip_start = .02
    sc.render.filepath = str(out/'BothSides.png')
    b.ops.render.render(write_still=True)


def main(src,plate,out):
    assert sha(src)=='8bcf5fb7f47b5eb2bc4230f39e5f1c0168f8ac64c73af88cd953d25cf9c59026'
    out.mkdir(parents=True,exist_ok=False)
    b.ops.wm.read_factory_settings(use_empty=True)
    sc = b.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1
    paper(plate,out)
    obj = master(src,out)
    coords = np.array([v.co[:] for v in obj.data.vertices])*[100,-100,100]
    print('I03 paper',coords.min(0),coords.max(0),len(obj.data.polygons),flush=True)
    fbx = out/(obj.name+'.fbx')
    assert 'FINISHED' in b.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},
        global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',
        mesh_smooth_type='FACE',bake_anim=False,embed_textures=False,path_mode='STRIP')
    for screen in b.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp = area.spaces.active
                sp.overlay.show_overlays = False
                sp.shading.color_type = 'TEXTURE'
                sp.region_3d.view_location = (0,0,0)
                sp.region_3d.view_distance = .19
                sp.region_3d.view_rotation = (0,0,0,1)
    file = out/'Receipt_Game.blend'
    b.ops.wm.save_as_mainfile(filepath=str(file),compress=True)
    sub = obj.modifiers.new('Closeup','SUBSURF')
    sub.levels,sub.render_levels = 1,2
    high = out/'Receipt_High.blend'
    b.ops.wm.save_as_mainfile(filepath=str(high),compress=True)
    b.ops.wm.open_mainfile(filepath=str(high),load_ui=False)
    assert b.data.objects['SM_I03_Receipt'].modifiers[-1].type=='SUBSURF'
    b.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
    obj = b.data.objects['SM_I03_Receipt']
    assert len(obj.data.uv_layers)==1 and not obj.modifiers
    info = dict(source=sha(src),plate=sha(plate),fbx=sha(fbx),low=coords.min(0).tolist(),
                high=coords.max(0).tolist(),triangles=len(obj.data.polygons))
    (out/'Receipt.json').write_text(json.dumps(info,indent=1))
    review(obj,out)
    print('I03 Receipt complete',flush=True)


if __name__=='__main__':
    main(*map(Path,sys.argv[sys.argv.index('--')+1:]))
