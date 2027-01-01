"""Measure the reference hulls in centimetres. Never save into the source blend."""
from pathlib import Path
import bpy as b, sys, json, numpy as np
out=Path(sys.argv[sys.argv.index('--')+1])
base=Path(__file__).resolve().parents[2]
assert b.app.build_options.cycles
print('BLENDER',b.app.version_string,'CYCLES',b.app.build_options.cycles)
index={}
for f in sorted((base/'Art14').glob('*/*Game.blend'))+sorted((base/'Art15').glob('*/Game.blend')):
    b.ops.wm.open_mainfile(filepath=str(f),load_ui=False)
    print(f.name,len(b.data.objects),flush=True)
    for o in b.data.objects:
        if o.type!='MESH':continue
        m=o.data
        key=o.name
        xyz=np.empty(len(m.vertices)*3,dtype='f')
        m.vertices.foreach_get('co',xyz)
        p=xyz.reshape(-1,3)*[100,-100,100]
        stats=dict(blend=f.relative_to(base).as_posix(),box=np.round([p.min(0),p.max(0)],4).tolist(),
            verts=len(p),tri=len(m.loop_triangles),uv=[v.name for v in m.uv_layers],mats=[x.name if x else '-' for x in m.materials],
            col=[x.name for x in m.color_attributes],pos=list(o.location),scale=list(o.scale),rot=list(o.rotation_euler),rig=o.parent.name if o.parent else None)
        if m.shape_keys:stats['keys']=[k.name for k in m.shape_keys.key_blocks]
        index.setdefault(key,[]).append(stats)
(out/'Bounds.json').write_text(json.dumps(index,indent=1))
print('COUNT',len(index),flush=True)
