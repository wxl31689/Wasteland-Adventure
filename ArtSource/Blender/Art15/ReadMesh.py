"""Import an immutable LOD0 snapshot. UE centimetres map to Blender (+X,-Y,+Z) metres."""
import bpy as b, bmesh, numpy as np, json, sys, hashlib
from pathlib import Path
from mathutils import Matrix
work=Path(sys.argv[sys.argv.index('--')+1])
data=json.loads((work/'Census.json').read_bytes())
rows={x['name']:x for x in data['items'].values() if x['kind']=='source'}
def array(seq,key,n=3,typ='f'):
    a=np.empty(len(seq)*n,dtype=typ)
    seq.foreach_get(key,a)
    return a.reshape((-1,n))
def bounds(mesh):
    verts=array(mesh.vertices,'co')*[100,-100,100]
    return np.array([verts.min(0),verts.max(0)])
def take(name):
    f=work/'Raw'/(name+'.fbx')
    assert hashlib.sha256(f.read_bytes()).hexdigest()==rows[name]['fbx']
    b.ops.object.select_all(action='DESELECT')
    b.ops.import_scene.fbx(filepath=str(f),use_image_search=False,use_custom_normals=True)
    obj,=[ob for ob in b.context.selected_objects if ob.type=='MESH']
    m=obj.data
    m.transform(obj.matrix_world)
    obj.matrix_world=Matrix.Identity(4)
    m.update()
    obj.name=name
    return obj
if __name__=='__main__':
    b.ops.wm.read_factory_settings(use_empty=True)
    for k in ['SM_Campus_Treatment_Wood','SM_Opening_Glaze_Ceramic_Detail','SM_GS_Fig_Trunk_Bark','SM_Campus_Clinic_Letters_Detail','SM_Arrival_Falling_Nickel_Detail','SM_CH_LeafA']:
        if k not in rows:continue
        obj=take(k)
        m=obj.data
        bm=bmesh.new()
        bm.from_mesh(m)
        pre=len(bm.verts)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1.e-6)
        bm.normal_update()
        print(k,'bounds',bounds(m).round(2).tolist(),'target',rows[k]['box'],'faces',len(m.polygons),'verts',pre,len(bm.verts),'sharp',sum(e.is_manifold and e.calc_face_angle()>1.2 for e in bm.edges),'colors',len(m.color_attributes),'uv',len(m.uv_layers),flush=True)
        bm.free()
