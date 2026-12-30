"""blender -b --factory-startup -P Forge.py -- SURVEY NEW_DIRECTORY GROUP [MORE_GROUPS]"""
import bpy as b, bmesh, json, sys, hashlib, math
from pathlib import Path
from mathutils import Matrix,Vector
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from Craft import Parts,interiors
D,OUT,*groups=sys.argv[sys.argv.index('--')+1:]
D,OUT=Path(D),Path(OUT)
survey=json.loads((D/'Blend.json').read_bytes())
sources=json.loads((D/'Inputs.json').read_bytes())
roster={}
for scene in ('Home','Station','Campus'):
    for a in json.loads((D/(scene+'.json')).read_bytes())['actors'].values():
        for c in a['components'].values():
            if c['mesh']:roster[c['mesh'].split('/')[-1]]=c
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def read(p):
    assert sha(p)==sources[str(p)]
    b.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
    b.context.preferences.filepaths.save_version=0
    sc=b.context.scene
    assert sc.unit_settings.system=='METRIC' and sc.unit_settings.scale_length==1
    for image in b.data.images:
        if image.source=='FILE' and not image.packed_file and image.users:
            assert Path(b.path.abspath(image.filepath)).is_file(),image.filepath
            image.pack()
def table(rows,key,n=3,typ='f'):
    t=np.empty(len(rows)*n,typ)
    rows.foreach_get(key,t)
    return t.reshape((-1,n))
def triangles(m):
    m.calc_loop_triangles()
    return table(m.loop_triangles,'vertices',3,'i')
def check(m):
    vi=triangles(m)
    p=table(m.vertices,'co')
    a,d,c=p[vi].transpose(1,0,2)
    geom=np.linalg.norm(np.cross(d-a,c-a),axis=1)
    assert np.isfinite(p).all() and geom.min()>1e-13,(m.name,geom.min())
    uv=table(m.uv_layers[0].data,'uv',2)
    i=table(m.loop_triangles,'loops',3,'i')
    a,d,c=uv[i].transpose(1,0,2)
    u,v=d-a,c-a
    flat=abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])<1e-14
    assert np.isfinite(uv).all()
    return dict(tris=len(vi),uv=len(m.uv_layers),flat=int(flat.sum()),verts=len(p))
def repair_uv(m):
    # Zero-width strips on mouldings can make tangent frames singular. Reproject only those faces.
    m.calc_loop_triangles()
    uv=m.uv_layers[0].data
    t=table(uv,'uv',2)
    i=table(m.loop_triangles,'loops',3,'i')
    a,d,c=t[i].transpose(1,0,2)
    u,v=d-a,c-a
    ids=np.flatnonzero(abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])<1e-14)
    for poly in {m.loop_triangles[j].polygon_index for j in ids}:
        f=m.polygons[poly]
        ctr=sum((uv[j].uv for j in f.loop_indices),Vector((0,0)))/len(f.vertices)
        for j,loop in enumerate(f.loop_indices):
            s=j*math.tau/len(f.vertices)
            uv[loop].uv=ctr+.00012*Vector((math.cos(s),math.sin(s)))
def soften(obj,width,seg):
    # Only bevel long, truly sharp, manifold edges. Leave paper-thin faces and frame interfaces intact.
    m=obj.data
    bm=bmesh.new()
    bm.from_mesh(m)
    bm.normal_update()
    limit=width*6
    allowed={v for v in bm.verts if all(e.calc_length()>limit for e in v.link_edges)}
    edges=[e for e in bm.edges if e.is_manifold and e.verts[0] in allowed and e.verts[1] in allowed
           and 1.25<e.calc_face_angle()<1.92 and e.calc_length()>limit*2]
    if edges:
        bmesh.ops.bevel(bm,geom=edges,offset=width,segments=seg,profile=.5,affect='EDGES',clamp_overlap=True)
        bm.normal_update()
        bm.to_mesh(m)
        m.update()
    bm.free()
def fbx(obj,p,rig=False):
    b.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    if rig:obj.parent.select_set(True)
    b.context.view_layer.objects.active=obj
    b.context.view_layer.update()
    assert 'FINISHED' in b.ops.export_scene.fbx(filepath=str(p),use_selection=True,
        object_types={'ARMATURE','MESH'} if rig else {'MESH'},global_scale=1,apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_NONE' if rig else 'FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',
        mesh_smooth_type='FACE',use_mesh_modifiers=False,bake_anim=False,colors_type='SRGB',
        path_mode='STRIP',embed_textures=False,add_leaf_bones=False)
def static(o,n,orig,turned,category):
    ob=o.copy()
    ob.data=o.data.copy()
    b.context.scene.collection.objects.link(ob)
    ob.matrix_world=Matrix.Identity(4)
    ob.hide_set(False)
    m=ob.data
    if not turned:m.transform(Matrix.Rotation(math.pi,4,'Z'))
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    m.update()
    repair_uv(m)
    stats=check(m)
    assert stats['flat']==0,(n,stats)
    xyz=table(m.vertices,'co')*[100,-100,100]
    bb=np.array([xyz.min(0),xyz.max(0)])
    row=roster.get(n)
    if row:
        diff=float(abs(np.array(row['box'])-bb).max())
        assert diff<22,(n,diff,row['box'],bb)
        stats.update(original=row['mesh'],before=row['tris'],boundsChange=diff)
    p=folder/(n+'.fbx')
    fbx(ob,p)
    stats.update(group=category,box=bb.tolist(),sha=sha(p),slots=[mat.name for mat in m.materials],detail=orig)
    b.data.objects.remove(ob,do_unlink=True)
    b.data.meshes.remove(m)
    log[n]=stats
    print('FBX',n,stats['tris'],stats.get('boundsChange'),flush=True)
def split_phone(obj):
    for take,name in enumerate(('SM_FP08_Cradle','SM_FP08_Receiver')):
        dup=obj.copy()
        dup.data=obj.data.copy()
        b.context.scene.collection.objects.link(dup)
        dup.name=name
        bm=bmesh.new()
        bm.from_mesh(dup.data)
        left=set(bm.verts)
        discard=[]
        while left:
            island={left.pop()}
            q=list(island)
            while q:
                for e in q.pop().link_edges:
                    v=e.other_vert(next(p for p in e.verts if p in island))
                    if v in left:left.remove(v);island.add(v);q.append(v)
            cap=(len(island) in (168,192,306) and max(p.co.z for p in island)>.078 and min(p.co.y for p in island)>.015)
            grid=len(island)==16 and all(.029<q.co.y<.081 and .055<q.co.z<.071 and abs(q.co.x)>.08 for q in island)
            if bool(cap or grid)!=bool(take):discard.extend(island)
        bmesh.ops.delete(bm,geom=discard,context='VERTS')
        bm.to_mesh(dup.data)
        bm.free()
        static(dup,name,42,False,'Phone')
        dup.hide_render=True
        dup.hide_set(True)
def save(p):
    assert not p.exists()
    for im in list(b.data.images):
        if im.name.endswith(tuple('.%03d'%j for j in range(1,19))):
            first=b.data.images.get(im.name[:-4])
            if first and first.packed_file and im.packed_file and bytes(first.packed_file.data)==bytes(im.packed_file.data):
                im.user_remap(first)
                b.data.images.remove(im)
    assert 'FINISHED' in b.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
    b.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
    print('REOPEN',p.name,len(b.context.scene.objects),flush=True)
def refine(o,code,hero):
    p=table(o.data.vertices,'co')
    x,y,z=p.T
    if code.endswith('Window') and code.startswith('H_'):
        front=(y<-.08)&(y>-.2)&(abs(x)>.61)&(z>1.10)&(z<2.35)
        y[front]+=(.005*np.sin(39*z+13*x)+.006*np.cos(11*z+29*x))[front]
    elif code.endswith(('Rug','Mat','Runner')):
        z+=np.where(z>.003,.00088*np.sin(23*x+2*y)*np.cos(14*y),0)
    elif code=='Toast':
        z+=np.where(z>.009,.0004*np.sin(179*x+55*y)*np.cos(112*y),0)
    elif code=='SM_I03_Receipt':
        z+=.00074*np.maximum(0,(np.abs(x)-.054)/.027)**2*(.6+.4*np.sin(63*y))
    o.data.vertices.foreach_set('co',p.ravel())
    o.data.update()
def group_build(cat):
    src=Path(survey[cat]['path'])
    atlas=json.loads((src.parent/'Textures/UVRegions.json').read_bytes()) if cat in ('Rooms','Props') else None
    if cat=='Door':
        atlas=json.loads((Path(survey['Rooms']['path']).parent/'Textures/UVRegions.json').read_bytes())
    for hero in (False,True):
        high=Path(str(src).replace('_Game.', '_High.'))
        read(high if cat in ('Rooms','Props') else src)
        if cat=='Hospital':
            from Campus import fitted
        # Preserve exact phone/contact topology used by the live grip solver.
        if cat=='Props':
            with b.data.libraries.load(str(src),link=False) as (_,lib):
                lib.meshes=[b.data.objects['SM_CH_PR01_DeskPhone'].data.name]
            phone=b.data.objects['SM_CH_PR01_DeskPhone']
            phone.data=lib.meshes[0]
        objs=list(b.context.scene.objects)
        for obj in objs:
            n=obj.name
            if obj.type!='MESH' or not n.startswith('SM_'):continue
            if cat in ('Rooms','Props','Hospital') and n not in roster:continue
            if cat=='Rooms' and not n.startswith('SM_CH_PR02_'):continue
            code=n.replace('SM_CH_PR02_','').replace('SM_CH_PR01_','')
            original=obj.data
            part=Parts(hero)
            if cat in ('Rooms','Props','Door'):
                if cat=='Props' and code=='CoffeeCup':
                    with b.data.libraries.load(str(src),link=False) as (_,lib):
                        lib.objects=[n]
                    original=lib.objects[0].data
                interiors(code,part)
                if code.endswith('WindowView'):
                    from Craft import treeline
                    treeline(part,obj,code)
            if cat=='Hospital':fitted(code,part)
            obj.data=original.copy()
            if code=='SM_FP11_Knob':
                # Reconstruct the turned brass profile inside the original contact ellipsoid.
                bm=bmesh.new()
                bm.from_mesh(obj.data)
                bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3 if hero else 1,use_grid_fill=True)
                centre=Vector((-.4745,.07,1.04))
                radii=Vector((.0332,.047,.0332))
                for v in bm.verts:
                    d=v.co-centre
                    u=Vector([d[j]/radii[j] for j in range(3)]).normalized()
                    v.co=centre+Vector([u[j]*radii[j] for j in range(3)])
                bm.to_mesh(obj.data)
                bm.free()
                obj.data.update()
            refine(obj,code,hero)
            distance={'Hospital':.0045,'Rooms':.00085,'Props':.00036,'Door':.0017}.get(cat,0)
            if distance and code not in ('CoffeeCup','DeskPhone','PlaceSetting','CandleBox','EighthCandle','PickupSlip','SM_FP11_Knob') and 'View' not in code:
                soften(obj,distance,3 if hero else 1)
            part.join(obj,atlas)
            repair_uv(obj.data)
            for ins in objs:
                if ins.type=='MESH' and ins!=obj and ins.data==original:ins.data=obj.data
            if not hero:
                static(obj,n,len(part.points),cat in ('Door','Paper'),cat)
                if code=='DeskPhone':split_phone(obj)
        if cat=='Hospital':
            from Campus import landscape
            for region in ('South','Grounds','Ward'):
                n='SM_CH14_'+region
                q=landscape(region,hero)
                o=b.data.objects.new(n,q.mesh([b.data.materials['M_CH06_'+s] for s in ('Cast','Iron','Ashlar')]))
                b.context.scene.collection.objects.link(o)
                repair_uv(o.data)
                if not hero:static(o,n,len(q.points),False,'Set')
        save(folder/(cat+('_High' if hero else '_Game')+'.blend'))
        if not hero:
            for n in log:
                o=b.data.objects.get(n)
                assert o and check(o.data)['verts']==log[n]['verts'],n
    assert log
for cat in groups:
    folder=OUT/cat
    folder.mkdir(exist_ok=False,parents=True)
    log={}
    if cat=='Dressing':
        from Furnish import dress
        for hero in (False,True):
            for obj in dress(hero,Path(__file__).resolve().parents[1]):
                repair_uv(obj.data)
                if not hero:static(obj,obj.name,len(obj.data.vertices),False,cat)
            save(folder/(cat+('_High' if hero else '_Game')+'.blend'))
    elif cat=='Header':
        from Header import lettering
        for hero in (False,True):
            ob=lettering(hero)
            if not hero:static(ob,ob.name,len(ob.data.vertices),False,cat)
            save(folder/(cat+('_High' if hero else '_Game')+'.blend'))
    elif cat.endswith('Hand'):
        from Hands import sculpt
        read(Path(survey[cat]['path']))
        sculpt(cat,folder,log,save,fbx,check,table)
    else:group_build(cat)
    (folder/'Manifest.json').write_text(json.dumps(log,indent=1),encoding='utf8')
    print('ART14 built',cat,len(log),flush=True)
