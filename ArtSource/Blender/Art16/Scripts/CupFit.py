"""Isolated thumb pass. Apply once to a previously measured game rig. Never edit it in place."""
import bpy as b, sys, numpy as np, json, hashlib
from pathlib import Path
scripts=Path(__file__).resolve().parent
sys.path.insert(0,str(scripts))
from Reach import pts,put
import Opposition
args=sys.argv[sys.argv.index('--')+1:]
work=Path(args[0])
target=work/args[1]
source=(work/args[2] if len(args)>2 else scripts.parent)/'Arms'
dest=target/'Arms'
dest.mkdir(exist_ok=False,parents=True)
rig='SK_FP13_Home'
rows=json.loads((source/'Models.json').read_bytes())
row=rows[rig]
assert 'opposition' not in row
b.ops.wm.open_mainfile(filepath=str(source/(rig+'_Game.blend')),load_ui=False)
o=b.data.objects[rig]
keys=o.data.shape_keys.key_blocks
data={k.name:pts(k) for k in keys}
faces=np.empty(len(o.data.loop_triangles)*3,'i')
o.data.loop_triangles.foreach_get('vertices',faces)
Opposition.sculpt(data,faces.reshape(-1,3))
for key in keys:put(key,data[key.name])
o.data.update()
b.context.view_layer.update()
b.ops.object.select_all(action='DESELECT')
o.select_set(True)
o.parent.select_set(True)
b.context.view_layer.objects.active=o
fbx=dest/(rig+'.fbx')
assert 'FINISHED' in b.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'ARMATURE','MESH'},
    apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE',
    use_mesh_modifiers=False,bake_anim=False,colors_type='SRGB',path_mode='STRIP',embed_textures=False,add_leaf_bones=False)
row['opposition']=row['sha']
row['sha']=hashlib.sha256(fbx.read_bytes()).hexdigest()
for version in ['Game','High']:
    o=b.data.objects[rig]
    if version=='High':
        m=o.modifiers.new('Digital double','SUBSURF')
        m.levels=m.render_levels=1
    path=dest/(rig+'_'+version+'.blend')
    assert 'FINISHED' in b.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    b.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    assert [k.name for k in b.data.objects[rig].data.shape_keys.key_blocks][1:]==row['poses']
(dest/'Models.json').write_text(json.dumps(rows,indent=1))
import PoseQA
