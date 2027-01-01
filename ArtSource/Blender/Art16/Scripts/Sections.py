"""Extract local thumb cross sections for first-person cup contact, in millimetres."""
from pathlib import Path
import bpy as b,sys,numpy as np
args=sys.argv[sys.argv.index('--')+1:]
root=Path(__file__).resolve().parents[1]
work=Path(args[0])
b.ops.wm.open_mainfile(filepath=str(root/'Arms/SK_FP13_Home_Game.blend'),load_ui=False)
name='SK_FP13_Home'
m=b.data.objects[name].data
p=np.empty(len(m.vertices)*3,dtype='f')
def read(k):
    k.data.foreach_get('co',p)
    return p.reshape(-1,3)*[1000,-1000,1000]
q={k.name:read(k) for k in m.shape_keys.key_blocks}
np.savez(work/args[1],**q)
print('sample',len(q),len(p)//3,flush=True)
