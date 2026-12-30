"""Regenerate only warning packages with an explicit tangent space and well conditioned bevel strips."""
from pathlib import Path
import sys,json,hashlib,re
import bpy as b,numpy as np
from unittest.mock import patch
from io_scene_fbx import export_fbx_bin as exporter, parse_fbx
src=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(src))
from ReadMesh import array,work
folder=src/'Models'
stage=work/sys.argv[-1]
stage.mkdir(exist_ok=False)
warn=set()
for p in work.glob('In*.log'):
    warn.update(re.findall(r'FBXImport: Warning: (SM_[A-Za-z0-9_]+)',p.read_text(encoding='utf8',errors='ignore')))
ledger=json.loads((folder/'Ledger.json').read_bytes())
b.ops.wm.open_mainfile(filepath=str(folder/'Game.blend'),load_ui=False)
for k in sorted(warn):
    ob=b.data.objects[k]
    m=ob.data
    t=array(m.uv_layers.active.data,'uv',2).reshape(-1,3,2)
    p,q,r=t.transpose(1,0,2)
    x,y=q-p,r-p
    area=abs(x[:,0]*y[:,1]-x[:,1]*y[:,0])
    # Extremely narrow bevel strips can lose a derivative at FBX precision.
    # Reproject those triangles only, preserving the old UV centre.
    fix=np.flatnonzero(area<.000004)
    for j in fix:
        f=m.polygons[int(j)]
        pts=[m.vertices[i].co for i in f.vertices]
        axis=max([pts[i]-pts[i-1] for i in range(3)],key=lambda v:v.length).normalized()
        cross=f.normal.cross(axis).normalized()
        shape=np.array([(axis.dot(p-pts[0]),cross.dot(p-pts[0])) for p in pts])
        shape-=shape.mean(0)
        shape*=np.array([.007,.007])/np.maximum(np.ptp(shape,axis=0),1.e-12)
        t[j]=t[j].mean(0)+shape
    m.uv_layers.active.data.foreach_set('uv',t.ravel())
    m.update()
    # The original split normals belonged to the uncut boxes. Rebuild from the final triangles.
    m.polygons.foreach_set('use_smooth',np.zeros(len(m.polygons),dtype=bool))
    m.normals_split_custom_set(np.repeat(array(m.polygons,'normal'),3,axis=0))
    m.update()
    # Use the actual UV derivatives. Mikk's angle-weighted average can give
    # zero weight at pointed corners even though the derivative is well defined.
    # These surfaces are flat shaded, so use the face gradient in double precision.
    xyz=array(m.vertices,'co').astype('d')[array(m.loops,'vertex_index',1,'i').ravel()].reshape(-1,3,3)
    first,second,third=xyz.transpose(1,0,2)
    a,c=second-first,third-first
    p,q,r=t.astype('d').transpose(1,0,2)
    x,y=q-p,r-p
    det=x[:,0]*y[:,1]-x[:,1]*y[:,0]
    assert np.min(abs(det))>1e-12,k
    tangent=(a*y[:,1,None]-c*x[:,1,None])/det[:,None]
    bitangent=(c*x[:,0,None]-a*y[:,0,None])/det[:,None]
    def unit(v):return v/np.linalg.norm(v,axis=1)[:,None]
    nm=unit(array(m.corner_normals,'vector').astype('d'))
    tangent=np.repeat(tangent,3,axis=0)
    bitangent=np.repeat(bitangent,3,axis=0)
    tx=unit(tangent-nm*(nm*tangent).sum(1)[:,None])
    by=unit(np.cross(nm,tx))
    by*=np.sign((by*bitangent).sum(1))[:,None]
    basis={b'Tangents':tx,b'Binormals':by}
    native=exporter.elem_data_single_float64_array
    # Supply our two loop channels only for the current export. No changes to
    # Blender files, persistent preferences or the installed FBX add-on.
    def channels(parent,key,values):
        if key in basis:
            assert values.size==basis[key].size
            values=basis[key].reshape(values.shape)
        return native(parent,key,values)
    f=stage/(k+'.fbx')
    b.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    b.context.view_layer.objects.active=ob
    with patch.object(exporter,'elem_data_single_float64_array',channels):
        assert 'FINISHED' in b.ops.export_scene.fbx(filepath=str(f),use_selection=True,object_types={'MESH'},
        apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE',
        use_tspace=True,use_mesh_modifiers=False,bake_anim=False,colors_type='SRGB',path_mode='STRIP',embed_textures=False)
    ledger[k]['sha']=hashlib.sha256(f.read_bytes()).hexdigest()
    ledger[k]['explicitFrames']=True
    ledger[k]['stripUV']=len(fix)
    print('ART15 tangent',k,len(fix),flush=True)
assert 'FINISHED' in b.ops.wm.save_as_mainfile(filepath=str(stage/'Game.blend'),compress=True)
(stage/'Ledger.json').write_text(json.dumps(ledger,indent=1))
b.ops.wm.open_mainfile(filepath=str(stage/'Game.blend'),load_ui=False)
for k in warn:
    ob=b.data.objects[k]
    assert len(ob.data.polygons)==ledger[k]['Game']['tris']
b.ops.wm.read_factory_settings(use_empty=True)
for k in warn:
    b.ops.import_scene.fbx(filepath=str(stage/(k+'.fbx')),use_image_search=False)
    ob,=[o for o in b.context.selected_objects if o.type=='MESH']
    assert len(ob.data.polygons)==ledger[k]['Game']['tris']
    def flat(node):
        yield node
        for item in node.elems:yield from flat(item)
    root,_=parse_fbx.parse(str(stage/(k+'.fbx')))
    channels={node.id:np.asarray(node.props[0]).reshape(-1,3) for node in flat(root)
              if node.id in (b'Normals',b'Tangents',b'Binormals')}
    assert len(channels)==3
    index=next(np.asarray(node.props[0]) for node in flat(root) if node.id==b'NormalsIndex')
    if len(index)==len(ob.data.vertices):index=index[array(ob.data.loops,'vertex_index',1,'i').ravel()]
    channels[b'Normals']=channels[b'Normals'][index]
    for vec in channels.values():
        assert len(vec)==len(ob.data.loops) and np.max(abs(np.linalg.norm(vec,axis=1)-1))<.001,k
    for v1,v2 in ((b'Tangents',b'Normals'),(b'Binormals',b'Normals'),(b'Tangents',b'Binormals')):
        err=abs((channels[v1]*channels[v2]).sum(1)).max()
        assert err<.001,(k,v1,v2,err,channels[v1][0],channels[v2][0])
print('ART15 FRAMES_OK',len(warn))
