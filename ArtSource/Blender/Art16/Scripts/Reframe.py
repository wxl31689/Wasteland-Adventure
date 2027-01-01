"""Blender 4.5: export explicit, orthogonal corner frames only for measured UE buffer failures."""
from pathlib import Path
import hashlib, json, sys
import bpy as b
import numpy as np
from unittest.mock import patch
from io_scene_fbx import export_fbx_bin as exporter, parse_fbx
source=Path(__file__).resolve().parent
sys.path.insert(0,str(source))
from Foundry import refine
args=sys.argv[sys.argv.index('--')+1:]
work=Path(args[0])
folder=work/args[1]
folder.mkdir(exist_ok=False)
survey=json.loads((work/'FrameSurvey.json').read_bytes())
bad={k for k,v in survey.items() if v['before']['bad']}
assert bad
def array(seq,key,width=3,typ='f'):
    result=np.empty(width*len(seq),typ)
    seq.foreach_get(key,result)
    return result.reshape(-1,width)

def safe(v,fallback):
    d=np.linalg.norm(v,axis=1)
    good=np.isfinite(d)&(d>1.e-13)
    result=np.array(fallback,dtype=float,copy=True)
    result[good]=v[good]/d[good,None]
    return result
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def resolve(o):
    m=o.data
    assert len(m.loops)==3*len(m.polygons)
    index=array(m.loops,'vertex_index',1,'i').ravel()
    points=array(m.vertices,'co').astype('d')[index].reshape(-1,3,3)
    a=points[:,1]-points[:,0]
    c=points[:,2]-points[:,0]
    base=np.zeros_like(c)
    base[:,2]=1
    face=safe(np.cross(a,c),base)
    nm=array(m.corner_normals,'vector').astype('d')
    broken=~np.isfinite(nm).all(1)|(np.linalg.norm(nm,axis=1)<.95)
    if broken.any():
        nm[broken]=np.repeat(face,3,axis=0)[broken]
        m.normals_split_custom_set(nm)
        m.update()
    nm=array(m.corner_normals,'vector').astype('d')
    if abs(np.linalg.norm(nm,axis=1)-1).max()>=.0005:
        m.polygons.foreach_set('use_smooth',np.zeros(len(m.polygons),dtype=bool))
        m.normals_split_custom_set(np.repeat(face,3,axis=0))
        m.update()
        nm=array(m.corner_normals,'vector').astype('d')
    assert abs(np.linalg.norm(nm,axis=1)-1).max()<.0005,(o.name,np.min(np.linalg.norm(nm,axis=1)))
    # Use UV0 gradients in double precision. A collapsed island has no preferred
    # direction, so project its longest edge onto the corner's tangent plane.
    uv=array(m.uv_layers[0].data,'uv',2).astype('d').reshape(-1,3,2)
    x,y=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
    det=x[:,0]*y[:,1]-x[:,1]*y[:,0]
    valid=np.abs(det)>1.e-12
    axis=np.where((np.linalg.norm(a,axis=1)>np.linalg.norm(c,axis=1))[:,None],a,c)
    tx=np.array(axis)
    tx[valid]=((a*y[:,1,None]-c*x[:,1,None])[valid]/det[valid,None])
    tx=np.repeat(tx,3,axis=0)
    ref=np.eye(3)[np.argmin(np.abs(nm),axis=1)]
    fallback=np.cross(ref,nm)
    fallback/=np.linalg.norm(fallback,axis=1)[:,None]
    tx=safe(tx-nm*(tx*nm).sum(1)[:,None],fallback)
    # Remove residual parallel components on nearly collinear faces.
    by=safe(np.cross(nm,tx),np.cross(nm,fallback))
    tx=np.cross(by,nm)
    by*=np.repeat(np.where(det<0,-1.,1.),3)[:,None]
    for d in [tx,by]:
        assert np.isfinite(d).all() and abs((nm*d).sum(1)).max()<.0005
    return {b'Tangents':tx,b'Binormals':by},int((~valid).sum())

def write(o,path):
    basis,repair=resolve(o)
    native=exporter.elem_data_single_float64_array
    def channels(parent,key,values):
        if key in basis:
            assert values.size==basis[key].size
            values=basis[key].reshape(values.shape)
        return native(parent,key,values)
    b.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    b.context.view_layer.objects.active=o
    # Override the two arrays in memory for this export only.
    with patch.object(exporter,'elem_data_single_float64_array',channels):
        assert 'FINISHED' in b.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},
            apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE',
            use_tspace=True,use_mesh_modifiers=False,bake_anim=False,colors_type='SRGB',path_mode='STRIP',embed_textures=False)
    def flat(node):
        yield node
        for item in node.elems:yield from flat(item)
    root,_=parse_fbx.parse(str(path))
    found={node.id:np.asarray(node.props[0]).reshape(-1,3) for node in flat(root) if node.id in basis}
    assert found.keys()==basis.keys()
    for key,vec in found.items():assert np.max(abs(vec-basis[key]))<.0001
    return repair

fixed=set()
for group in ('Wards','Campus','Town','Layers'):
    original=source.parent/group
    models=json.loads((original/'Models.json').read_bytes())
    targets=set(models)&bad
    if not targets:continue
    b.ops.wm.open_mainfile(filepath=str(original/'Game.blend'),load_ui=False)
    stage=folder/group
    stage.mkdir()
    for name in sorted(targets):
        row=models[name]
        o=b.data.objects[name]
        path=stage/(name+'.fbx')
        assert row['sha']==digest(original/path.name)
        row['beforeFrame']=row['sha']
        m=o.data
        v=array(m.vertices,'co')
        points=v[array(m.loops,'vertex_index',1,'i').ravel()].reshape(-1,3,3).astype('d')
        raw=np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0])
        lengths=np.linalg.norm(raw,axis=1)
        normlen=np.linalg.norm(array(m.polygons,'normal'),axis=1)
        cull=np.flatnonzero((lengths<1.e-12)|(normlen<.9))
        if len(cull):
            import bmesh
            bm=bmesh.new()
            bm.from_mesh(m)
            bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm,geom=[bm.faces[int(i)] for i in cull],context='FACES_ONLY')
            bm.to_mesh(m)
            bm.free()
            m.update()
            assert len(m.vertices)==row['verts'] and np.max(abs(array(m.vertices,'co')-v))<1.e-7
            row['tris']=len(m.loop_triangles)
            row['zeroNormals']=len(cull)
            print('ZERO',name,len(cull),flush=True)
        row['frameFallback']=write(o,path)
        row['sha']=digest(path)
        row['explicitFrames']=True
        fixed.add(name)
        print('FRAME',group,name,row['frameFallback'],flush=True)
    for version in ['Game','High']:
        if version=='High':
            for name,row in models.items():refine(b.data.objects[name],name,row)
        path=stage/(version+'.blend')
        assert 'FINISHED' in b.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
        b.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
        for key in targets:assert len(b.data.objects[key].data.loop_triangles)==models[key]['tris']
    (stage/'Models.json').write_text(json.dumps(models,indent=1))
assert fixed==bad
print('ART16 FRAMES_OK',len(bad),flush=True)
