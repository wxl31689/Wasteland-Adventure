"""Blender --background --factory-startup --python-exit-code 17 --python Check.py -- PR01_Game.blend Play.json NEW_REPORT.json
Replay the sampled PIE transforms with the exported Blender shape keys. Centimetres.
No map, asset or file under review is modified. This does not measure GPU vertices.
"""
from pathlib import Path
import json,sys,hashlib
import numpy as np
from mathutils.bvhtree import BVHTree as BVH
import bpy as b

src,record,out=map(Path,sys.argv[sys.argv.index('--')+1:])
assert not out.exists()
target=Path(__file__).resolve().parents[1]/'FP09_Right.blend'
runs=json.loads(record.read_bytes())
assert runs.get('complete')
b.ops.wm.open_mainfile(filepath=str(target),load_ui=False)
o=b.data.objects['SK_FP09_Mercer']
def data(rows,key,n=3,dtype='f'):
 a=np.empty(len(rows)*n,dtype)
 rows.foreach_get(key,a)
 return a.reshape((-1,n))
meshes={k.name:data(k.data,'co')*[100,-100,100] for k in o.data.shape_keys.key_blocks}
meshes['tris']=data(o.data.loop_triangles,'vertices',3,'i')
with b.data.libraries.load(str(src),link=False) as (data0,part):
 part.objects=[k for k in data0.objects if any(w in k for w in ['CoffeeCup','PickupSlip','CandleBox','EighthCandle','DeskPhone'])]
for ob in part.objects:
 m=ob.data
 name=ob.name.split('PR01_')[-1]
 meshes[name]=data(m.vertices,'co')*[-100,100,100]
 meshes[name+'tri']=data(m.loop_triangles,'vertices',3,'i')

x=meshes
def rot(p=0,y=0,r=0):
    a,b,c=np.radians([p,y,r])
    sp,sy,sr=np.sin([a,b,c]);cp,cy,cr=np.cos([a,b,c])
    return np.array([[cp*cy,sr*sp*cy-cr*sy,-cr*sp*cy-sr*sy],
                     [cp*sy,sr*sp*sy+cr*cy,-cr*sp*sy+sr*cy],[sp,-sr*cp,cr*cp]])


def labels(basis):
    x,y,z=basis.T
    thumb=(x>4)&(y<-4.55)
    return np.where(thumb,4,np.where(x<8,-1,np.digitize(y,[-1.95,.26,2.43])))

def phone_parts(verts,tri):
    parent=np.arange(len(verts))
    def root(i):
        while parent[i]!=i:i=parent[i]
        return i
    for a,b,c in tri:
        parent[root(a)]=root(b);parent[root(c)]=root(b)
    comp=np.array([root(i) for i in range(len(verts))])
    ids=[]
    for k in np.unique(comp):
        v=verts[comp==k]
        if len(v) in (168,192,306) and np.max(v[:,2])>7.8 and np.min(v[:,1])>1.5:ids.append(k)
    assert len(ids)==5,ids
    keep=np.isin(comp[tri[:,0]],ids)
    return tri[keep],tri[~keep]
def mesh(verts,faces):
    return BVH.FromPolygons(verts.tolist(),faces.tolist(),all_triangles=True)
def test(k,frames):
    tri=x['tris'];hits={}; table=99; low=99
    if k=='Phone':
        recv,base=phone_parts(x['DeskPhone'],x['DeskPhonetri'])
        obj=mesh(x['DeskPhone'],recv)
        others={'cradle':mesh(x['DeskPhone'],base)}
    else:
        key='CoffeeCup' if k=='Cup' else 'PickupSlip'
        obj=mesh(x[key],x[key+'tri'])
        others={nm:mesh(x[nm]@rot(0,yaw).T+at,x[nm+'tri']) for nm,at,yaw in [
          ('CandleBox',[11.6,14.9,0],-80),('EighthCandle',[9.15,1.5,0],-158),
          ('PickupSlip',[-14,-8,0],-99) if k=='Cup' else ('CoffeeCup',[0,-17,0],-72)]}
    count=0
    gaps=None
    for t,h,a,r in frames:
        count+=1
        table=min(table,float(h[:,2].min()))
        tf=(h-a)@r
        if gaps is None and t>={'Cup':.77,'Paper':.91,'Phone':1.11}[k]:
            gaps=[]
            for digit in [4,0,1,2,3]:
                distances=[hit[3] for v in tf[tags==digit] if (hit:=obj.find_nearest(v,2.))[0] is not None]
                gaps.append(round(10*min(distances),3) if distances else None)
        near=np.linalg.norm(tf,axis=1)<(24 if k=='Phone' else 16)
        active=tri[near[tri].any(1)]
        if len(active):
            used,inv=np.unique(active.ravel(),return_inverse=True)
            check=mesh(tf[used],inv.reshape((-1,3)))
            overlap=check.overlap(obj)
            if overlap:
                hits.setdefault('held',[]).append((round(float(t),4),len(overlap),tf[active[overlap[0][0],0]].round(2).tolist()))
        if k=='Phone':
            low=min(low,float(np.min((x['DeskPhone'][np.unique(recv)]@r.T+a)[:,2])))
        elif k=='Paper':
            low=min(low,float(np.min((x['PickupSlip']@r.T+a)[:,2])))
        else:low=min(low,float(np.min((x['CoffeeCup']@r.T+a)[:,2])))
        lowverts=h[:,2]<(17.8 if k=='Phone' else 10.0)
        if lowverts.any():
            cut=tri[lowverts[tri].any(1)]
            used,inv=np.unique(cut.ravel(),return_inverse=True)
            check=mesh(h[used],inv.reshape((-1,3)))
            for label,thing in others.items():
                collision=check.overlap(thing)
                if collision:hits.setdefault(label,[]).append((round(float(t),4),len(collision),h[cut[collision[0][0],0]].round(2).tolist()))
    print(k,'min/table',round(table,4),round(low,4),'hits',list(hits),flush=True)
    for tag,l in hits.items(): print(k,tag,len(l),l[0],max(l,key=lambda p:p[1]),l[-1])
    return dict(count=count,events=hits,hand_min_z=table,prop_min_z=low,thumb_to_pinky_mm=gaps)


def replay(k,run):
    origin=np.array(run['rest'])
    if k=='Paper':origin+=np.array([14,8,0])
    # The first receiver sample is on the original desk. Work in phone coordinates.
    inv=rot(*run['frames'][0][5]).T if k=='Phone' else np.eye(3)
    for t,p,r,w,a,g in run['frames']:
        assert abs(sum(w)-1)<.002 and min(w)>=-.0001
        local=sum(x[key]*weight for key,weight in zip(run['poses'],w) if weight>0)
        hand=(local@rot(*r).T+p-origin)@inv.T
        yield t,hand,inv@(np.array(a)-origin),inv@rot(*g)

tags=labels(x['Basis'])
report={'sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [target,src,record]}}
report['traces']={k:test(k,replay(k,v)) for k,v in runs['traces'].items()}
with out.open('x',encoding='utf8') as f:json.dump(report,f,indent=2)
for k,v in report['traces'].items():
    print('FP09',k,v['count'],v['thumb_to_pinky_mm'])
    assert v['count']>60 and not v['events'] and v['hand_min_z']>0 and v['prop_min_z']>=-.003,k
    assert max(v['thumb_to_pinky_mm'][:2])<2.0,k
