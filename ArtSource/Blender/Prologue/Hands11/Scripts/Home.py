"""Blender 4.5.3 background --python Home.py -- PR02_Game.blend NEW_DIRECTORY"""
import bpy as b
from pathlib import Path
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import math,sys,json,hashlib
import numpy as np

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[5]
H=ROOT/'ArtSource/Blender/Interaction/I02Hand'
sys.path.insert(0,str(H/'Scripts'))
import Author as hand
from Skin import fade

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def coords(rows):
    buf=np.empty(len(rows)*3,'f')
    rows.foreach_get('co',buf)
    return buf.reshape((-1,3))

def door(room,out):
    assert sha(room)=='b184802d243925c0242219ca866730780ba131b78ebe71e4e415ca3a5610f819'
    b.ops.wm.open_mainfile(filepath=str(room),load_ui=False)
    original=b.data.objects['SM_CH_PR02_H_FrontDoor']
    xyz=coords(original.data.vertices)*[-100,100,100]
    assert len(xyz)==502 and np.allclose(xyz[440:].min(0),[-50.77,-11.7,100.68],atol=.01)
    b.ops.wm.read_factory_settings(use_empty=True)
    sc=b.context.scene
    sc.unit_settings.system='METRIC'
    sc.unit_settings.scale_length=1.
    with b.data.libraries.load(str(room),link=False) as (_,src):
        src.objects=['SM_CH_PR02_H_FrontDoor']
    orig=src.objects[0]
    slot=b.data.materials.new('Fixtures')
    result={}
    # PR02 stores disconnected islands for the frame, panel, lock and oval knob.
    for label,lo,hi in [('Frame',0,96),('Leaf',96,440),('Knob',440,502)]:
        name='SM_FP11_'+label
        o=b.data.objects.new(name,orig.data.copy())
        sc.collection.objects.link(o)
        o.data.name=name
        o.data.materials.clear()
        o.data.materials.append(slot)
        for i,v in enumerate(o.data.vertices):
            v.select=not lo<=i<hi
            if label=='Leaf':
                # Retract only the overlapping trim hidden by the fixed jambs.
                v.co.x=math.copysign(abs(v.co.x)-max(0,abs(v.co.x)-.475)*.52,v.co.x)
                v.co.z-=max(0,v.co.z-2.13)*.36
                v.co.z+=max(0,.15-v.co.z)*.265
        for p in o.data.polygons:p.select=False
        for edge in o.data.edges:edge.select=False
        import bmesh
        bm=bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if not lo<=v.index<hi],context='VERTS')
        bm.to_mesh(o.data)
        bm.free()
        o.data.transform(Matrix.Rotation(math.pi,4,'Z'))
        o.data.update()
        assert len(o.data.vertices)==hi-lo and len(o.data.uv_layers)==2
        o.data.calc_loop_triangles()
        v=coords(o.data.vertices)*[100,-100,100]
        result[name]=dict(lo=v.min(0).round(5).tolist(),hi=v.max(0).round(5).tolist(),tris=len(o.data.loop_triangles))
        b.ops.object.select_all(action='DESELECT')
        o.select_set(True)
        b.context.view_layer.objects.active=o
        assert 'FINISHED' in b.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,
            object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',
            axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE',use_mesh_modifiers=False,bake_anim=False,path_mode='STRIP')
    assert sum(t['tris'] for t in result.values())==924
    b.ops.wm.save_as_mainfile(filepath=str(out/'HomeDoor.blend'),compress=True)
    b.ops.wm.open_mainfile(filepath=str(out/'HomeDoor.blend'),load_ui=False)
    assert set(b.context.scene.objects.keys())==set(result)
    print('FP11 door',result,flush=True)
    return result

def styles():
    names=['Basis','Relax','Hook','Phone','Fan','Cage','Cup']
    hand.KEYS=names
    old,tri=hand.inputs(ROOT/'ArtSource/Blender/Prologue/Hands09/FP09_Right.blend')
    surf=hand.fair(hand.sculpt(hand.clean(old.copy(),tri),tri),tri,old)
    q=dict(zip(names,surf))
    x,y,z=old[0].T
    # Protect the glazed lip of the real mug, including the two relief bands.
    def mug(p):
        r=np.radians(-5.8)
        m=np.array([[np.cos(r),np.sin(r),0],[0,0,1],[np.sin(r),-np.cos(r),0]])
        u=(p-[8.25,0,-6.2])@m.T
        d=np.linalg.norm(u[:,:2],axis=1)
        edge=np.interp(u[:,2]+5.65,[0,.94,2.4,6.8,9.5],[3.74,4.15,4.27,4.57,4.625])+.05
        u[:,:2]*=np.maximum(1,edge/np.maximum(d,.01))[:,None]
        return u@m+[8.25,0,-6.2]
    for key in ('Cage','Cup'):
        q[key]=mug(q[key])
    def stage(a,b,values):
        # Blend independently at the thumb saddle and across the four webs.
        v=np.full(len(x),values[0])
        for band,digit in zip([(-2.2,-1.79),(.20,.49),(2.42,2.82)],values[1:4]):
            v+=(digit-v)*fade(*band,y)
        v+=(values[4]-v)*fade(-4.12,-4.77,y)
        return q[a]+(q[b]-q[a])*v[:,None]
    q['Wrap']=mug(stage('Cage','Cup',[.50,.95,.75,.24,.31]))
    q['Peel']=mug(stage('Cage','Cup',[.80,.66,.27,.12,.51]))
    q['Catch']=stage('Hook','Phone',[.58,.94,.74,.28,.33])
    q['Loosen']=stage('Hook','Phone',[.76,.82,.38,.14,.48])
    # The home knob is a 66.4 x 94 x 66.4 mm ellipsoid in door space.
    # Approach from above. Use the upper and outer rim, away from the jamb.
    angle,roll=np.radians([-8.,-2.])
    sp,sr=np.sin([angle,roll]);cp,cr=np.cos([angle,roll])
    mat=np.array([[0,-cr,-sr],[cp,sr*sp,-cr*sp],[sp,-sr*cp,cr*cp]])
    centre=np.array([12.15,.55,-8.5])
    f=fade(-4.06,-4.82,y)*fade(4.,7.7,x)
    local=(q['Phone']-centre)@mat.T
    index=fade(-4.43,-4.,y)*(1-fade(-2.19,-1.79,y))
    middle=fade(-2.19,-1.79,y)*(1-fade(.20,.49,y))
    ring=fade(.20,.49,y)*(1-fade(2.42,2.82,y))
    little=fade(2.42,2.82,y)
    for mask,root,tip,shift in [(index,10.4,15.4,[-.46,.35,-.91]),
        (middle,10.8,15.65,[-.18,.43,1.05]),(ring,10.8,15.6,[-.07,.42,.66]),
        (little,10.45,13.5,[.33,.27,-1.82]),(f,5.4,10.3,[-.78,.01,-1.43])]:
        local+=np.outer(mask*fade(root,tip,x),shift)
    radius=np.array([3.32,4.70,3.32])
    d=np.linalg.norm(local/radius,axis=1)
    local*=np.maximum(1,1.042/np.maximum(d,.01))[:,None]
    q['Knob']=local@mat+centre
    # Pre-shape while the hand is clear. Spread the thumb and lift the fingertips.
    ready=local.copy()
    side,depth,height=local.T
    spring=fade(-6.,-.55,depth)
    ready[:,0]+=.135*side*spring
    ready[:,1]-=.34*spring
    ready[:,2]+=.96*spring
    ready+=np.outer(f*fade(5.6,10.,x),[.97,-.76,.39])
    q['KnobReady']=ready@mat+centre
    q['Seat']=stage('KnobReady','Knob',[.93,.91,.55,.19,.27])
    q['Free']=stage('KnobReady','Knob',[.58,.75,.26,.10,.14])
    return q,tri

def topology(q,tri,out):
    checks=[]
    def sample(a,c,w):
        v=q[a]+(q[c]-q[a])*w
        t=BVHTree.FromPolygons(v.tolist(),tri.tolist(),all_triangles=True)
        pairs=[(i,j) for i,j in t.overlap(t) if i<j and set(tri[i]).isdisjoint(tri[j])]
        row=dict(a=a,b=c,weight=w,hits=len(pairs))
        if pairs:
            points=q['Basis'][tri[np.array(pairs).ravel()]].reshape(-1,3)
            row['region']=[points.min(0).round(2).tolist(),points.max(0).round(2).tolist()]
            print('FP11 fold',row,flush=True)
        checks.append(row)
    for name in q:sample(name,name,0)
    edges=set()
    for path in ['Relax Fan Cage Wrap Cup Peel Cage','Relax Hook Catch Phone Loosen Hook',
                 'Relax KnobReady Seat Knob Free KnobReady']:
        names=path.split()
        edges.update(zip(names,names[1:]))
    for a,c in sorted(edges):
        for w in [.25,.5,.75]:sample(a,c,w)
    (out/'Topology.json').write_text(json.dumps(checks,indent=1),encoding='utf8')
    assert not any(s['hits'] for s in checks)

def export_hand(out):
    q,tri=styles()
    np.savez(out/'Skin.npz',**q)
    topology(q,tri,out)
    hand.KEYS=list(q)
    data=np.stack(list(q.values()))
    parts=hand.Model()
    hand.nails(parts,data,tri)
    data=np.concatenate([data,*parts.chunks],axis=1)
    fp=H/'FP10_Game.blend'
    assert sha(fp)=='b683036832b6c93c0d2f04c5b1b19b772465f095b8561c505e199810efde2051'
    b.ops.wm.open_mainfile(filepath=str(fp),load_ui=False)
    obj=b.data.objects[hand.NAME]
    obj.name=obj.data.name='SK_FP11_Home'
    keys=obj.data.shape_keys.key_blocks
    base=coords(keys['Basis'].data)
    for j,name in enumerate(q):
        shape=keys.get(name) or obj.shape_key_add(name=name,from_mix=False)
        base[:data.shape[1]]=data[j]*[.01,-.01,.01]
        shape.data.foreach_set('co',base.ravel())
        shape.value=0
    b.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    obj.parent.select_set(True)
    b.context.view_layer.objects.active=obj
    assert 'FINISHED' in b.ops.export_scene.fbx(filepath=str(out/(obj.name+'.fbx')),use_selection=True,
        object_types={'ARMATURE','MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',
        axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE',use_mesh_modifiers=False,bake_anim=False,
        embed_textures=False,colors_type='SRGB',add_leaf_bones=False,path_mode='STRIP')
    b.ops.wm.save_as_mainfile(filepath=str(out/'HomeHand.blend'),compress=True)
    b.ops.wm.open_mainfile(filepath=str(out/'HomeHand.blend'),load_ui=False)
    ob=b.data.objects['SK_FP11_Home']
    assert len(ob.data.vertices)==34101 and len(ob.data.uv_layers)==1
    assert sorted(q)==sorted(ob.data.shape_keys.key_blocks.keys())
    return list(q)[1:]

if __name__=='__main__':
    room,out=map(Path,sys.argv[-2:])
    out.mkdir(parents=True,exist_ok=False)
    poses=export_hand(out)
    parts=door(room,out)
    info=dict(poses=poses,door=parts,source=sha(room),files={p.name:sha(p) for p in out.iterdir() if p.suffix in ('.blend','.fbx')})
    (out/'Shapes.json').write_text(json.dumps(info,indent=1),encoding='utf8')
    print('FP11 saved',poses)
