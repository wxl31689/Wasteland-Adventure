"""UE5.9 editor import for FP12. No level changes. Never overwrite an existing package."""
import hashlib
import json
from pathlib import Path
import unreal as u

ROOT = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
ART = ROOT / "ArtSource/Blender/Prologue/Hands12"
OUT = ROOT / "Saved/Verification/FP12"
RECEIPT = OUT / "Import.json"
BASE = "/Game/BenRenZaiChang/CedarHollow/Prologue/Hands12"
HAND_MATERIAL = "/Game/BenRenZaiChang/CedarHollow/Interaction/I02Hand/M_FP10_Mercer"
ED = u.EditorAssetLibrary
TOOLS = u.AssetToolsHelpers.get_asset_tools()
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


def hand(data):
    name = "SK_FP12_Home"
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



OUT.mkdir(parents=True,exist_ok=True)
specs = json.loads((ART/'Shapes.json').read_bytes())
assert digest(ART/'Profile.json')==specs['profile']
assert all(digest(ART/k)==v for k,v in specs["files"].items())
data = json.loads(RECEIPT.read_bytes()) if RECEIPT.exists() else dict(
    assets={}, inputs=specs["files"], meshes={}, engine=u.SystemLibrary.get_engine_version(), complete=False)
assert data['inputs']==specs["files"] and data['engine']==u.SystemLibrary.get_engine_version()
if not ED.does_directory_exist(BASE):
    ED.make_directory(BASE)
assert {q.name for q in package(BASE,"").glob("*.uasset")} == {k+".uasset" for k in data["assets"]}
u.SystemLibrary.execute_console_command(EDITOR.get_editor_world(),"Interchange.FeatureFlags.Import.FBX 0")
hand(data)
assert len(data['assets'])==2
data['complete']=True
checkpoint(data)
u.log("FP12 IMPORT_OK "+str(data['morphs']))
