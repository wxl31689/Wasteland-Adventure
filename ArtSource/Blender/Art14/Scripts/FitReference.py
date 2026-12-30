"""Read the gameplay pawn's own preview mesh. Never write its package or distribute the FBX."""
import unreal as u, json
from pathlib import Path
out=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Saved/Verification/Art14'
cls=u.EditorAssetLibrary.load_blueprint_class('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter')
c=u.get_default_object(cls).get_editor_property('mesh')
sk=c.get_skeletal_mesh_asset()
assert sk and 'Mannequins/Meshes/' in sk.get_path_name()
data={'name':sk.get_path_name(),'materials':[str(a.get_editor_property('material_interface')) for a in sk.get_editor_property('materials')]}
u.log('ART14 character '+str(data))
(out/'Actor.json').write_text(json.dumps(data))
task=u.AssetExportTask()
opt=u.FbxExportOption()
for key,v in dict(level_of_detail=False,collision=False,export_morph_targets=False).items():
    opt.set_editor_property(key,v)
f=out/'Fit.fbx'
assert not f.exists()
for k,v in dict(object=sk,filename=str(f),automated=True,prompt=False,replace_identical=False,options=opt,exporter=u.SkeletalMeshExporterFBX()).items():
    task.set_editor_property(k,v)
assert u.Exporter.run_asset_export_task(task)
assert f.is_file()
u.log('ART14 fit '+str(f.stat().st_size))
