"""Double-sided cast brass inscription to D01. Original beam, mounting face and opening unchanged."""
from math import pi
from mathutils import Vector,Matrix
import bpy as b,bmesh
def lettering(hero):
    b.ops.wm.read_factory_settings(use_empty=True)
    sc=b.context.scene
    sc.unit_settings.system='METRIC'
    sc.unit_settings.scale_length=1
    sc.render.engine='CYCLES'
    f=b.data.curves.new('Sanitarium','FONT')
    f.body='CEDAR HOLLOW SANITARIUM'
    f.font=b.data.fonts.load('C:/Windows/Fonts/timesbd.ttf')
    f.space_character=1.19
    f.resolution_u=9 if hero else 4
    f.extrude=.014
    f.bevel_depth=.0024 if hero else 0
    f.bevel_resolution=2 if hero else 1
    o=b.data.objects.new('Casting',f)
    sc.collection.objects.link(o)
    b.context.view_layer.update()
    src=b.data.meshes.new_from_object(o.evaluated_get(b.context.evaluated_depsgraph_get()))
    b.data.objects.remove(o,do_unlink=True)
    for j,size in enumerate([5.513,.238]):
        lo=min(v.co[j] for v in src.vertices)
        hi=max(v.co[j] for v in src.vertices)
        for v in src.vertices:v.co[j]=((v.co[j]-lo)/(hi-lo)-.5)*size
    bm=bmesh.new()
    for s in (-1,1):
        tmp=src.copy()
        tmp.transform(Matrix.Translation((0,s*.185,.003))@Matrix.Rotation(pi if s==1 else 0,4,'Z')@Matrix.Rotation(pi/2,4,'X'))
        bm.from_mesh(tmp)
        b.data.meshes.remove(tmp)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000003)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=1.e-7)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.delete(bm,geom=[p for p in bm.faces if p.calc_area()<1.e-8],context='FACES')
    me=b.data.meshes.new('Inscription')
    bm.to_mesh(me)
    bm.free()
    me.update()
    uv=me.uv_layers.new(name='Surface')
    for face in me.polygons:
        axis=max(range(3),key=lambda j:abs(face.normal[j]))
        for j in face.loop_indices:
            co=me.vertices[me.loops[j].vertex_index].co
            uv.data[j].uv=[v for i,v in enumerate(co) if i!=axis]
    mat=b.data.materials.new('Dull_gilt')
    mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(.576,.437,.282,1)
    bs.inputs['Roughness'].default_value=.599
    bs.inputs['Metallic'].default_value=.39
    me.materials.append(mat)
    ob=b.data.objects.new('SM_CH_Type',me)
    sc.collection.objects.link(ob)
    ob['inscription']=f.body
    return ob
