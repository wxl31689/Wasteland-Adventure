"""Validate paper handling against the actual hand and receipt source meshes.
Blender --background --python Contact.py -- PR01_Game.blend Result.json NEW.json
Add a fourth argument --legacy to preflight the FP09 paper motion only.
"""
import sys
import hashlib
import json
from pathlib import Path
import bpy as b
import numpy as np
from mathutils.bvhtree import BVHTree

ART = Path(__file__).resolve().parents[1]
args = sys.argv[sys.argv.index('--')+1:]
room,run,out = map(Path,args[:3])
legacy = args[3:]==['--legacy']
assert not out.exists() and (len(args)==3 or legacy)
source = ART/'PaperHand.blend'
paper = ART/'Receipt_Game.blend'
names = ['CoffeeCup','CandleBox','EighthCandle']
postures = ['Relax','Slide','Tuck','Paper']
if not legacy:
    postures.append('Cradle')


def sha(q):
    return hashlib.sha256(q.read_bytes()).hexdigest()


def rotation(p,y,r):
    a,b1,c = np.radians([p,y,r])
    sp,sy,sr = np.sin([a,b1,c])
    cp,cy,cr = np.cos([a,b1,c])
    return np.array([[cp*cy,sr*sp*cy-cr*sy,-cr*sp*cy-sr*sy],
                     [cp*sy,sr*sp*sy+cr*cy,-cr*sp*sy+sr*cy],[sp,-sr*cp,cr*cp]])


def arr(rows,prop='co',dt='f'):
    a = np.empty(len(rows)*3,dt)
    rows.foreach_get(prop,a)
    return a.reshape((-1,3))


def faces(mesh):
    mesh.calc_loop_triangles()
    return arr(mesh.loop_triangles,'vertices','i')


def tree(verts,tris):
    return BVHTree.FromPolygons(verts.tolist(),tris.tolist(),all_triangles=True)


assert sha(room)=='8bcf5fb7f47b5eb2bc4230f39e5f1c0168f8ac64c73af88cd953d25cf9c59026'
b.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
mesh = b.data.objects['SK_I03_PaperHand'].data
keys = {key.name:arr(key.data)*[100,-100,100] for key in mesh.shape_keys.key_blocks}
tri = faces(mesh)
x,y,_ = keys['Basis'].T
digits = np.where((x>4)&(y<-4.55),4,np.where(x<8,-1,np.digitize(y,[-1.95,.26,2.43])))
with b.data.libraries.load(str(paper),link=False) as (_,lib):
    lib.objects = ['SM_I03_Receipt']
m = lib.objects[0].data
points = arr(m.vertices)*[100,-100,100]
paper_faces = faces(m)
receipt = tree(points,paper_faces)
with b.data.libraries.load(str(room),link=False) as (src,lib):
    lib.objects = [k for k in src.objects if k.split('_')[-1] in names]
others = {obj.name.split('_')[-1]:obj.data for obj in lib.objects}
assert sorted(others)==sorted(names)
data = json.loads(run.read_bytes())
assert data['complete']
rest = np.array([-6691.,-8.,-5922.])
if legacy:
    assert sha(run)=='4dd9b1470b2d228cde6d3569ee63f42560c2b52873eff52da6ad44abea61af9f'
    trace = data['traces']['Paper']
    assert trace['poses']==postures and trace['rest']==rest.tolist()
    rows = trace['frames']
    placements = dict(CoffeeCup=[14,-9,0,0,-72,0],CandleBox=[25.6,22.9,0,0,-80,0],
                      EighthCandle=[23.15,9.5,0,0,-158,0])
else:
    assert data['poses']==postures
    rows = data['frames']
    placements = data['props']
    assert len(rows)>20
    for loc in placements.values():
        loc[:3] = (np.array(loc[:3])-rest).tolist()
obstacles = {}
for name,obj in others.items():
    p = placements[name]
    obstacles[name] = tree((arr(obj.vertices)*[-100,100,100])@rotation(*p[3:]).T+p[:3],faces(obj))


def cut(verts,mask):
    sub = tri[mask[tri].any(axis=1)]
    if not len(sub):
        return None
    ids,indices = np.unique(sub.ravel(),return_inverse=True)
    return tree(verts[ids],indices.reshape(-1,3))


hits = []
measured = []
lowest = [1000.,1000.]
for idx,(t,p,r,w,a,g) in enumerate(rows):
    assert abs(sum(w)-1)<.002 and min(w)>=-.0001
    h = sum(keys[key]*weight for key,weight in zip(postures,w) if weight>0)
    xyz = h@rotation(*r).T+(np.array(p)-rest)
    page = np.array(a)-rest
    rot = rotation(*g)
    relative = (xyz-page)@rot
    slab = cut(relative,(abs(relative[:,0])<10)&(abs(relative[:,1])<6)&(abs(relative[:,2])<2))
    if slab and slab.overlap(receipt):
        hits.append([idx,t,'receipt'])
    low = cut(xyz,xyz[:,2]<10.5)
    if low:
        for name,obj in obstacles.items():
            if low.overlap(obj):
                hits.append([idx,t,name])
    slip = points@rot.T+page
    if slip[:,2].min()<10.5:
        page_mesh = tree(slip,paper_faces)
        for name,obj in obstacles.items():
            if page_mesh.overlap(obj):
                hits.append([idx,t,'receipt vs '+name])
    lowest = np.minimum(lowest,[xyz[:,2].min(),slip[:,2].min()])
    if min(lowest)<-.001 and min(xyz[:,2].min(),slip[:,2].min())<-.001:
        hits.append([idx,t,'table plane'])
    if sum(w[3:])>.9999:
        delta = np.linalg.norm(np.array(p)+rotation(*r)@[14.72,-3.32,-5.44]-a-rot@[-5.1,-.75,.17])
        gaps = [min((receipt.find_nearest(tuple(v))[3] for v in relative[(digits==i)&
                (abs(relative[:,2])<1.)&(abs(relative[:,0])<10)]),default=10.) for i in (4,0,1)]
        measured.append([idx,round(delta*10,4),*[round(d*10,4) for d in gaps]])
cradled = sum(row[3][-1]>.9999 for row in rows) if not legacy else 0
report = dict(complete=not hits and bool(measured) and (legacy or cradled>0)
              and all(s[1]<.25 and max(s[2:])<2.5 for s in measured),cradled=cradled,
              frames=len(rows),legacy=legacy,lowest_mm=(np.array(lowest)*10).round(4).tolist(),
              grips=measured,hits=hits,sha256={p.name:sha(p) for p in [Path(__file__),room,run,source,paper]})
with out.open('x',encoding='utf8') as fp:
    json.dump(report,fp,indent=1,allow_nan=False)
print('I03 geometry',len(rows),len(measured),len(hits),hits[:3],report['lowest_mm'],measured[:1])
assert report['complete']
