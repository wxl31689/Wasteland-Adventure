"""Reimport just the reviewed thumb revision using the same hand rig, without saving a map."""
from pathlib import Path
import sys,shutil
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Intake import *
rig='SK_FP13_Home'
pkg=base+'/'+rig
skel=pkg+'_Skeleton'
row=models[rig]
asset=art/'Arms'/(rig+'.fbx')
assert sha(asset)==row['sha']
assert done[pkg]['source']==row['opposition']
backup=out/('BeforeGrip_'+row['opposition'][:12])
backup.mkdir(exist_ok=True)
for name in (pkg,skel):
    p=file(name)
    assert sha(p)==done[name]['hash']
    if not (backup/p.name).exists():shutil.copyfile(p,backup/p.name)
    assert sha(backup/p.name)==sha(p)
assert all(not t[-1] and .96<t[-2]<1.04 for t in read(art/'PoseQA.json'))
cmd('Interchange.FeatureFlags.Import.FBX 0')
old=load(pkg)
mat=g(g(old,'materials')[0],'material_interface')
skeleton=load(skel)
opt=setp(u.FbxImportUI(),automated_import_should_detect_type=False,import_mesh=True,import_as_skeletal=True,
    mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,create_physics_asset=False,import_materials=False,
    import_textures=False,import_animations=False,skeleton=skeleton)
setp(opt,skeletal_mesh_import_data=setp(g(opt,'skeletal_mesh_import_data'),import_morph_targets=True,
    normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,convert_scene=True,convert_scene_unit=False,import_uniform_scale=1.0))
task=setp(u.AssetImportTask(),filename=str(asset),destination_path=base,destination_name=rig,automated=True,
    replace_existing=True,replace_existing_settings=True,save=False,options=opt)
tools.import_asset_tasks([task])
cmd('Editor.AsyncAssetCompilationFinishAll')
obj=load(pkg)
assert obj in task.get_objects() and g(obj,'skeleton')==skeleton
poses=sorted(map(str,obj.get_all_morph_target_names()))
assert poses==sorted(row['poses']) and len(poses)==47
assert g(g(obj,'materials')[0],'material_interface')==mat
record(obj,row['sha'],dict(kind='hand',poses=poses))
assert done[pkg]['hash']!=sha(backup/file(pkg).name)
assert sha(file(skel))==done[skel]['hash']
u.log('ART16 REFIT_OK '+str(len(poses)))
