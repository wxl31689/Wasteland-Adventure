"""UE 5.9 unattended import, immutable FP09 package names. Never save a level."""
import unreal as u
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
src=root/'ArtSource/Blender/Prologue/Hands09'
base='/Game/BenRenZaiChang/CedarHollow/Prologue/Hands09'
tools=u.AssetToolsHelpers.get_asset_tools()
me=u.MaterialEditingLibrary
ed=u.EditorAssetLibrary
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
def setp(o,**kv):
    for k,v in kv.items():o.set_editor_property(k,v)
    return o
def log(s):u.log('HANDS09 '+str(s))
def fetch(name,ext,options=None):
    dest=base+'/'+name
    if not ed.does_asset_exist(dest):
        job=setp(u.AssetImportTask(),filename=str(src/(name+'.'+ext)),destination_path=base,
                 destination_name=name,automated=True,save=True,replace_existing=False)
        if options:setp(job,options=options)
        tools.import_asset_tasks([job])
        log(job.get_editor_property('imported_object_paths'))
    obj=u.load_asset(dest)
    assert obj,dest
    return obj
u.SystemLibrary.execute_console_command(world,'Interchange.FeatureFlags.Import.FBX 0')
opts=setp(u.FbxImportUI(),automated_import_should_detect_type=False,import_mesh=True,
          mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,import_as_skeletal=True,create_physics_asset=False,
          import_materials=False,import_textures=False,import_animations=False)
setp(opts,skeletal_mesh_import_data=setp(opts.get_editor_property('skeletal_mesh_import_data'),
    import_morph_targets=True,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,
    vertex_color_import_option=u.VertexColorImportOption.REPLACE,convert_scene=True,
    convert_scene_unit=False,import_uniform_scale=1.0))
sk=fetch('SK_FP09_Mercer','fbx',opts)
log(str(sk.get_bounds()))
skeleton=sk.get_editor_property('skeleton')
assert skeleton and skeleton.get_path_name().startswith(base+'/SK_FP09_Mercer_Skeleton.')
assert ed.save_loaded_asset(skeleton,False)
names=sorted(map(str,sk.get_all_morph_target_names()))
log(names)
assert names==['Cage','Cup','Fan','Hook','Paper','Phone','Relax','Slide','Tuck','Write']
mat=u.load_asset('/Game/BenRenZaiChang/CedarHollow/Prologue/Hands08/M_FP08_Mercer')
assert mat and mat.get_editor_property('used_with_morph_targets')
slots=sk.get_editor_property('materials')
assert len(slots)==1
setp(slots[0],material_interface=mat)
setp(sk,materials=slots)
assert ed.save_loaded_asset(sk,False)
u.SystemLibrary.execute_console_command(world,'Editor.AsyncAssetCompilationFinishAll')
log('IMPORTED '+str(ed.list_assets(base)))
