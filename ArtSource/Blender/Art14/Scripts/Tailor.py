import bpy as b,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(sys.argv[-1])
root=Path(__file__).resolve().parents[2]
tray=root/'Prologue/Hands08/FP08_Right.blend'
for file,name in [('Blend','TrayHand'),('Inputs',str(tray))]:
    path=D/(file+'.json')
    data=json.loads(path.read_bytes())
    checksum=hashlib.sha256(tray.read_bytes()).hexdigest()
    data[name]=dict(path=str(tray),sha=checksum) if file=='Blend' else checksum
    path.write_text(json.dumps(data,indent=1,ensure_ascii=False),encoding='utf8')
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.fbx(filepath=str(D/'Fit.fbx'),use_image_search=False,ignore_leaf_bones=False)
for o in b.context.scene.objects:
    print(o.name,o.type,list(o.dimensions),o.scale[:],o.rotation_euler[:])
    if o.type=='ARMATURE':
        bones={}
        for bone in o.data.bones:
            bones[bone.name]=[tuple(round(x*100,3) for x in o.matrix_world@bone.head_local),bone.parent.name if bone.parent else None]
        (D/'Fit.json').write_text(json.dumps(bones))
    if o.type=='MESH':
        print(len(o.data.vertices),[m.name for m in o.data.materials],len(o.vertex_groups))
        for z in range(5,191,10):
            sl=[o.matrix_world@v.co*100 for v in o.data.vertices if abs((o.matrix_world@v.co).z*100-z)<3]
            if sl:print(z,[(round(min(p[i] for p in sl),2),round(max(p[i] for p in sl),2)) for i in range(2)])
