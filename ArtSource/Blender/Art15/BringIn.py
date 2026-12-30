"""Run from UE with the FBX source approved and copied under Art15/Models. No level saves."""
import sys,json
from pathlib import Path
import unreal as u
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src.parent/'Art14/Scripts'))
import ImportUE as ue
from ImportUE import sha,root,read,file,ED,load,setp,MS,v,g
ue.base=ue.library+'/Art15'
out=root/'Saved/Verification/Art15'
folder=src/'Models'
ledger=read(folder/'Ledger.json')
record=out/'Imported.json'
store=read(record) if record.exists() else {}
ue.cmd('Interchange.FeatureFlags.Import.FBX 0')
if not ED.does_directory_exist(ue.base):ED.make_directory(ue.base)
def checkpoint():
    tmp=record.with_suffix('.tmp')
    tmp.write_text(json.dumps(store,indent=1))
    tmp.replace(record)
def explicit(n,row,f):
    import math
    pkg=ue.base+'/'+n
    assert not file(pkg).exists() and not ED.does_asset_exist(pkg)
    opts=setp(u.FbxImportUI(),automated_import_should_detect_type=False,import_mesh=True,
        import_as_skeletal=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,
        create_physics_asset=False,import_materials=False,import_textures=False,import_animations=False)
    setp(g(opts,'static_mesh_import_data'),auto_generate_collision=False,remove_degenerates=False,
         combine_meshes=True,generate_lightmap_u_vs=False,build_nanite=False,
         normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS,
         vertex_color_import_option=u.VertexColorImportOption.REPLACE,convert_scene=True,
         convert_scene_unit=False,import_uniform_scale=100.0)
    job=setp(u.AssetImportTask(),filename=str(f),destination_path=ue.base,destination_name=n,automated=True,
             save=False,replace_existing=False,options=opts)
    ue.tools.import_asset_tasks([job])
    obj=load(pkg)
    original=load(row['original'])
    cfg=MS.get_lod_build_settings(obj,0)
    setp(cfg,generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=False,use_full_precision_u_vs=True,
         use_high_precision_tangent_basis=True,remove_degenerates=False)
    MS.set_lod_build_settings(obj,0,cfg)
    assert len(g(obj,'static_materials'))==1
    obj.set_material(0,original.get_material(0))
    setp(obj,light_map_coordinate_index=0)
    if MS.get_collision_complexity(obj)!=MS.get_collision_complexity(original):
        MS.set_collision_complexity(obj,MS.get_collision_complexity(original))
    bb=obj.get_bounding_box()
    d=dict(path=pkg,original=row['original'],fbx=row['sha'],box=[v(bb.min),v(bb.max)],tris=obj.get_num_triangles(0),
           uv=MS.get_num_uv_channels(obj,0),mats=[obj.get_material(0).get_path_name()],collision=ue.measure(obj))
    assert d['collision']==ue.measure(original) and d['uv']==1 and d['tris']==row['tris'],d
    assert all(math.dist(a,c)<.035 for a,c in zip(d['box'],row['box'])),n
    assert ED.save_loaded_asset(obj,False)
    d['hash']=sha(file(pkg))
    return d
def probe(n,pkg):
    fp=out/'Echo'/(n+'.fbx')
    fp.parent.mkdir(exist_ok=True)
    if fp.exists():return
    opt=setp(u.FbxExportOption(),level_of_detail=False,collision=False)
    task=setp(u.AssetExportTask(),object=load(pkg),filename=str(fp),automated=True,prompt=False,
              replace_identical=False,options=opt,exporter=u.StaticMeshExporterFBX())
    assert u.Exporter.run_asset_export_task(task) and fp.is_file(),pkg
for n,r in ledger.items():
    if not r.get('sha'):continue
    assert r['source']==sha(file(r['original'])),n
    f=folder/'FBX'/(n+'.fbx')
    assert sha(f)==r['sha'],n
    if n not in store:
        row=dict(r['Game'],group='Relief',original=r['original'],sha=r['sha'])
        u.log('ART15 importing '+n)
        store[n]=explicit(n,row,f) if r.get('explicitFrames') else ue.import_mesh(n,row,f)
        checkpoint()
    d=store[n]
    assert d['hash']==sha(file(d['path'])) and d['fbx']==r['sha'],n
    probe(n,d['path'])
assert set(store)=={n for n,r in ledger.items() if r.get('sha')}
u.log('ART15 IMPORT_OK '+str(len(store)))
if any(r.get('explicitFrames') for r in ledger.values()):
    sys.path.insert(0,str(src))
    import Tangents
