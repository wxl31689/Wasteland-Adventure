"""Pose the accepted I02 surface for a paper pickup in an independent file.
Blender 4.5 background --python PaperHand.py -- NEW_FOLDER
"""
from pathlib import Path
import sys
import hashlib
import json
import numpy as np
import bpy as b
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[1]
BASE = ART.parent/'I02Hand'
sys.path.insert(0,str(BASE/'Scripts'))
import Author as hand
from Skin import fade

poses = ['Basis','Relax','Slide','Tuck','Paper','Cradle']
source = BASE/'FP10_Game.blend'
legacy = ART.parents[1]/'Prologue/Hands09/FP09_Right.blend'
name = 'SK_I03_PaperHand'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cradle(base, paper):
    # The radial three digits stay in their measured pinch. Cup the ulnar
    # pad, then flex the two free fingers from distal to proximal joints.
    x,y,_ = base.T
    q = paper.copy()
    small = fade(2.43,2.80,y)
    outer = fade(.24,.55,y)
    for at, cx, cz, angle in ((15.45,14.73,-2.05,9), (13.16,12.84,-.74,18),
                              (9.62,9.64,.22,6)):
        root = at - small*(at-8.53-(at-9.62)*6.41/7.88)
        px = cx + small*(root-cx-.08)
        pz = cz + small*.12
        amount = outer*fade(root-.94,root+.94,x)
        rad = np.radians((angle+small*6)*amount)
        dx,dz = q[:,0]-px,q[:,2]-pz
        q[:,0] = px + np.cos(rad)*dx + np.sin(rad)*dz
        q[:,2] = pz - np.sin(rad)*dx + np.cos(rad)*dz
    cup = fade(.25,3.5,y)*fade(1.7,7.8,x)
    q[:,2] -= .32*cup
    q[:,1] -= .19*cup
    return q


def targets():
    # Evaluate the accepted sculpt and its nail attachments on the original
    # three paper poses. Restore the contact band at the finger pads.
    hand.KEYS = poses[:-1]
    orig,tri = hand.inputs(legacy)
    sculpt = hand.fair(hand.sculpt(hand.clean(orig.copy(),tri),tri),tri,orig)
    x,y,z = orig[0].T
    pads = np.maximum(fade(13,14.7,x),fade(7.3,8.6,x)*fade(-4.1,-5.0,y))
    for i in range(2,len(hand.KEYS)):
        p = orig[i]-[14.72,-3.32,-5.44]
        height = .17+np.sin(np.radians(-9))*p[:,0]+np.cos(np.radians(-9))*p[:,2]
        w = pads*fade(1.66,.58,abs(height))
        sculpt[i] += (orig[i]-sculpt[i])*w[:,None]
    sculpt = np.concatenate([sculpt,cradle(sculpt[0],sculpt[-1])[None]])
    hand.KEYS = poses
    model = hand.Model()
    hand.nails(model,sculpt,tri)
    return np.concatenate([sculpt,*model.chunks],axis=1),tri


def verify(data,tri):
    checks = []
    for i in range(len(poses)):
        for weight in ([0] if i in (0,len(poses)-1) else [0,.25,.5,.75]):
            p = data[i,:hand.N] if not weight else (1-weight)*data[i,:hand.N]+weight*data[i+1,:hand.N]
            tree = BVHTree.FromPolygons(p.tolist(),tri.tolist(),all_triangles=True)
            pairs = [(a,b) for a,b in tree.overlap(tree) if a<b and set(tri[a]).isdisjoint(tri[b])]
            res = dict(pose=poses[i],towards_next=weight,hits=len(pairs))
            if pairs:
                loc = data[0,tri[np.array(pairs).ravel()]].reshape(-1,3)
                res['area'] = [loc.min(0).round(2).tolist(),loc.max(0).round(2).tolist()]
            print('I03 skin',res,flush=True)
            checks.append(res)
    return checks


def main(out):
    assert digest(source)=='b683036832b6c93c0d2f04c5b1b19b772465f095b8561c505e199810efde2051'
    out.mkdir(parents=True,exist_ok=False)
    data,tri = targets()
    info = dict(sources={p.name:digest(p) for p in (source,legacy)},checks=verify(data,tri))
    (out/'Topology.json').write_text(json.dumps(info,indent=1),encoding='utf8')
    assert all(not s['hits'] for s in info['checks'])
    b.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
    obj = b.data.objects[hand.NAME]
    obj.name = obj.data.name = name
    mesh = obj.data
    keys = mesh.shape_keys.key_blocks
    n = data.shape[1]
    assert n==hand.N+5*258 and len(mesh.vertices)==34101 and len(mesh.uv_layers)==1
    coords = np.empty(len(mesh.vertices)*3,'f')
    for i in (0,1):
        keys[poses[i]].data.foreach_get('co',coords)
        assert np.allclose(coords.reshape(-1,3)[:n],data[i]*[.01,-.01,.01],atol=.000001)
    for old in ('Hook','Phone'):
        obj.shape_key_remove(keys[old])
    keys['Basis'].data.foreach_get('co',coords)
    for i in range(2,len(poses)):
        coords.reshape(-1,3)[:n] = data[i]*[.01,-.01,.01]
        obj.shape_key_add(name=poses[i],from_mix=False).data.foreach_set('co',coords)
    for key in keys:
        key.value = 0
    b.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    obj.parent.select_set(True)
    b.context.view_layer.objects.active = obj
    assert 'FINISHED' in b.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,
        object_types={'ARMATURE','MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',
        axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE',use_mesh_modifiers=False,bake_anim=False,
        embed_textures=False,colors_type='SRGB',add_leaf_bones=False,path_mode='STRIP')
    sc = b.context.scene
    hand.view(sc,obj,'Paper',(.324,.278,.087),(.046,0,-.022))
    b.ops.wm.save_as_mainfile(filepath=str(out/'PaperHand.blend'),compress=True)
    b.ops.wm.open_mainfile(filepath=str(out/'PaperHand.blend'),load_ui=False)
    assert list(b.data.objects[name].data.shape_keys.key_blocks.keys())==poses
    sc = b.context.scene
    sc.render.filepath = str(out/'Pinch.png')
    b.ops.render.render(write_still=True)
    hand.view(sc,b.data.objects[name],'Cradle',(.178,.146,-.386),(.078,.0,-.021))
    sc.camera.data.ortho_scale *= 1.18
    b.ops.object.light_add(type='AREA',location=(.025,-.26,-.34))
    fill = b.context.object
    fill.rotation_euler = 2.48,0,0
    fill.data.energy,fill.data.size = 2.5,.42
    sc.render.filepath = str(out/'Cradle.png')
    b.ops.render.render(write_still=True)
    print('I03 Paper hand saved',flush=True)


if __name__=='__main__':
    main(Path(sys.argv[-1]))
