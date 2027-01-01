"""Build into a fresh folder. One collection per family, origins always in UE local space."""
import bpy as b, bmesh, numpy as np, sys, json, hashlib, math, re
from pathlib import Path
from mathutils import Matrix
args=sys.argv[sys.argv.index('--')+1:]
w=Path(args[0])
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
art=src.parents[1]
plan=json.loads((w/'Plan.json').read_bytes())
def batch(n,t):
    if n.startswith('SK_'):return 'Arms'
    if not t['reference']:return 'Layers'
    if 'Art15/Models' in t['reference']:return 'Wards'
    if 'Campus' in t['scenes']:return 'Campus'
    return 'Town'
def create():
    b.ops.wm.read_factory_settings(use_empty=True)
    b.context.scene.unit_settings.system='METRIC'
    b.context.scene.unit_settings.scale_length=1.
def checksum(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def coords(m):
    a=np.empty(len(m.vertices)*3,'f')
    m.vertices.foreach_get('co',a)
    return a.reshape(-1,3)
def stats(m):
    p=coords(m)*[100,-100,100]
    uv=np.empty(len(m.loops)*2,'f')
    assert len(m.uv_layers) and np.isfinite(p).all() and len(m.polygons)
    for layer in m.uv_layers:
        layer.data.foreach_get('uv',uv)
        assert np.isfinite(uv).all()
    assert not m.validate(verbose=False,clean_customdata=False),m.name
    return dict(box=np.round([p.min(0),p.max(0)],5).tolist(),tris=len(m.loop_triangles),
        uv=len(m.uv_layers),verts=len(p),geometry=hashlib.sha256(p.astype('f').tobytes()).hexdigest())
def fbx(o,f,rig):
    b.ops.object.select_all(action='DESELECT')
    o.hide_set(False)
    o.select_set(True)
    if rig:o.parent.select_set(True)
    b.context.view_layer.objects.active=o
    b.context.view_layer.update()
    assert 'FINISHED' in b.ops.export_scene.fbx(filepath=str(f),use_selection=True,
        object_types={'ARMATURE','MESH'} if rig else {'MESH'},apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_NONE' if rig else 'FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',
        mesh_smooth_type='FACE',use_mesh_modifiers=False,bake_anim=False,colors_type='SRGB',
        path_mode='STRIP',embed_textures=False,add_leaf_bones=False)
def save(f):
    assert not f.exists()
    b.context.view_layer.update()
    b.ops.object.select_all(action='DESELECT')
    assert 'FINISHED' in b.ops.wm.save_as_mainfile(filepath=str(f),compress=True)
    b.ops.wm.open_mainfile(filepath=str(f),load_ui=False)
    assert b.context.scene.unit_settings.scale_length==1
def reference(n,spec):
    if spec['reference']:
        with b.data.libraries.load(str(art/spec['reference']),link=False) as (old,new):
            assert n in old.objects,n
            new.objects=[n]
        o=new.objects[0]
        b.context.scene.collection.objects.link(o)
        o.parent=None
        o.matrix_world=Matrix.Identity(4)
        if spec['turn']:o.data.transform(Matrix.Rotation(math.pi,4,'Z'))
    else:
        f=w.parent/'Art15/Raw'/(n+'.fbx')
        if not f.exists():f=w/'Raw'/(n+'.fbx')
        assert checksum(f)==spec['raw']
        b.ops.object.select_all(action='DESELECT')
        b.ops.import_scene.fbx(filepath=str(f),use_image_search=False,use_custom_normals=True)
        o,=[ob for ob in b.context.selected_objects if ob.type=='MESH']
        o.data.transform(o.matrix_world)
        o.matrix_world=Matrix.Identity(4)
    o.name=n
    o.data.update()
    assert np.max(abs(np.array(stats(o.data)['box'])-spec['box']))<.06,n
    return o
def run(group,folder):
    path=folder/group
    path.mkdir(exist_ok=False,parents=True)
    rows={}
    create()
    if group=='Arms':from Reach import sculpt
    else:from Foundry import model,refine
    changed=None
    if '--from' in args:
        a=args.index('--from')
        original=w/args[a+1]/group
        changed=set(args[a+2:])
        rows=json.loads((original/'Models.json').read_bytes())
        if changed=={'Fittings'}:changed={n for n,d in rows.items() if 'parts' in d}
        assert changed<=set(rows) and group!='Arms'
        import shutil
        b.ops.wm.open_mainfile(filepath=str(original/'Game.blend'),load_ui=False)
        for name,info in rows.items():
            if name in changed:
                b.data.objects.remove(b.data.objects[name],do_unlink=True)
            else:
                old=original/(name+'.fbx')
                assert checksum(old)==info['sha']
                shutil.copyfile(old,path/old.name)
    for n,r in plan.items():
        if batch(n,r)!=group or (changed and n not in changed):continue
        row=dict(source=r['original'],before=r['before'])
        if group=='Arms':
            b.ops.wm.open_mainfile(filepath=str(art/r['reference']),load_ui=False)
            o=b.data.objects[n]
            assert o.parent.type=='ARMATURE'
            row.update(sculpt(o))
        else:
            o=reference(n,r)
            row.update(model(o,n,r))
            assert o.name==n and np.max(abs(np.array(o.matrix_world)-np.eye(4)))<.0001,n
        row['cleaned']=o.data.validate(verbose=False,clean_customdata=False)
        row.update(stats(o.data))
        if 'slots' in row:
            row['used']=sorted({f.material_index for f in o.data.polygons})
            assert all(i in row['used'] for i,s in enumerate(row['slots']) if not s.startswith('Base')),(n,row)
        row['offsetCM']=round(float(np.abs(np.array(row['box'])-r['box']).max()),5)
        f=path/(n+'.fbx')
        print('SHAPE',group,n,row['tris'],row['offsetCM'],flush=True)
        fbx(o,f,group=='Arms')
        row['sha']=checksum(f)
        rows[n]=row
        if group=='Arms':
            save(path/(n+'_Game.blend'))
            o=b.data.objects[n]
            assert row['poses']==[k.name for k in o.data.shape_keys.key_blocks][1:]
            mod=o.modifiers.new('Digital double','SUBSURF')
            mod.levels=mod.render_levels=1
            save(path/(n+'_High.blend'))
    if group!='Arms':
        b.ops.outliner.orphans_purge(do_recursive=True)
        save(path/'Game.blend')
        for n,row in rows.items():
            o=b.data.objects[n]
            assert stats(o.data)['geometry']==row['geometry']
            refine(o,n,row)
        save(path/'High.blend')
        assert all(n in b.data.objects for n in rows)
    (path/'Models.json').write_text(json.dumps(rows,indent=1))
    print('ART16 OK',group,len(rows),flush=True)
for g in args[2:]:
    if g=="--from":break
    run(g,w/args[1])
