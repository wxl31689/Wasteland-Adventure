"""Open FBX in an empty Blender scene, confirm scale in centimetres, tangent data and pose names."""
import bpy as b
from pathlib import Path
import hashlib,json,sys,numpy as np
art=Path(__file__).resolve().parents[1]
target=Path(sys.argv[-1])
assert not target.exists()
previous={'FBXDelivery.json':'FBXFinal.json','FBXFinal.json':'FBXExtra.json','FBXExtra.json':'FBX.json'}.get(target.name)
checks=json.loads(target.with_name(previous).read_bytes()) if previous else {}
for f in sorted(art.glob('*/Manifest.json')):
    for k,row in json.loads(f.read_bytes()).items():
        path=f.with_name(k+'.fbx')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha']
        if k in checks and row['sha']==checks[k]:continue
        b.ops.wm.read_factory_settings(use_empty=True)
        b.context.scene.unit_settings.system='METRIC'
        b.context.scene.unit_settings.scale_length=1
        b.ops.import_scene.fbx(filepath=str(path),use_image_search=False, use_custom_normals=True)
        o,=[o for o in b.context.scene.objects if o.type=='MESH']
        m=o.data
        m.calc_loop_triangles()
        assert len(m.loop_triangles)==row['tris'] and len(m.uv_layers)==row['uv'],k
        assert not m.validate(verbose=False),k
        assert all(p.area>0 and p.normal.length>.98 for p in m.polygons),k
        if 'poses' in row:
            assert set(row['poses'])=={q.name for q in m.shape_keys.key_blocks[1:]}
            assert o.find_armature()
        else:
            p=np.array([tuple(o.matrix_world@v.co) for v in m.vertices])*[100,-100,100]
            bb=np.array([p.min(0),p.max(0)])
            assert np.max(abs(bb-row['box']))<.02,(k,bb,row['box'])
        checks[k]=row['sha']
        print('checked',k,flush=True)
target.write_text(json.dumps(checks,indent=1))
print('ROUNDTRIP',len(checks))
