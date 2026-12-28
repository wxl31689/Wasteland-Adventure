"""UE 5.9. Import the I02-only hand into a new package. Do not save any level."""
from pathlib import Path
import unreal as u

ROOT = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
SRC = ROOT/'ArtSource/Blender/Interaction/I02Hand'
BASE = '/Game/BenRenZaiChang/CedarHollow/Interaction/I02Hand'
ed = u.EditorAssetLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
me = u.MaterialEditingLibrary
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()


def setp(obj, **properties):
    for key,value in properties.items():
        obj.set_editor_property(key,value)
    return obj


def fetch(name,ext,options=None):
    path = BASE+'/'+name
    if ed.does_asset_exist(path):
        raise FileExistsError(path)
    task = setp(u.AssetImportTask(),filename=str(SRC/(name+'.'+ext)),destination_path=BASE,
                destination_name=name,automated=True,save=True,replace_existing=False)
    if options:
        setp(task,options=options)
    tools.import_asset_tasks([task])
    asset = u.load_asset(path)
    assert asset and asset.get_path_name()==path+'.'+name,path
    return asset


def surface():
    mat = tools.create_asset('M_FP10_Mercer',BASE,u.Material,u.MaterialFactoryNew())
    assert mat
    setp(mat,used_with_skeletal_mesh=True,used_with_morph_targets=True)
    channels = [('BaseColor','DEFAULT','COLOR'),('Normal','NORMALMAP','NORMAL'),('ORM','MASKS','MASKS')]
    nodes = {}
    for i,(name,compression,sampler) in enumerate(channels):
        tex = fetch('T_FP10_'+name,'png')
        setp(tex,compression_settings=getattr(u.TextureCompressionSettings,'TC_'+compression),
             srgb=(name=='BaseColor'),flip_green_channel=False)
        assert ed.save_loaded_asset(tex,False)
        assert tex.blueprint_get_size_x()==2048 and tex.blueprint_get_size_y()==2048
        u.log('I02 FP10 '+name+' '+str(tex.get_editor_property('compression_settings'))+
              ' srgb='+str(tex.get_editor_property('srgb')))
        nodes[name] = setp(me.create_material_expression(mat,u.MaterialExpressionTextureSampleParameter2D,
                                                         -510,i*344-430),texture=tex,
                           sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+sampler),
                           parameter_name=u.Name(name))
    for name,pin,prop in [('BaseColor','','BASE_COLOR'),('Normal','','NORMAL'),('ORM','R','AMBIENT_OCCLUSION'),
                          ('ORM','G','ROUGHNESS'),('ORM','B','METALLIC')]:
        assert me.connect_material_property(nodes[name],pin,getattr(u.MaterialProperty,'MP_'+prop))
    me.recompile_material(mat)
    assert ed.save_loaded_asset(mat,False)
    return mat


def bind_material(sk,mat):
    u.SystemLibrary.execute_console_command(world,'Editor.AsyncAssetCompilationFinishAll')
    slots = list(sk.get_editor_property('materials'))
    assert len(slots)==1
    # Assign an independent struct array. Editing a temporary element of the
    # reflected array can lose the binding on the next editor launch.
    slot = slots[0].copy()
    setp(slot,material_interface=mat)
    assert slot.get_editor_property('material_interface')==mat
    sk.modify()
    setp(sk,materials=[slot])
    u.SystemLibrary.execute_console_command(world,'Editor.AsyncAssetCompilationFinishAll')
    assert sk.get_editor_property('materials')[0].get_editor_property('material_interface')==mat
    assert ed.save_loaded_asset(sk,False)
    u.log('I02 FP10 BOUND '+mat.get_path_name())


if ed.does_directory_exist(BASE) and ed.list_assets(BASE):
    raise FileExistsError('FP10 package is not empty. No reimport.')
for path in ('T_FP10_BaseColor.png','T_FP10_Normal.png','T_FP10_ORM.png','SK_FP10_Mercer.fbx'):
    assert (SRC/path).is_file(),path
u.SystemLibrary.execute_console_command(world,'Interchange.FeatureFlags.Import.FBX 0')
options = setp(u.FbxImportUI(),automated_import_should_detect_type=False,import_mesh=True,
               mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,import_as_skeletal=True,
               create_physics_asset=False,import_materials=False,import_textures=False,import_animations=False)
setp(options,skeletal_mesh_import_data=setp(options.get_editor_property('skeletal_mesh_import_data'),
     import_morph_targets=True,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,
     vertex_color_import_option=u.VertexColorImportOption.REPLACE,convert_scene=True,
     convert_scene_unit=False,import_uniform_scale=1.0))
sk = fetch('SK_FP10_Mercer','fbx',options)
skel = sk.get_editor_property('skeleton')
assert skel and skel.get_path_name().startswith(BASE+'/SK_FP10_Mercer_Skeleton.')
assert ed.save_loaded_asset(skel,False)
names = sorted(map(str,sk.get_all_morph_target_names()))
u.log('I02 FP10 '+str(sk.get_bounds())+' '+str(names))
assert names==['Hook','Phone','Relax']
bind_material(sk,surface())
assert len(ed.list_assets(BASE))==6
u.log('I02 FP10 IMPORT_OK '+str(ed.list_assets(BASE)))
