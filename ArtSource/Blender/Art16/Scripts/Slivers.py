"""Find collapsed and needle triangles in previously unimported drafts (all distances in cm)."""
from pathlib import Path
import bpy as b,numpy as np,json,sys
work=Path(sys.argv[sys.argv.index('--')+1])
art=Path(__file__).resolve().parents[1]
saved=set(p.split('/')[-1] for p in json.loads((work/'Intake.json').read_bytes()))
report={}
for group in ('Layers','Wards'):
    b.ops.wm.open_mainfile(filepath=str(art/group/'Game.blend'),load_ui=False)
    for n in json.loads((art/group/'Models.json').read_bytes()):
        if n in saved:continue
        m=b.data.objects[n].data
        v=np.empty(len(m.vertices)*3,'f')
        m.vertices.foreach_get('co',v)
        ids=np.empty(len(m.loop_triangles)*3,'i')
        m.loop_triangles.foreach_get('vertices',ids)
        t=(100*v.reshape(-1,3).astype(float))[ids.reshape(-1,3)]
        x,y,z=t.transpose(1,0,2)
        lengths=np.stack([np.linalg.norm(i-j,axis=1) for i,j in [(x,y),(y,z),(z,x)]])
        cross=np.linalg.norm(np.cross(x-y,z-y),axis=1)
        w=lengths.min(0)
        h=cross/np.maximum(lengths.max(0),1.e-30)
        if h.min()<.0005 or cross.min()<.0001 or n=='SM_CH_Beam':
            report[n]=dict(short=np.sort(w)[:20].tolist(),areas=np.sort(cross)[:20].tolist(),alt=np.sort(h)[:20].tolist(),
                counts=[[eps,int((w<eps).sum()),int((cross<eps).sum()),int((h<eps).sum())] for eps in (1.e-9,1.e-7,.00001,.00002,.0001,.0005)])
(work/'Slivers.json').write_text(json.dumps(report,indent=1))
print('NEEDLES',len(report),flush=True)
