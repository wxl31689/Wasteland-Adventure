"""Inspect all FP10 shape keys and their transitions in Blender, in centimetres.
Use -- FP10_Game.blend NEW.json. Self-query the continuous skin separately
from joined clothing and inset nails which intentionally overlap their seat.
"""
from pathlib import Path
import sys
import json
import hashlib
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

source,out = map(Path,sys.argv[sys.argv.index('--')+1:])
assert not out.exists()
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
hand = bpy.data.objects['SK_FP10_Mercer']
me = hand.data
n = 21907
tri = np.empty(len(me.polygons)*3,'i')
me.polygons.foreach_get('vertices',tri)
tri = tri.reshape(-1,3)
tri = tri[(tri<n).all(axis=1)]
keys = me.shape_keys.key_blocks
report = dict(sha256=hashlib.sha256(source.read_bytes()).hexdigest(),vertices=len(me.vertices),
              triangles=len(me.polygons),keys=list(keys.keys()),skin_faces=len(tri),samples=[])
poses = {}
for key in keys:
    p = np.empty(len(me.vertices)*3,'f')
    key.data.foreach_get('co',p)
    poses[key.name] = p.reshape(-1,3)[:n]*[100,-100,100]
base = poses['Basis']
for k1,k2 in [('Basis','Basis'),('Relax','Hook'),('Hook','Phone'),('Phone','Phone')]:
    for w in ([0] if k1==k2 else [0,.25,.5,.75]):
        p = poses[k1]*(1-w)+poses[k2]*w
        bvh = BVHTree.FromPolygons(p.tolist(),tri.tolist(),all_triangles=True)
        pairs = [(a,b) for a,b in bvh.overlap(bvh) if a<b and set(tri[a]).isdisjoint(tri[b])]
        s = dict(start=k1,end=k2,weight=w,skin_intersections=len(pairs),
                 bounds_cm=np.stack([p.min(0),p.max(0)]).round(4).tolist())
        if pairs:
            hit = base[tri[np.array(pairs).ravel()]].reshape(-1,3)
            s['regions'] = [hit.min(0).round(2).tolist(),hit.max(0).round(2).tolist()]
        report['samples'].append(s)
        print(k1,w,len(pairs),s.get('regions',''),flush=True)
report['complete'] = not any(s['skin_intersections'] for s in report['samples'])
with out.open('x') as file:
    json.dump(report,file,indent=2)
if not report['complete']:
    raise RuntimeError('Skin folds intersect')
