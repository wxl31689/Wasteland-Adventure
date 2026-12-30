"""Record signed, per-object bounds, unit, slots, and transforms at authoring scale."""
import bpy as b, numpy as np, json, sys, hashlib
from pathlib import Path
main,work=map(Path,sys.argv[-2:])
art=Path(__file__).resolve().parents[2]
result={}
for key,file in dict(Rooms=main/'ArtSource/Blender/Prologue/Rooms02/PR02_Game.blend',
        Props=main/'ArtSource/Blender/Prologue/Morning01/PR01_Game.blend',
        Hospital=art/'Architecture/Hospital06/CH06_Game.blend',
        HomeHand=art/'Prologue/Hands13/HomeHand.blend',
        PoliceHand=art/'Prologue/Hands09/FP09_Right.blend',
        TrayHand=art/'Prologue/Hands08/FP08_Right.blend',
        Door=art/'Prologue/Hands11/HomeDoor.blend',
        Paper=art/'Interaction/I03/Receipt_Game.blend').items():
    b.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
    sc=b.context.scene
    obs={}
    for o in sc.objects:
        if o.type!='MESH':continue
        mesh=o.data
        obs[o.name]=dict(n=len(mesh.vertices),faces=len(mesh.polygons),matrix=[list(t) for t in o.matrix_world],
            box=[list(o.bound_box[k]) for k in (0,6)],mats=[m.name if m else None for m in mesh.materials],
            uv=[u.name for u in mesh.uv_layers],attr=[u.name for u in mesh.color_attributes],
            mod=[u.name for u in o.modifiers],keys=[k.name for k in mesh.shape_keys.key_blocks] if mesh.shape_keys else [])
    result[key]=dict(path=str(file),sha=hashlib.sha256(file.read_bytes()).hexdigest(),objects=obs,units=sc.unit_settings.system,scale=sc.unit_settings.scale_length)
    print(key,len(obs),list(obs)[:3],flush=True)
(work/'Blend.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf8')
