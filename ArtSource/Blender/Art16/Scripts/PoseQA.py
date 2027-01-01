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
            pairsData=[(i,j) for i,j in t.overlap(t) if i<j and set(surface[i]).isdisjoint(surface[j])]
            print('distortion',report[-1], [rest[surface[i]].mean(axis=0).round(2).tolist() for i in pairsData[0]] if pairsData else [],flush=True)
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



args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0])/args[1]
b.ops.wm.open_mainfile(filepath=str(out/'Arms/SK_FP13_Home_Game.blend'),load_ui=False)
q,tri=extract(b.data.objects['SK_FP13_Home'])
tests=measure(q,tri)
(out/'PoseQA.json').write_text(json.dumps(tests,indent=1))
print('POSE_QA',len(tests),max(t[-1] for t in tests),min(t[-2] for t in tests),max(t[-2] for t in tests))
