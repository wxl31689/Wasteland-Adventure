"""Build a dimensional brief from the loaded UE maps and Blender reference meshes."""
from pathlib import Path
import math, json, hashlib, sys
work=Path(sys.argv[1])
project=Path(__file__).resolve().parents[4]
read=lambda p:json.loads(p.read_bytes())
data=read(work/'Census.json')['items']
inv=read(project/'Docs/Development/ART14/Inventory.json')['models']
samples=read(work/'Bounds.json')
missing=['SK_FP08_Mercer','SK_FP09_Mercer','SK_FP13_Home','SM_FP08_Cradle','SM_FP08_Receiver','SM_FP11_Frame','SM_FP11_Knob','SM_FP11_Leaf','SM_I03_Receipt']
for n in missing:
    t=inv[n]
    data[t['unreal']]=dict(name=n,kind='runtime',box=t.get('bounds_cm'),instances=[],tris=t['triangles'])
plan={}
for p,t in sorted(data.items()):
    n=t['name']
    if t['kind'] in ('engine','frozen'):continue
    src=None
    if n in samples:
        d,=samples[n]
        src=d['blend']
        turn=src.startswith('Art14/') and not n.startswith(('SK_','SM_I03','SM_FP11'))
        a,c=d['box']
        bb=[[-c[0],-c[1],a[2]],[-a[0],-a[1],c[2]]] if turn else [a,c]
        if t['box']:assert max(math.dist(x,y) for x,y in zip(t['box'],bb))<.04,n
        else:t['box']=bb
    else:
        f=work.parent/'Art15/Raw'/(n+'.fbx')
        if not f.exists():f=work/'Raw'/(n+'.fbx')
        assert hashlib.sha256(f.read_bytes()).hexdigest()==t['fbx']
        turn=False
    assert n not in plan
    plan[n]=dict(original=p,box=t['box'],instances=len(t['instances']),reference=src,turn=turn,before=t['tris'],
         scenes=sorted(set(a['map'] for a in t['instances'])),raw=t.get('fbx') if not src else None)
assert len(plan)==407
(work/'Plan.json').write_text(json.dumps(plan,indent=1))
print('CONTROL SURFACES',len(plan),sum(i['instances'] for i in plan.values()))
