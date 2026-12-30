"""Compare vertices after an actual UE re-export, in both directions, without relying on vertex ordering."""
from pathlib import Path
import sys,json,hashlib
import bpy as b
from mathutils.kdtree import KDTree
sys.dont_write_bytecode=True
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from ReadMesh import work,array
proof=work/'Positions.json'
checked=json.loads(proof.read_bytes()) if proof.is_file() else {}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
folder=src/'Models'
assets=json.loads((work/'Imported.json').read_bytes())
b.ops.wm.open_mainfile(filepath=str(folder/'Game.blend'),load_ui=False)
targets={k:array(b.data.objects[k].data.vertices,'co') for k in assets}
b.ops.wm.read_factory_settings(use_empty=True)
def dist(a,c):
    tree=KDTree(len(a))
    for j,q in enumerate(a):tree.insert(q,j)
    tree.balance()
    return float(max(tree.find(q)[2] for q in c))*1000
for k,t in targets.items():
    p=work/'Echo'/(k+'.fbx')
    repaired=work/'BasisEcho'/(k+'.fbx')
    if repaired.exists():p=repaired
    if k in checked and assets[k]['hash']==checked[k]['asset']:
        assert checked[k]['sha']==sha(p) and checked[k]['asset']==assets[k]['hash']
        continue
    b.ops.import_scene.fbx(filepath=str(p),use_image_search=False)
    ob,=[o for o in b.context.selected_objects if o.type=='MESH']
    ob.data.transform(ob.matrix_world)
    s=array(ob.data.vertices,'co')
    delta=max(dist(s,t),dist(t,s))
    checked[k]=dict(mm=round(delta,6),sha=sha(p),asset=assets[k]['hash'],faces=len(ob.data.polygons))
    if delta>.12:print('POSITION',k,delta,flush=True)
    b.data.objects.remove(ob,do_unlink=True)
proof.write_text(json.dumps(checked,indent=1))
print('ART15 ECHO',len(checked),max(r['mm'] for r in checked.values()),flush=True)
assert max(r['mm'] for r in checked.values())<.12
