"""UE5.9 editor import for FP11. No level changes. Never overwrite an existing package."""
import hashlib
import json
import math
from pathlib import Path
import unreal as u

ROOT = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
ART = ROOT / "ArtSource/Blender/Prologue/Hands11"
OUT = ROOT / "Saved/Verification/FP11"
RECEIPT = OUT / "Import.json"
BASE = "/Game/BenRenZaiChang/CedarHollow/Prologue/Hands11"
FIXTURE = "/Game/BenRenZaiChang/CedarHollow/Prologue/Finish03/M_PR03_Fixtures"
HAND_MATERIAL = "/Game/BenRenZaiChang/CedarHollow/Interaction/I02Hand/M_FP10_Mercer"
ED = u.EditorAssetLibrary
TOOLS = u.AssetToolsHelpers.get_asset_tools()
MESH = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
EDITOR = u.get_editor_subsystem(u.UnrealEditorSubsystem)


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def package(name, ext=".uasset"):
    return ROOT / "Content" / (name.removeprefix("/Game/") + ext)


def props(obj, **fields):
    for key, value in fields.items():
        obj.set_editor_property(key, value)
    return obj


def get(obj, name):
    return obj.get_editor_property(name)


def xyz(v):
    return [round(x, 5) for x in (v.x, v.y, v.z)]


def checkpoint(data):
    temp = RECEIPT.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2), encoding="utf8")
    temp.replace(RECEIPT)


def fetch(data, name, file, options=None):
    path = BASE + "/" + name
    if name in data["assets"]:
        assert digest(package(path)) == data["assets"][name], path
        result = u.load_asset(path)
        assert result and result.get_path_name().split(".")[0] == path, path
        return result, False
    assert not package(path).exists() and not ED.does_asset_exist(path), path
    if file:
        job = props(u.AssetImportTask(), filename=str(file), destination_path=BASE, destination_name=name,
                    automated=True, save=False, replace_existing=False)
        if options:
            props(job, options=options)
        TOOLS.import_asset_tasks([job])
        result = u.load_asset(path)
    assert result and result.get_path_name().split(".")[0] == path, path
    return result, True


def save_new(data, obj):
    name = obj.get_name()
    assert name not in data["assets"] and obj.get_path_name().split(".")[0] == BASE + "/" + name
    assert ED.save_loaded_asset(obj, False)
    data["assets"][name] = digest(package(BASE + "/" + name))
    checkpoint(data)


def mesh(data, spec, mat):
    name = spec["name"]
    opts = props(u.FbxImportUI(), automated_import_should_detect_type=False, import_mesh=True,
                 mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH, import_as_skeletal=False,
                 import_materials=False, import_textures=False, import_animations=False)
    props(opts, static_mesh_import_data=props(get(opts, "static_mesh_import_data"), auto_generate_collision=False,
          remove_degenerates=False, combine_meshes=True, generate_lightmap_u_vs=False, build_nanite=False,
          normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS, convert_scene=True,
          convert_scene_unit=True, import_uniform_scale=1.0))
    sm, new = fetch(data, name, ART / (name + ".fbx"), opts)
    if new:
        build = props(MESH.get_lod_build_settings(sm, 0), generate_lightmap_u_vs=False,
                      src_lightmap_index=0, dst_lightmap_index=1,
                      recompute_normals=False,
                      recompute_tangents=True, use_full_precision_u_vs=True,
                      use_high_precision_tangent_basis=True, remove_degenerates=False)
        MESH.set_lod_build_settings(sm, 0, build)
        sm.set_material(0, mat)
        props(sm, light_map_coordinate_index=1)
        assert MESH.get_simple_collision_count(sm) == 0 and MESH.get_convex_collision_count(sm) == 0
    bounds = sm.get_bounding_box()
    info = dict(lo=xyz(bounds.min), hi=xyz(bounds.max), tris=sm.get_num_triangles(0),
                uv=MESH.get_num_uv_channels(sm, 0))
    u.log("FP11 " + name + " " + str(info))
    for k in ("lo", "hi"):
        assert math.dist(info[k], spec[k]) < .015, (name, k, info[k], spec[k])
    assert MESH.get_lod_count(sm) == 1 and not sm.has_valid_nanite_data()
    settings = MESH.get_lod_build_settings(sm, 0)
    assert info["uv"] == 2 and info["tris"] == spec["triangles"], (name, info)
    assert get(settings, "use_full_precision_u_vs") and not get(settings, "generate_lightmap_u_vs")
    assert get(settings, "src_lightmap_index") == 0 and get(settings, "dst_lightmap_index") == 1
    assert get(sm, "light_map_coordinate_index") == 1
    assert sm.get_num_sections(0) == 1 and sm.get_material(0) == mat
    data["meshes"][name] = info
    if new:
        save_new(data, sm)
    return sm


def hand(data):
    name = "SK_FP11_Home"
    options = props(u.FbxImportUI(), automated_import_should_detect_type=False, import_mesh=True,
                    mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH, import_as_skeletal=True,
                    create_physics_asset=False, import_materials=False, import_textures=False, import_animations=False)
    props(options, skeletal_mesh_import_data=props(get(options, "skeletal_mesh_import_data"),
          import_morph_targets=True, normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,
          convert_scene=True, convert_scene_unit=False, import_uniform_scale=1.0))
    sk, new = fetch(data, name, ART/(name+".fbx"), options)
    u.SystemLibrary.execute_console_command(EDITOR.get_editor_world(), "Editor.AsyncAssetCompilationFinishAll")
    skin = u.load_asset(HAND_MATERIAL)
    skeleton = get(sk, "skeleton")
    assert skin and skeleton and skeleton.get_path_name().startswith(BASE+"/"+name+"_Skeleton.")
    if new:
        assert len(get(sk, "materials")) == 1
        slot = get(sk, "materials")[0].copy()
        props(slot, material_interface=skin)
        sk.modify()
        props(sk, materials=[slot])
        u.SystemLibrary.execute_console_command(EDITOR.get_editor_world(), "Editor.AsyncAssetCompilationFinishAll")
        save_new(data, skeleton)
        save_new(data, sk)
    assert get(get(sk, "materials")[0], "material_interface") == skin
    data["morphs"] = sorted(map(str, sk.get_all_morph_target_names()))
    assert data["morphs"] == sorted(specs["poses"])



specs = json.loads((ART/'Shapes.json').read_bytes())
assert all(digest(ART/k)==v for k,v in specs["files"].items())
data = json.loads(RECEIPT.read_bytes()) if RECEIPT.exists() else dict(
    assets={}, inputs=specs["files"], meshes={}, engine=u.SystemLibrary.get_engine_version(), complete=False)
assert data['inputs']==specs["files"] and data['engine']==u.SystemLibrary.get_engine_version()
if not ED.does_directory_exist(BASE):
    ED.make_directory(BASE)
assert {q.name for q in package(BASE,"").glob("*.uasset")} == {k+".uasset" for k in data["assets"]}
u.SystemLibrary.execute_console_command(EDITOR.get_editor_world(),"Interchange.FeatureFlags.Import.FBX 0")
for name,desc in specs["door"].items():
    mesh(data,dict(name=name,lo=desc['lo'],hi=desc['hi'],triangles=desc['tris']),u.load_asset(FIXTURE))
hand(data)
assert len(data['assets'])==5
data['complete']=True
checkpoint(data)
u.log("FP11 IMPORT_OK "+str(data['morphs']))
