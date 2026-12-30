"""Measure the actual exported sub-mesh islands, not concept dimensions. UE local X,Y,Z centimetres."""
import sys, json, hashlib
from pathlib import Path
import bpy as b, bmesh, numpy as np
from mathutils import Matrix
sys.dont_write_bytecode=True
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from ReadMesh import rows,work,data,take,bounds,array
iv=json.loads((src.parents[2]/'Docs/Development/ART14/Inventory.json').read_bytes())['models']
parts=['SM_CH_PR02_'+x for x in ('H_Range','H_Fridge','H_Sink','P_Cooler','P_Typewriter','P_Dispatch','H_Radio')]
parts+=['SM_Arrival_Falling_Nickel_Detail','SM_Opening_Shutter_Patina','SM_Arrival_Procedure_Patina_Detail',
       'SM_Campus_Treatment_Wood','SM_Campus_Treatment_Wood_Detail','SM_Campus_Treatment_Steel',
       'SM_Campus_Treatment_Patina','SM_Campus_Treatment_Patina_Detail','SM_Arrival_Screen_Cloth_Detail']
record={}
for n in parts:
    b.ops.wm.read_factory_settings(use_empty=True)
    r=next(r for r in data['items'].values() if r['name']==n)
    assert len(r['instances'])==1,n
    if n in rows:
        ob=take(n)
        digest=r['fbx']
    else:
        p=src.parents[2]/iv[n]['fbx']
        digest=hashlib.sha256(p.read_bytes()).hexdigest()
        assert digest==json.loads((p.parent/'Manifest.json').read_bytes())[n]['sha']
        b.ops.import_scene.fbx(filepath=str(p),use_image_search=False)
        ob,=[o for o in b.context.selected_objects if o.type=='MESH']
        ob.data.transform(ob.matrix_world)
        ob.matrix_world=Matrix.Identity(4)
    assert abs(bounds(ob.data)-np.array(r['box'])).max()<.04,n
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    unused=set(bm.verts)
    groups=[]
    while unused:
        v=unused.pop()
        pending=[v]
        pts=[]
        while pending:
            v=pending.pop()
            pts.append(tuple(v.co))
            for edge in v.link_edges:
                other=edge.other_vert(v)
                if other in unused:
                    unused.remove(other)
                    pending.append(other)
        p=np.array(pts)*[100,-100,100]
        low=p.min(axis=0)
        high=p.max(axis=0)
        groups.append([((high+low)/2).round(4).tolist(),(high-low).round(4).tolist(),len(pts)])
    bm.free()
    groups.sort(key=lambda row:-np.prod(row[1]))
    record[n]=dict(hash=digest,box=r['box'],instance=r['instances'][0],parts=groups)
    print('PART',n,len(groups),flush=True)
with (work/'CloseMeasurements.json').open('x') as f:json.dump(record,f,indent=1)
