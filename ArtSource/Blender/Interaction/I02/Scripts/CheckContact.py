"""Blender --background --factory-startup --python-exit-code 17 --python CheckContact.py -- Result.json NEW.json [FP10_Game.blend]

Replay I02's visible hand samples on the exported FP09 or FP10 morphs and I02 game meshes.
Positions are UE world cm, rotations are pitch, yaw, roll in degrees. All input
scales must be one. This tests sampled source triangles, not skinned GPU output.
"""
from pathlib import Path
import hashlib
import json
import sys

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


HERE = Path(__file__).resolve()
DOOR = HERE.parents[1] / "I02_Game.blend"
HAND = HERE.parents[3] / "Prologue/Hands09/FP09_Right.blend"
HAND_NAME = "SK_FP09_Mercer"
KEYS = ("Relax", "Hook", "Phone")
PARTS = ("leaf", "lever", "bolt")
HINGE = np.array([9.6, -54.65, 0.])
SPINDLE = np.array([4., 43., 104.]) - HINGE
TONGUE = np.array([6.3, 54.5, 104.]) - HINGE
GRIP = np.array([-8.4, -10., 0.])
PALM = np.array([9.54, 0., -3.53])


def read(rows, prop, dtype):
    a = np.empty(3 * len(rows), dtype)
    rows.foreach_get(prop, a)
    return a.reshape((-1, 3))


def verts(rows):
    return read(rows, "co", "f") * [100., -100., 100.]


def faces(mesh):
    mesh.calc_loop_triangles()
    return read(mesh.loop_triangles, "vertices", "i").tolist()


def models():
    names = {k: "SM_I02_" + k.title() for k in (*PARTS, "frame")}
    with bpy.data.libraries.load(str(DOOR), link=False) as (_, loaded):
        loaded.objects = list(names.values())
    points, tris = {}, {}
    for name, ob in zip(names, loaded.objects):
        points[name], tris[name] = verts(ob.data.vertices), faces(ob.data)
    with bpy.data.libraries.load(str(HAND), link=False) as (_, loaded):
        loaded.objects = [HAND_NAME]
    hand = loaded.objects[0].data
    tris["hand"] = faces(hand)
    keys = hand.shape_keys.key_blocks
    basis = verts(keys["Basis"].data)
    offsets = [verts(keys[name].data) - basis for name in KEYS]
    # Match the source authoring regions in Hands09/Scripts/Author.py, before morphing.
    x, y, _ = basis.T
    labels = np.where((x > 4) & (y < -4.55), 4,
                      np.where(x < 8, -1, np.digitize(y, [-1.95, .26, 2.43])))
    return points, tris, basis, offsets, labels


def rotation(pitch=0., yaw=0., roll=0.):
    angles = np.radians([pitch, yaw, roll])
    sp, sy, sr = np.sin(angles)
    cp, cy, cr = np.cos(angles)
    return np.array([[cp*cy, sr*sp*cy-cr*sy, -cr*sp*cy-sr*sy],
                     [cp*sy, sr*sp*sy+cr*cy, -cr*sp*sy+sr*cy],
                     [sp, -sr*cp, cr*cp]])


def pose(values):
    a = np.asarray(values, dtype=float)
    assert a.shape == (6,) and np.isfinite(a).all(), values
    return a[:3], rotation(*a[3:])


def local(row, name):
    # Shift into the frame before constructing Blender's float BVH.
    origin, axes = pose(row["frame"])
    p, r = pose(row[name])
    return axes.T @ (p - origin), axes.T @ r


def design_sweep():
    # Independent geometry check, including the actual strike opening. These
    # samples deliberately do not stand in for UE transform or timing evidence.
    for angle, press in ([(0, d) for d in range(30)] +
                         [(y, 29 if y < 9 else 0) for y in range(1, 99)]):
        swing = rotation(yaw=-angle)
        stroke = 2.4 * np.clip((press - 3.) / 24., 0., 1.)
        yield dict(angle=angle, press=press), {
            "leaf": (HINGE, swing),
            "lever": (HINGE + swing @ SPINDLE, swing @ rotation(roll=-press)),
            "bolt": (HINGE + swing @ (TONGUE - [0., stroke, 0.]), swing)}


def replay(run):
    points, tris, basis, offsets, labels = models()
    hits, grips, phases = [], [], {}
    drift = {"hinge": 0., "spindle": 0., "tongue": 0.}
    max_open = 0.

    def tree(name, p):
        return BVHTree.FromPolygons(p.tolist(), tris[name], all_triangles=True)

    fixed = tree("frame", points["frame"])
    handle = tree("lever", points["lever"])

    def check(a, b, tag, meta):
        pairs = a.overlap(b)
        if pairs:
            hits.append(dict(**meta, pair=tag, triangle_pairs=len(pairs), example=pairs[0]))

    def door(parts, meta, hand=None):
        # A spindle goes through its hub and the tongue slides inside the slab.
        # Neither internal joint is tested as a pair of disjoint parts. The
        # frame, hinge knuckles and mortise are tested without exclusions.
        for name, (p, r) in parts.items():
            component = tree(name, points[name] @ r.T + p)
            check(component, fixed, name + "-frame", meta)
            if hand is not None:
                check(hand, component, "hand-" + name, meta)

    for series in ("frames", "mechanics"):
        for i, row in enumerate(run.get(series, [])):
            meta = dict(series=series, index=i, time=row["time"], phase=row.get("phase", ""))
            parts = {k: local(row, k) for k in PARTS}
            hinge, swing = parts["leaf"]
            pivot, shaft = parts["lever"]
            bolt, _ = parts["bolt"]
            opening = np.degrees(np.arctan2(-swing[1, 0], swing[0, 0]))
            max_open = max(max_open, float(opening))
            roll = swing.T @ shaft
            press = np.degrees(np.arctan2(roll[2, 1], roll[2, 2]))
            slide = TONGUE - [0., 2.4 * np.clip((press - 3.) / 24., 0., 1.), 0.]
            for k, delta in (("hinge", hinge - HINGE),
                             ("spindle", pivot - hinge - swing @ SPINDLE),
                             ("tongue", bolt - hinge - swing @ slide)):
                drift[k] = max(drift[k], float(np.linalg.norm(delta) * 10))
            if series == "mechanics":
                door(parts, meta)
                continue
            phases[meta["phase"]] = phases.get(meta["phase"], 0) + 1
            w = np.asarray(row["weights"], dtype=float)
            assert w.shape == (3,) and min(w) >= -.001 and abs(sum(w) - 1.) < .002, (i, w)
            p, r = local(row, "hand")
            shape = basis + sum(d * weight for d, weight in zip(offsets, w))
            xyz = shape @ r.T + p
            hand = tree("hand", xyz)
            check(hand, fixed, "hand-frame", meta)
            door(parts, meta, hand)
            if w[2] < .9999:
                continue
            # A hand-to-prop centre match alone cannot detect floating fingers.
            # Measure the nearest pad vertices to real tapered handle triangles.
            relative = (xyz - pivot) @ shaft
            gaps = [min(handle.find_nearest(tuple(v))[3] for v in relative[labels == digit])
                    for digit in (4, 0, 1, 2, 3)]
            error = p + r @ PALM - (pivot + shaft @ GRIP)
            grips.append(dict(**meta, opening_deg=round(float(opening), 3),
                              press_deg=round(float(press), 3),
                              anchor_mm=round(float(np.linalg.norm(error) * 10), 4),
                              thumb_to_pinky_mm=[round(gap * 10, 4) for gap in gaps]))

    count = 0
    for meta, parts in design_sweep():
        door(parts, dict(series="design_sweep", **meta))
        count += 1

    issues = []
    if hits:
        issues.append("Triangle intersections")
    if max(drift.values()) > .25:
        issues.append("Mechanical pivot or bolt stroke deviates by over 0.25 mm")
    if not grips or not any(g["press_deg"] > 28.5 for g in grips):
        issues.append("Missing full grasp under load")
    if any(g["anchor_mm"] > .25 for g in grips):
        issues.append("Grasp anchor drift over 0.25 mm")
    if any(max(g["thumb_to_pinky_mm"]) > 3 for g in grips):
        issues.append("A digit is over 3 mm from the lever at full grasp")
    if run.get("complete") is False:
        issues.append("Source PIE test incomplete")
    return dict(complete=not issues, issues=issues, frames=len(run["frames"]), phases=phases,
                mechanics=len(run.get("mechanics", [])), measured_max_open_deg=round(max_open, 4),
                max_deviation_mm={k: round(v, 4) for k, v in drift.items()},
                design_sweep=count, hand_vertices=len(basis), hits=hits, grips=grips)


if __name__ == "__main__":
    src, out, *custom = map(Path, sys.argv[sys.argv.index("--") + 1:])
    if custom:
        HAND, = custom
        HAND_NAME = "SK_FP10_Mercer"
    run = json.loads(src.read_bytes())
    if not custom and run.get("hand_asset", "").endswith(".SK_FP10_Mercer"):
        HAND = HERE.parents[2] / "I02Hand/FP10_Game.blend"
        HAND_NAME = "SK_FP10_Mercer"
    if "hand_asset" in run:
        assert run["hand_asset"].split(".")[-1] == HAND_NAME
    if out.exists():
        raise FileExistsError(out)
    result = replay(run)
    result["sha256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in (HAND, DOOR, src, HERE)}
    with out.open("x", encoding="utf8") as f:
        json.dump(result, f, indent=2, allow_nan=False)
    print("I02", result["frames"], "hand samples", len(result["grips"]), "grips",
          result["max_deviation_mm"], "hits", len(result["hits"]), result["hits"][:2], flush=True)
    if not result["complete"]:
        raise RuntimeError(result["issues"])
