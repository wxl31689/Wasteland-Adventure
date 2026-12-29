"""Build independent, per-finger contact poses. Blender 4.5, --python Fingers.py -- NEW_DIR"""
from pathlib import Path
import hashlib
import json
import sys

import bpy as b
import numpy as np
from mathutils.bvhtree import BVHTree

ART = Path(__file__).resolve().parents[1]
NAME = 'SK_FP12_Home'
SKIN = 21907
SOURCE = ART.parent/'Hands11/HomeHand.blend'
PROFILE = ART/'Profile.json'
out = Path(sys.argv[-1])
out.mkdir(parents=True, exist_ok=False)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def points(rows, field='co', dtype='f'):
    v = np.empty(len(rows)*3, dtype)
    rows.foreach_get(field, v)
    return v.reshape(-1, 3)


def smooth(a, c, y):
    t = np.clip((y-a)/(c-a), 0, 1)
    return t*t*(3-2*t)


assert digest(SOURCE) == '389cbee47f9aa5b7c02b69c01078a631029a76da81476c10da23f223379222f5'
profile = json.loads(PROFILE.read_bytes())
b.ops.wm.open_mainfile(filepath=str(SOURCE), load_ui=False)
obj = b.data.objects['SK_FP11_Home']
obj.name = obj.data.name = NAME
m = obj.data
m.calc_loop_triangles()
triangles = points(m.loop_triangles, 'vertices', 'i')
skin = triangles[triangles.max(axis=1) < SKIN]
keys = m.shape_keys.key_blocks
v = {k.name: points(k.data)*[100,-100,100] for k in keys}
y = v['Basis'][:,1]
assert b.context.scene.unit_settings.system == 'METRIC'
assert b.context.scene.unit_settings.scale_length == 1
assert len(y) == 34101 and len(m.uv_layers) == 1 and len(skin)>40000

# Use FP11's web spaces in the rest pose. Nails follow the same spatial masks.
def weights(values):
    w = np.full(len(y),values[0])
    for bounds, digit in zip([(-2.2,-1.79),(.20,.49),(2.42,2.82)],values[1:]):
        w += (digit-w)*smooth(*bounds,y)
    # A span measures two fingertips. The thumb's share is an approximation.
    opposition = .6*values[0]+.4*values[1]
    w += (opposition-w)*smooth(-4.12,-4.77,y)
    return w[:,None]


def check(points):
    tree = BVHTree.FromPolygons(points[:SKIN].tolist(), skin.tolist(), all_triangles=True)
    return sum(1 for i,j in tree.overlap(tree) if i<j and set(skin[i]).isdisjoint(skin[j]))


tests = []
for ready, mid, end in [('Cage','Wrap','Cup'), ('Hook','Catch','Phone'), ('KnobReady','Seat','Knob')]:
    names = [end+'Touch', mid, end+'Load']
    for name, vec in zip(names, profile['closure25_50_75']):
        pose = v[ready]+weights(vec)*(v[end]-v[ready])
        shape = keys.get(name) or obj.shape_key_add(name=name, from_mix=False)
        shape.data.foreach_set('co', (pose*[.01,-.01,.01]).astype('f').ravel())
        v[name] = points(shape.data)*[100,-100,100]
    track = [ready,*names,end]
    for a,c in zip(track,track[1:]):
        for blend in [.25,.5,.75,1.]:
            hits = check(v[a]+(v[c]-v[a])*blend)
            tests.append([a,c,blend,hits])
            if hits:
                print('FP12 fold',tests[-1],flush=True)

(out/'Topology.json').write_text(json.dumps(tests,indent=1),encoding='utf8')
assert not any(t[-1] for t in tests)
for k in keys:
    k.value = 0
b.ops.object.select_all(action='DESELECT')
obj.select_set(True)
obj.parent.select_set(True)
b.context.view_layer.objects.active = obj
fbx = out/(NAME+'.fbx')
blend = out/'HomeHand.blend'
assert 'FINISHED' in b.ops.export_scene.fbx(filepath=str(fbx), use_selection=True,
    object_types={'ARMATURE','MESH'}, global_scale=1, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE',
    axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE', use_mesh_modifiers=False, bake_anim=False,
    embed_textures=False, colors_type='SRGB', add_leaf_bones=False, path_mode='STRIP')
b.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)
b.ops.wm.open_mainfile(filepath=str(blend), load_ui=False)
reopened = b.data.objects[NAME].data
assert len(reopened.vertices)==34101 and set(reopened.shape_keys.key_blocks.keys())==set(v)
assert len(reopened.uv_layers)==1 and len(v)==21 and len(tests)==48
info = dict(poses=list(v)[1:], source=digest(SOURCE), profile=digest(PROFILE),
            files={p.name:digest(p) for p in (blend,fbx)})
(out/'Shapes.json').write_text(json.dumps(info,indent=1),encoding='utf8')
print('FP12 exported',NAME,len(tests),len(v)-1,flush=True)
