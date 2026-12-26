"""UE 5.9 unattended import, immutable FP08 package names. Never save a level."""
import unreal as u
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
src=root/'ArtSource/Blender/Prologue/Hands08'
base='/Game/BenRenZaiChang/CedarHollow/Prologue/Hands08'
tools=u.AssetToolsHelpers.get_asset_tools()
me=u.MaterialEditingLibrary
ed=u.EditorAssetLibrary
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
def setp(o,**kv):
    for k,v in kv.items():o.set_editor_property(k,v)
    return o
def log(s):u.log('HANDS08 '+str(s))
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
sk=fetch('SK_FP08_Mercer','fbx',opts)
log(str(sk.get_bounds()))
skeleton=sk.get_editor_property('skeleton')
assert skeleton and skeleton.get_path_name().startswith(base+'/SK_FP08_Mercer_Skeleton.')
assert ed.save_loaded_asset(skeleton,False)
names=sorted(map(str,sk.get_all_morph_target_names()))
log(names)
assert names==['Cup','Paper','Phone','Relax','Write']
for name in ('SM_FP08_Receiver','SM_FP08_Cradle'):
    opts=setp(u.FbxImportUI(),automated_import_should_detect_type=False,import_mesh=True,
        mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_as_skeletal=False,
        import_materials=False,import_textures=False,import_animations=False)
    setp(opts,static_mesh_import_data=setp(opts.get_editor_property('static_mesh_import_data'),
        auto_generate_collision=False,remove_degenerates=False,combine_meshes=True,generate_lightmap_u_vs=False,
        build_nanite=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,
        convert_scene=True,convert_scene_unit=False,import_uniform_scale=100.0))
    mesh=fetch(name,'fbx',opts)
    log([name,mesh.get_bounding_box()])
tex=fetch('T_FP08_Grain_N','png')
setp(tex,compression_settings=u.TextureCompressionSettings.TC_NORMALMAP,srgb=False)
ed.save_loaded_asset(tex,False)
label='M_FP08_Mercer'
if not ed.does_asset_exist(base+'/'+label):
    mat=tools.create_asset(label,base,u.Material,u.MaterialFactoryNew())
    setp(mat,used_with_skeletal_mesh=True,used_with_morph_targets=True)
    col=me.create_material_expression(mat,u.MaterialExpressionVertexColor,-430,-170)
    normal=setp(me.create_material_expression(mat,u.MaterialExpressionTextureSample,-430,140),
                texture=tex,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    # FBX vertex colours are sRGB bytes. Convert the RGB channel only.
    linear=setp(me.create_material_expression(mat,u.MaterialExpressionPower,-210,-170),const_exponent=2.2)
    assert me.connect_material_expressions(col,'',linear,'Base')
    assert me.connect_material_property(linear,'',u.MaterialProperty.MP_BASE_COLOR)
    assert me.connect_material_property(col,'A',u.MaterialProperty.MP_ROUGHNESS)
    assert me.connect_material_property(normal,'',u.MaterialProperty.MP_NORMAL)
    me.recompile_material(mat)
    assert ed.save_loaded_asset(mat,False)
mat=u.load_asset(base+'/'+label)
slots=sk.get_editor_property('materials')
assert len(slots)==1
setp(slots[0],material_interface=mat)
setp(sk,materials=slots)
assert ed.save_loaded_asset(sk,False)
u.SystemLibrary.execute_console_command(world,'Editor.AsyncAssetCompilationFinishAll')
log('IMPORTED '+str(ed.list_assets(base)))
