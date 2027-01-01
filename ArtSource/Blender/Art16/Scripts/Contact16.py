"""Blender background replay of UE PIE, in centimetres. Read-only meshes.
--python Contact16.py -- verification_dir Result.json NEW_REPORT.json [preview | table_only PREVIOUS_REPORT.json]
Uses sampled relative transforms and Blender source triangles, not GPU vertices.
"""
from pathlib import Path
import json,sys,hashlib
import numpy as np
from mathutils.bvhtree import BVHTree as BVH
import bpy as b


args=sys.argv[sys.argv.index('--')+1:]
work=Path(args[0])
edition=Path(__file__).resolve().parents[1]
morning=room=edition/'Town/Game.blend'
record=Path(args[1])
out=work/args[2]
run=json.loads(record.read_bytes())
draft=work/args[4] if len(args)>4 and args[3]=='candidate' else None
if draft:
    assert len(run['traces']['Cup']['frames'])>45 and 'load' in run['traces']['Cup']
else:
    assert run.get('complete') and set(run['traces'])==({'Cup','Slip','Phone','Door'} if 'preview' in args else {'Cup','Slip','Phone','Door','StationPhone'})
home='SK_FP13_Home'
hand_file=(draft or edition)/'Arms/SK_FP13_Home_Game.blend'
report={'sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (room,hand_file,record)},'actions':{}}
b.ops.wm.read_factory_settings(use_empty=True)

def data(rows,key,n=3,dtype='f'):
 a=np.empty(len(rows)*n,dtype)
 rows.foreach_get(key,a)
 return a.reshape((-1,n))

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

def load(path,names):
    with b.data.libraries.load(str(path),link=False) as (source,lib):
        assert set(names)<=set(source.objects)
        lib.objects=names
    return [obj.data for obj in lib.objects]

def tris(m):
    m.calc_loop_triangles()
    return data(m.loop_triangles,'vertices',3,'i')

models={}
def shapes(path,names,axis):
    for key,m in zip(names,load(path,list(names.values()))):
        models[key]=(data(m.vertices,'co')*axis,tris(m))

def hand(path,name):
    m,=load(path,[name])
    keys={k.name:data(k.data,'co')*[100,-100,100] for k in m.shape_keys.key_blocks}
    return keys,tris(m),labels(keys['Basis'])

hands={home:hand(hand_file,home)}
shapes(room,{k:'SM_FP11_'+k for k in ['Frame','Leaf','Knob']},[100,-100,100])
shapes(room,{'Table':'SM_CH_PR01_RoundTable','Slip':'SM_I03_Receipt'},[100,-100,100])
shapes(room,{k:'SM_CH_PR02_H_'+k for k in ['Sideboard','Entry']},[100,-100,100])
shapes(morning,{'Cup':'SM_CH_PR01_CoffeeCup',
                'Candle':'SM_CH_PR01_EighthCandle','Box':'SM_CH_PR01_CandleBox','Place':'SM_CH_PR01_PlaceSetting'},[100,-100,100])
shapes(morning,{'Phone':'SM_FP08_Receiver','Cradle':'SM_FP08_Cradle'},[100,-100,100])
shapes(morning,{'Desk':'SM_CH_PR01_DutyDesk','Ledger':'SM_CH_PR01_DutyLedger','Lamp':'SM_CH_PR01_BankLamp'},[100,-100,100])
class Target:
    def __init__(self,name,p=(0,0,0),yaw=0):
        v,self.tri=models[name]
        self.verts=v@rot(0,yaw).T+p
        self.nodes=self.verts[np.unique(self.tri)]
        self.tree=mesh(self.verts,self.tri)
        self.lo=self.nodes.min(0)-1.25
        self.hi=self.nodes.max(0)+1.25

    def check(self,v,faces):
        x,y,z=v.T
        # A long triangle may cross a prop with all three corners outside the box.
        # Cull only when its three vertices lie beyond the same separating plane.
        if any(c.max()<lo or c.min()>hi for c,lo,hi in zip((x,y,z),self.lo,self.hi)):return
        outside=(x<self.lo[0]).astype('uint8')
        for bit,mask in enumerate((x>self.hi[0],y<self.lo[1],y>self.hi[1],z<self.lo[2],z>self.hi[2]),1):
            outside[mask]|=1<<bit
        active=faces[(outside[faces[:,0]]&outside[faces[:,1]]&outside[faces[:,2]])==0]
        if not len(active):return
        used,inv=np.unique(active.ravel(),return_inverse=True)
        hits=mesh(v[used],inv.reshape((-1,3))).overlap(self.tree)
        if hits:return [len(hits),v[active[hits[0][0]]].mean(0).round(3).tolist()]

def review(k,tr):
    station=k=='StationPhone'
    if station:k='Phone'
    ref=np.array(tr['rest'])
    axes=rot(*tr['rotation']) if k in ['Door','Phone'] else np.eye(3)
    poses=tr['poses']
    keys,faces,tags=hands[tr['mesh']]
    obj=Target('Knob' if k=='Door' else k)
    table=None
    support={}
    if k=='Door':
        others={'Frame':Target('Frame'),'Entry':Target('Entry')}
        leaf=Target('Leaf')
    elif station:
        others={'Cradle':Target('Cradle')}
        for name,position,yaw in [('Desk',(-6600.,2100.,-6000.),-90),('Ledger',(-6615.,2096.,-5915.79),-86),
                                   ('Lamp',(-6571.,2135.,-5916.5),-68)]:
            others[name]=Target(name,(np.array(position)-ref)@axes,yaw-tr['rotation'][1])
    elif k=='Phone':
        others={'Sideboard':Target('Sideboard',[90,10,-83.5]),'Cradle':Target('Cradle')}
    else:
        ref=np.array([-6677.,0,-5922])
        plan=json.loads((edition.parents[2]/'Tests/Prologue/Art16Maps.json').read_bytes())
        desk,=[r for r in plan['Home']['changes'].values() if r['render'].endswith('/SM_CH_PR01_RoundTable')]
        center,angles,scale=desk['pose']
        assert scale==[1,1,1] and angles[0]==angles[2]==0
        off=np.array(center)-ref
        table=Target('Table',off,angles[1])
        radius=float(np.linalg.norm(table.nodes[:,:2]-off[:2],axis=1).max())
        assert abs(radius-85)<.001 and abs(off[2]+78)<.001
        support=dict(radius_cm=round(radius,4),below_plane_frames=0,min_radial_gap_mm=None,
                     unbounded_hand_min_mm=None,rest_tolerance_mm=.03)
        top=float(table.nodes[:,2].max())
        others={'Candle':Target('Candle',[9.15,1.5,0],-158),'Box':Target('Box',[11.6,14.9,0],-80)}
        others.update(Right=Target('Place',[13,53.8,0],4),Left=Target('Place',[15,-54,0],-178))
        if k=='Cup':others['Slip']=Target('Slip',[-14,-8,0],-99)
        else:others['Cup']=Target('Cup',[0,-17,0],-72)
    at,grip,anchor={
        'Door':('Knob',[12.15,.55,-8.5],[-47.45,-7,104]),
        'Cup':('Cup',[8.25,0,-6.2],[0,0,5.65]),
        'Slip':('Paper',[14.72,-3.32,-5.44],[-5.1,-.75,.17]),
        'Phone':('Phone',[9.54,0,-3.53],[0,5.37,13.15])
    }[k]
    def check(label,event):
        if event:hits.setdefault(label,[]).append([idx,t,*event])
    hits={}
    gaps={}
    errors=[]
    nails=[]
    if home=='SK_FP13_Home':
        # The last nail has 258 vertices. Use its outer contour, not the nail bed.
        begin=21907+4*258
        ring=begin+161
        refnail=np.array([np.linalg.norm(keys['Basis'][ring+i]-keys['Basis'][ring+i+16]) for i in (0,8)])*10
    low=np.array([999.,999.])
    for idx,(t,p,r,w,a,g,*extra) in enumerate(tr['frames']):
        assert abs(sum(w)-1)<.002 and min(w)>=-.0001
        h=sum(keys[key]*weight for key,weight in zip(poses,w) if weight>0)
        if 'load' in tr:
            for name,amount in zip(tr['correctives'],tr['load'][idx]):
                h+=(keys[name]-keys['Basis'])*amount
        if home=='SK_FP13_Home':
            nails.append([float(np.linalg.norm(h[ring+i]-h[ring+i+16])*10) for i in (0,8)])
        rel=(np.array(a)-ref)@axes
        world=rot(*g)
        turn=axes.T@world
        xyz=h@(axes.T@rot(*r)).T+(np.array(p)-ref)@axes
        local=(xyz-rel)@turn
        check('hand vs held',obj.check(local,faces))
        if k=='Door':
            o,basis=extra
            door=(xyz-(np.array(o)-ref)@axes)@(axes.T@rot(*basis))
            check('hand vs leaf',leaf.check(door,faces))
        moving=obj.verts@turn.T+rel
        tip=float(xyz[:,2].min())
        bottom=float((obj.nodes@turn.T+rel)[:,2].min())
        if table is not None:
            # A finite tabletop allows the sleeve to drop past its rim.
            # Keep the raw plane result and verify the full triangle meshes too.
            if support['unbounded_hand_min_mm'] is None or tip*10<support['unbounded_hand_min_mm']:
                support['unbounded_hand_min_mm']=tip*10
            if tip<0:
                support['below_plane_frames']+=1
                gap=10*(np.linalg.norm(xyz[xyz[:,2]<0,:2]-off[:2],axis=1).min()-radius)
                if support['min_radial_gap_mm'] is None or gap<support['min_radial_gap_mm']:
                    support['min_radial_gap_mm']=float(gap)
                tip=float(xyz[np.linalg.norm(xyz[:,:2]-off[:2],axis=1)<=radius,2].min(initial=np.inf))
            if xyz[:,2].min()<=top:check('hand vs tabletop',table.check(xyz,faces))
            # A seated cup is tangent. Test penetration beyond the same 0.03 mm tolerance.
            if bottom<=top:check('prop vs tabletop',table.check(moving+[0,0,.003],obj.tri))
        low=np.minimum(low,[tip,bottom])
        for key,other in others.items():
            check('hand vs '+key,other.check(xyz,faces))
            if k!='Door':check('prop vs '+key,other.check(moving,obj.tri))
        if w[poses.index(at)]>.9999 or (k=='Slip' and w[poses.index('Cradle')]+w[poses.index('Paper')]>.9999):
            delta=np.linalg.norm(np.array(p)+rot(*r)@grip-a-world@anchor)
            errors.append(float(delta)*10)
            shape=poses[np.argmax(w)]
            if shape not in gaps:
                digits=[]
                for digit in [4,0,1,2,3]:
                    near=local[tags==digit]
                    distances=[hit[3] for vtx in near if (hit:=obj.tree.find_nearest(vtx,1.5))[0] is not None]
                    digits.append(round(min(distances)*10,4) if distances else None)
                gaps[shape]=digits
    low=(low*10).round(4).tolist()
    print(k,len(tr['frames']),len(errors),max(errors,default=None),low,gaps,flush=True)
    for label,v in hits.items():print(label,len(v),v[0],v[-1],flush=True)
    passed=bool(errors and max(errors)<.25 and min(low)>=-.03 and not hits and
                all(all(g is not None and g<2.5 for g in d[:2]) for d in gaps.values()))
    nail={}
    if nails:
        ratios=np.asarray(nails)/refnail
        nail=dict(min_mm=np.min(nails,axis=0).round(4).tolist(),max_mm=np.max(nails,axis=0).round(4).tolist(),
                  max_change=round(float(np.max(abs(ratios-1))),6))
        print('thumb',k,nail,flush=True)
        passed=passed and nail['max_change']<.04
    return dict(complete=passed,table=support,nail=nail,frames=len(tr['frames']),held_samples=len(errors),
                thumb_to_pinky_mm=gaps,max_anchor_mm=max(errors,default=None),lowest_mm=low,hits=hits)

# Only the tabletop check changed. Reuse unrelated successful actions
# from this very same PIE trace and exactly the same model files.
reused={}
if len(args)==5 and args[3]=='table_only':
    previous=work/args[4]
    raw=previous.read_bytes()
    prior=json.loads(raw)
    assert prior['sha256']==report['sha256'] and not prior.get('historicalMotionOnly') and not prior.get('candidate')
    for name in ('Phone','StationPhone','Door'):
        row=prior['actions'][name]
        assert row['complete'] and not row['hits'] and row['frames']==len(run['traces'][name]['frames'])
        reused[name]=row
    report['reused']=dict(file=previous.name,sha256=hashlib.sha256(raw).hexdigest(),actions=list(reused))
for name,tr in run['traces'].items():
    if name in reused:
        report['actions'][name]=reused[name]
        continue
    if draft:
        report['candidate']=True
        if name!='Cup':continue
    if 'preview' in args:
        tr['frames']=tr['frames'][::24]
        if 'load' in tr:tr['load']=tr['load'][::24]
        report['historicalMotionOnly']=True
    if 'preview' not in args:assert len(tr['load'])==len(tr['frames']) and len(tr['correctives'])==5
    report['actions'][name]=review(name,tr)
report['complete']=all(a['complete'] for a in report['actions'].values())
with out.open('x',encoding='utf8') as fp:json.dump(report,fp,indent=1,allow_nan=False)
if not report.get("historicalMotionOnly"):assert report["complete"]
