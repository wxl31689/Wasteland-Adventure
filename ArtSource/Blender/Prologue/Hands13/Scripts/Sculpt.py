"""Blender 4.5 | --background --python Sculpt.py -- NEW_FOLDER
Bake the measured timing into the finger shapes, retaining the original prop anchors.
"""
from pathlib import Path
import hashlib
import json
import sys

import bpy as b
from mathutils.bvhtree import BVHTree
import numpy as np

SKIN = 21907
NAIL = slice(SKIN + 4*258, SKIN + 5*258)
# Large pre-contact thumb rotations require intermediates to avoid chord shortening.
ARCS = [('Fan', 'Cage', 'Oppose'), ('Relax', 'Hook', 'PreHook'),
        ('Relax', 'KnobReady', 'PreKnob'), ('Slide', 'Tuck', 'Below'),
        ('Relax', 'Fan', 'Unfold'), ('Relax', 'Slide', 'ReachNote')]


def fade(a, c, v):
    u = np.clip((v-a)/(c-a), 0, 1)
    return u*u*(3-2*u)


def closest_rotation(a, b):
    u, _, v = np.linalg.svd((a-a.mean(0)).T @ (b-b.mean(0)))
    if np.linalg.det(u@v) < 0:
        u[:, -1] *= -1
    return u@v


def fingers(y, t):
    w = np.full_like(y, t[1])
    for band, d in zip([(-2.2, -1.79), (.20, .49), (2.42, 2.82)], t[2:]):
        w += (d-w)*fade(*band, y)
    w += (t[0]-w)*fade(-4.12, -4.77, y)
    return w[:, None]


def poses(home, slip, tracks, faces):
    q = {k: v.copy() for k, v in home.items()}
    q.update({k: slip[k].copy() for k in ['Slide', 'Tuck', 'Paper', 'Cradle']})
    rest = q['Basis']
    x, y, z = rest.T
    thumb = (np.arange(len(x)) < SKIN) & (y < -4.68)
    distal = thumb & (x > 8.77)
    weight = fade(7.19, 9.29, x) * fade(-4.48, -4.66, y) * fade(13, 11.75, x)
    weight[SKIN:] = 0
    weight[NAIL] = 1
    for action, opened, held, middle, loose in [
            ('Cup','Cage','Cup','Wrap','Peel'), ('Phone','Hook','Phone','Catch','Loosen'),
            ('Door','KnobReady','Knob','Seat','Free')]:
        a, b = home[opened], home[held]
        for label, i in zip((held+'Touch', middle, held+'Load'), (6, 12, 18)):
            w = fingers(y, tracks[action][1]['samples'][i][4:])
            q[label] = a + w*(b-a)
        release = fingers(y, tracks[action][3]['samples'][12][4:])
        q[loose] = b + release*(a-b)
    # Distribute the slip pinch across the thumb and supporting digits.
    timing = fingers(y, tracks['Slip'][1]['samples'][12][4:])
    q['BelowMid'] = slip['Slide'] + timing*(slip['Tuck'] - slip['Slide'])
    for a,b,stem in ARCS:
        for j in [1,2,3]:
            q[stem+str(j)] = q[a] + (q[b]-q[a])*(j*.25)
    q['Below2'] = .65*q['Below2'] + .35*q.pop('BelowMid')
    # Fit only the distal skin. Never skin the nail independently of the tuft.
    centre = rest[distal].mean(0)
    for key, p in q.items():
        if key == 'Basis':
            continue
        R = closest_rotation(rest[distal], p[distal])
        goal = p[distal].mean(0)
        if key in ['Cup','CupLoad','CupTouch','Wrap','Peel','Cage']:
            goal[0] -= .15
        rigid = (rest-centre) @ R + goal
        p += (rigid-p)*weight[:, None]
    # Fair the two flexion creases that invert between keys. Use topology
    # neighbours only. Keep the nail, contact pads and reference mesh fixed.
    f = faces[faces.max(axis=1) < SKIN]
    i, j = f.ravel(), f[:, [1,2,0]].ravel()
    count = np.bincount(i).clip(1)
    for anchor, radius, affected in [
            ((10.57,.29,-.06), .78, ['Relax','Unfold1','Unfold2']),
            ((7.5,-4.95,-1.33), .75, ['Oppose1','Oppose2','Oppose3'])]:
        influence = .61*fade(radius,.18,np.linalg.norm(rest[:SKIN] - anchor,axis=1))
        for key in affected:
            v = q[key][:SKIN]
            for _ in range(5):
                mean = np.stack([np.bincount(i,weights=a[j])/count for a in v.T],1)
                v += influence[:, None]*(mean-v)
    return q


def measure(q, faces):
    rest = q['Basis']
    x, y, _ = rest.T
    tip = (np.arange(len(x)) < SKIN) & (x > 9.30) & (y < -4.55)
    def size(p):
        return np.linalg.svd(p[tip] - p[tip].mean(0), compute_uv=False).prod()
    def nail(p):
        return np.linalg.norm(p[NAIL][161] - p[NAIL][177])*10
    report = []
    paths = ['Relax Unfold1 Unfold2 Unfold3 Fan Oppose1 Oppose2 Oppose3 Cage CupTouch Wrap CupLoad Cup Peel Cage',
             'Relax PreHook1 PreHook2 PreHook3 Hook PhoneTouch Catch PhoneLoad Phone Loosen Hook',
             'Relax PreKnob1 PreKnob2 PreKnob3 KnobReady KnobTouch Seat KnobLoad Knob Free KnobReady',
             'Relax ReachNote1 ReachNote2 ReachNote3 Slide Below1 Below2 Below3 Tuck Paper Cradle']
    surface = faces[faces.max(axis=1)<SKIN].tolist()
    reference = size(rest)
    def check(a, c, w):
        p = q[a] + w*(q[c]-q[a])
        t = BVHTree.FromPolygons(p[:SKIN].tolist(), surface, all_triangles=True)
        pairs = sum(1 for i, j in t.overlap(t) if i < j and set(surface[i]).isdisjoint(surface[j]))
        ratio = size(p)/reference
        report.append([a, c, w, round(nail(p), 4), round(float(ratio), 5), pairs])
        if pairs or abs(ratio-1)>.08 or abs(nail(p)-nail(rest))>.3:
            print('distortion', report[-1], flush=True)
    for k in q:
        check(k, k, 0)
    for path in paths:
        ordered = path.split()
        for a, c in zip(ordered, ordered[1:]):
            for t in (.25, .5, .75):
                check(a, c, t)
    return report


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def values(rows, prop='co', dtype='f'):
    a = np.empty(3*len(rows), dtype)
    rows.foreach_get(prop, a)
    return a.reshape((-1,3))


def extract(o):
    m = o.data
    m.calc_loop_triangles()
    return ({k.name:values(k.data)*[100,-100,100] for k in m.shape_keys.key_blocks},
            values(m.loop_triangles,'vertices','i'))


art = Path(__file__).resolve().parents[1]
home = art.parent/'Hands12/HomeHand.blend'
paper = art.parents[1]/'Interaction/I03/PaperHand.blend'
profile = art/'Tracks.json'
out = Path(sys.argv[-1])
out.mkdir(parents=True, exist_ok=False)
assert sha(home) == '65120d0b91f4cb667d6f923d9d075e5130dc660db52a720cec00ff3a205d8996'
assert sha(paper) == 'e0af362443f4aa5c6fd83347f00815d1fa2789ab6eb42b7711f56a9be52604cd'
b.ops.wm.open_mainfile(filepath=str(paper), load_ui=False)
slip, tri = extract(b.data.objects['SK_I03_PaperHand'])
b.ops.wm.open_mainfile(filepath=str(home), load_ui=False)
obj = b.data.objects['SK_FP12_Home']
name = 'SK_FP13_Home'
obj.name = obj.data.name = name
start, faces = extract(obj)
assert np.array_equal(tri, faces) and np.array_equal(slip['Basis'], start['Basis'])
assert b.context.scene.unit_settings.system == 'METRIC' and b.context.scene.unit_settings.scale_length == 1
q = poses(start, slip, json.loads(profile.read_bytes())['tracks'],faces)
tests = measure(q, faces)
(out/'Topology.json').write_text(json.dumps(tests, indent=1), encoding='utf8')
assert all(not t[-1] and abs(t[-2]-1)<.08 and abs(t[3]-tests[0][3])<.3 for t in tests)
keys = obj.data.shape_keys.key_blocks
for key, verts in q.items():
    if key == 'Basis':
        continue
    shape = keys.get(key) or obj.shape_key_add(name=key, from_mix=False)
    shape.data.foreach_set('co', (verts * [.01,-.01,.01]).astype('f').ravel())
    shape.value = 0
b.ops.object.select_all(action='DESELECT')
obj.select_set(True)
obj.parent.select_set(True)
b.context.view_layer.objects.active = obj
b.context.view_layer.update()
fbx, blend = out/(name+'.fbx'), out/'HomeHand.blend'
assert 'FINISHED' in b.ops.export_scene.fbx(filepath=str(fbx), use_selection=True,
    object_types={'ARMATURE','MESH'}, global_scale=1, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE',
    axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE', use_mesh_modifiers=False, bake_anim=False,
    embed_textures=False, colors_type='SRGB', add_leaf_bones=False, path_mode='STRIP')
b.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)
b.ops.wm.open_mainfile(filepath=str(blend),load_ui=False)
obj = b.data.objects[name]
post, check_faces = extract(obj)
assert len(obj.data.uv_layers)==1 and np.array_equal(check_faces, faces)
assert set(post)==set(q) and all(np.allclose(post[k],q[k],atol=1e-5) for k in post)
spec = dict(poses=list(q)[1:], inputs={p.name:sha(p) for p in (home,paper)}, profile=sha(profile),
            files={p.name:sha(p) for p in (blend,fbx)})
(out/'Shapes.json').write_text(json.dumps(spec,indent=1), encoding='utf8')
print('FP13 exported',len(tests),len(q)-1,min(t[3] for t in tests),max(t[3] for t in tests))
