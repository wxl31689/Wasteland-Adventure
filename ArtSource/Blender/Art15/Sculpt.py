"""Blender 4.5, metric. Run against the immutable Study.py LOD0 export, into a fresh directory."""
from pathlib import Path
import sys, math, json, hashlib
import shutil
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from ReadMesh import b,bmesh,np,work,data,rows,take,bounds,array
from mathutils import Vector
target=Path(sys.argv[sys.argv.index('--')+2])
target.mkdir(exist_ok=False,parents=True)
folder=target/'FBX'
folder.mkdir()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
paths={r['name']:p for p,r in data['items'].items()}
# Floor plates and open wall reveals use cut-outs and coplanar bridges.
# Preserve these triangles and refine by edge subdivision, never by n-gon conversion.
reveals={'SM_Campus_'+z+'_'+material
         for z,materials in {'Main':['Lime','Terrazzo'],'Basement':['Terrazzo'],'Lobby':['Terrazzo'],
           **{x:['Lime','Terrazzo','Patina_Detail'] for x in ('Clinic','Porter','Workshop')}}.items()
         for material in materials}|{'SM_Opening_Fittings_Patina_Detail'}
radius={'Wood':2.6,'Iron':1.1,'Steel':1.25,'Nickel':.65,'Patina':1.8,'Lime':3.8,'Stone':4.5,'Terrazzo':2.2,
        'Cloth':5.2,'Rubber':2.6,'Ceramic':1.15,'Bark':1.85,'Leaves':.36,'Moss':1.7,'Ink':.4}
plant=('Reeds','Thicket','Sedge','Windbreak','Bracken','_Leaves_','_Spurs_','_Root_')
def policy(n,r):
    k=n.removesuffix('_Detail').split('_')[-1]
    if n.startswith(('SM_CH_','SM_CH06_')):return 'installed gate',None
    if any(t['tags'] for t in r['instances']):return 'animated anchor',None
    if k=='Ink' and not any(x in n for x in plant):return 'printed mask',None
    if k not in radius:return 'optical or printed layer',None
    return 'shape',k
def new():
    b.ops.wm.read_factory_settings(use_empty=True)
    sc=b.context.scene
    sc.unit_settings.system='METRIC'
    sc.unit_settings.scale_length=1.
    sc.render.engine='CYCLES'
    b.context.preferences.filepaths.save_version=0
def clean(m):
    # The baked custom normals belong to the old topology.
    if m.has_custom_normals:
        b.ops.mesh.customdata_custom_splitnormals_clear()
def form(ob,n,k,hero):
    m=ob.data
    b.context.view_layer.objects.active=ob
    clean(m)
    bm=bmesh.new()
    bm.from_mesh(m)
    bm.normal_update()
    salt=int(sha(Path(work/'Raw'/(n+'.fbx')))[:8],16)
    wave=(salt%213)*.071
    soft=k in ('Cloth','Rubber')
    organic=k in ('Ink','Leaves','Bark','Moss')
    large=len(bm.faces)>11000
    # Rejoin diagonals before rolling milled edges. Never weld across UV, paint or mesh islands.
    if not organic and n not in reveals:
        bmesh.ops.dissolve_limit(bm,angle_limit=.0002,verts=list(bm.verts),edges=list(bm.edges),
             delimit={'MATERIAL','UV','NORMAL','SEAM','SHARP'})
        bm.normal_update()
    width=radius[k]*.001*(.94+.12*math.sin(wave))
    if 'Linens' in n or 'Gauze' in n or 'Slips' in n or 'Notes' in n:width=.00032
    if 'Glaze' in n:width*=.45
    if 'Conduit' in n or 'Fittings' in n:width*=.55
    if 'Couch' in n or 'Waiting_Cloth' in n:width*=1.4
    edges=[e for e in bm.edges if e.is_manifold and .59<e.calc_face_angle()<2.25]
    if organic or n in reveals:edges=[]
    if edges:
        width=min(width,.18*float(np.quantile([e.calc_length() for e in bm.edges],.04)))
        safe={v for v in bm.verts if all(e.calc_length()>width*3 for e in v.link_edges)}
        edges=[e for e in edges if all(v in safe for v in e.verts)]
    rolled=0
    if edges and width>.00003:
        seg=(3 if large else (6 if soft else 4)) if hero else (1 if large else (3 if soft else 2))
        if large and not hero:
            # Keep only the wall-facing lip of repeated tile courses.
            edges=[e for e in edges if e.calc_length()>width*9 and max(abs(f.normal.y) for f in e.link_faces)>.8]
        if edges:
            result=bmesh.ops.bevel(bm,geom=edges,offset=width,segments=seg,affect='EDGES',
                                    profile=.56 if soft else .5,clamp_overlap=True,harden_normals=False)
            rolled=len(result['faces'])
            bm.normal_update()
            # Pitting follows the newly exposed arrises only. Do not dimple flat wall faces.
            if k in ('Stone','Lime','Patina','Wood','Terrazzo','Ceramic'):
                gain={'Stone':.34,'Lime':.26,'Patina':.16,'Wood':.09,'Terrazzo':.14,'Ceramic':.06}[k]
                for v in result['verts']:
                    x,y,z=v.co
                    pit=max(0.,math.sin(83*x+59*y+131*z+wave)*math.cos(221*x-172*y+14*z)-.24)
                    v.co-=v.normal*(width*gain*pit)
    folds=0
    if organic or n in reveals or (not rolled and len(bm.faces)<5000):
        if len(bm.faces)<24000 and (hero or not organic or len(bm.faces)<2000):
            bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=2 if hero else 1,use_grid_fill=True)
        bm.normal_update()
        for v in bm.verts:
            x,y,z=v.co
            if k=='Bark':
                d=.0025*(math.sin(39*x+wave+2*math.sin(z*2))*math.cos(y*28)+.32*math.sin(y*95+z*6))
            elif k in ('Ink','Leaves'):
                d=.0017*math.sin(56*x+27*y+wave)*math.cos(78*z-32*y)
            else:
                p=math.sin(32*x+25*y+wave)*math.cos(z*51-y*22)
                d={'Lime':.00072,'Terrazzo':.00022,'Patina':.00041}.get(k,.00025)*p
            # Vary along the shared position field so UV splits do not open cracks.
            if k in ('Leaves','Ink'):v.co.z+=d
            else:v.co+=Vector((.63*d,.72*d,.25*d))
            folds+=1
    if soft:
        for v in bm.verts:
            x,y,z=v.co
            a=(.14 if k=='Rubber' else .42)*width
            v.co.z+=a*(math.cos(17*x+23*y+wave)+.36*math.sin(47*x-57*y))
            v.co.x+=.32*a*math.sin(22*y+11*z+wave)
            folds+=1
    bm.normal_update()
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.normal_update()
    if n=='SM_Opening_Fittings_Patina_Detail':
        # Sparse fan ends at the arc caps collapse to slivers after FBX float quantisation.
        # Remove only triangles with an altitude below 0.01 mm at full asset scale.
        zero=[f for f in bm.faces if 2*f.calc_area()<=.00001*max(e.calc_length() for e in f.edges)]
    else:zero=[f for f in bm.faces if f.calc_area()<1.e-13]
    if zero:bmesh.ops.delete(bm,geom=zero,context='FACES')
    bm.to_mesh(m)
    bm.free()
    m.update()
    m.calc_loop_triangles()
    uv=m.uv_layers.active.data
    t=array(uv,'uv',2)
    a1,a2,a3=t.reshape(-1,3,2).transpose(1,0,2)
    x,y=a2-a1,a3-a1
    flat=np.flatnonzero(abs(x[:,0]*y[:,1]-x[:,1]*y[:,0])<1.e-13)
    # Give a tangent frame to new bevel strips sharing the exact old border UV.
    for idx in flat:
        f=m.polygons[int(idx)]
        origin=sum((uv[i].uv for i in f.loop_indices),Vector((0,0)))/3
        for i,delta in zip(f.loop_indices,((-.00033,-.00033),(.00033,-.00033),(.0,.00033))):
            uv[i].uv=origin+Vector(delta)
    xyz=array(m.vertices,'co')
    assert np.isfinite(t).all() and np.isfinite(xyz).all() and len(m.color_attributes),n
    assert len(m.materials)==1 and len(m.uv_layers)==1,n
    assert array(m.polygons,'normal').__abs__().max(1).min()>.55,n
    bb=bounds(m)
    delta=float(abs(bb-np.array(rows[n]['box'])).max())
    assert delta<1.2,(n,delta)
    return dict(box=bb.tolist(),maxDeltaCm=round(delta,5),rolled=rolled,relief=folds,radiusMm=round(width*1000,3),
                repairedUV=len(flat),zeroRemoved=len(zero),tris=len(m.polygons),verts=len(m.vertices),uv=len(m.uv_layers))
def write(ob,path):
    b.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    b.context.view_layer.objects.active=ob
    b.context.view_layer.update()
    assert 'FINISHED' in b.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},
        apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE',
        use_mesh_modifiers=False,bake_anim=False,colors_type='SRGB',path_mode='STRIP',embed_textures=False)
reuse=sys.argv[sys.argv.index('--')+3:]
out={}
for n,r in rows.items():
    use,k=policy(n,r)
    out[n]=dict(original=paths[n],source=r['hash'],raw=r['fbx'],before=r['tris'],action=use,finish=k)
if reuse:
    previous=work/reuse[0]
    rebuild=set(reuse[1:]) or reveals
    old=json.loads((previous/'Ledger.json').read_bytes())
    for n,r in old.items():
        if n in rebuild or 'sha' not in r:continue
        assert r['raw']==out[n]['raw'] and r['sha']==sha(previous/'FBX'/(n+'.fbx'))
        out[n]=r
        shutil.copyfile(previous/'FBX'/(n+'.fbx'),folder/(n+'.fbx'))
for tier in ('Game','High'):
    new()
    if reuse:
        b.ops.wm.open_mainfile(filepath=str(previous/(tier+'.blend')),load_ui=False)
        for n in rebuild:b.data.objects.remove(b.data.objects[n],do_unlink=True)
    for n,row in out.items():
        if not row['finish'] or (reuse and n not in rebuild):continue
        ob=take(n)
        assert abs(bounds(ob.data)-np.array(rows[n]['box'])).max()<.045,n
        ob['source']=paths[n]
        ob['finish']=row['finish']
        stats=form(ob,n,row['finish'],tier=='High')
        print(tier,n,stats['tris'],stats['rolled'],stats['relief'],flush=True)
        row[tier]=stats
        if tier=='Game':
            if not stats['rolled'] and not stats['relief']:
                row['action']='surface only'
                continue
            f=folder/(n+'.fbx')
            write(ob,f)
            row['sha']=sha(f)
    assert 'FINISHED' in b.ops.wm.save_as_mainfile(filepath=str(target/(tier+'.blend')),compress=True)
    (target/'Ledger.json').write_text(json.dumps(out,indent=1))
print('ART15 SCULPT_OK',sum('sha' in r for r in out.values()))
