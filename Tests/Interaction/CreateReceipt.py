"""UE5.9. Create a self-contained receipt lab from the home level.
Only pre-recorded outputs may be reused. The source level is never saved.
"""
import hashlib
import json
import math
from pathlib import Path

import unreal as u

ROOT = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
ART = ROOT / "ArtSource/Blender/Interaction/I03"
OUT = ROOT / "Saved/Verification/I03"
RECEIPT = OUT / "Import.json"
SOURCE = "/Game/Maps/Prologue/Rooms02/L_PR02_MercerHome"
LAB = "/Game/Maps/Tests/L_I03_Receipt"
BASE = "/Game/BenRenZaiChang/CedarHollow/Interaction/I03"
PARENT = "/Game/BenRenZaiChang/CedarHollow/Prologue/Rooms02/M_CH_PR02"
MODE = "/Script/WastelandAdventure.WAReceiptLabMode"
HAND_MATERIAL = "/Game/BenRenZaiChang/CedarHollow/Interaction/I02Hand/M_FP10_Mercer"
START = (-6821, -4, -5906)
TEXTURES = {"BaseColor": ("BaseColor", "DEFAULT"), "Normal_DX": ("Normal", "NORMALMAP"), "ORM": ("ORM", "MASKS")}
MI = "MI_I03_Receipt"
ED = u.EditorAssetLibrary
ME = u.MaterialEditingLibrary
TOOLS = u.AssetToolsHelpers.get_asset_tools()
MESH = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
EDITOR = u.get_editor_subsystem(u.UnrealEditorSubsystem)
LEVELS = u.get_editor_subsystem(u.LevelEditorSubsystem)
ACTORS = u.get_editor_subsystem(u.EditorActorSubsystem)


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


def fetch(data, name, file=None, options=None):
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
    else:
        assert name == MI
        result = TOOLS.create_asset(name, BASE, u.MaterialInstanceConstant, u.MaterialInstanceConstantFactoryNew())
    assert result and result.get_path_name().split(".")[0] == path, path
    return result, True


def save_new(data, obj):
    name = obj.get_name()
    assert name not in data["assets"] and obj.get_path_name().split(".")[0] == BASE + "/" + name
    assert ED.save_loaded_asset(obj, False)
    data["assets"][name] = digest(package(BASE + "/" + name))
    checkpoint(data)


def material(data):
    textures = {}
    for key, (suffix, codec) in TEXTURES.items():
        name = "T_I03_" + suffix
        tex, new = fetch(data, name, ART / (name + ".png"))
        compression = getattr(u.TextureCompressionSettings, "TC_" + codec)
        if new:
            props(tex, compression_settings=compression, srgb=(key == "BaseColor"), flip_green_channel=False)
            save_new(data, tex)
        # A newly loaded texture can still be showing the async compilation proxy.
        u.SystemLibrary.execute_console_command(EDITOR.get_editor_world(), "Editor.AsyncAssetCompilationFinishAll")
        size = tex.blueprint_get_size_x(), tex.blueprint_get_size_y()
        u.log("I03 " + name + " " + str(size))
        assert size == (2048, 2048), (name, size)
        assert get(tex, "compression_settings") == compression and get(tex, "srgb") == (key == "BaseColor")
        textures[key] = tex

    mat, new = fetch(data, MI)
    parent = u.load_asset(PARENT)
    if new:
        ME.set_material_instance_parent(mat, parent)
        for key, tex in textures.items():
            assert ME.set_material_instance_texture_parameter_value(mat, u.Name(key), tex)
        ME.update_material_instance(mat)
        save_new(data, mat)
    assert get(mat, "parent") == parent
    for key, tex in textures.items():
        assert ME.get_material_instance_texture_parameter_value(mat, u.Name(key)) == tex
    return mat


def mesh(data, spec, mat):
    name = spec["name"]
    opts = props(u.FbxImportUI(), automated_import_should_detect_type=False, import_mesh=True,
                 mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH, import_as_skeletal=False,
                 import_materials=False, import_textures=False, import_animations=False)
    props(opts, static_mesh_import_data=props(get(opts, "static_mesh_import_data"), auto_generate_collision=False,
          remove_degenerates=False, combine_meshes=True, generate_lightmap_u_vs=True, build_nanite=False,
          normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS, convert_scene=True,
          convert_scene_unit=True, import_uniform_scale=1.0))
    sm, new = fetch(data, name, ART / (name + ".fbx"), opts)
    if new:
        build = props(MESH.get_lod_build_settings(sm, 0), generate_lightmap_u_vs=True,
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
    u.log("I03 " + name + " " + str(info))
    for k in ("lo", "hi"):
        assert math.dist(info[k], spec[k]) < .015, (name, k, info[k], spec[k])
    assert MESH.get_lod_count(sm) == 1 and not sm.has_valid_nanite_data()
    # GetNumUVChannels reads the source mesh description, excluding build-generated UVs.
    settings = MESH.get_lod_build_settings(sm, 0)
    assert info["uv"] == 1 and info["tris"] == spec["triangles"], (name, info)
    assert get(settings, "use_full_precision_u_vs") and get(settings, "generate_lightmap_u_vs")
    assert get(settings, "src_lightmap_index") == 0 and get(settings, "dst_lightmap_index") == 1
    assert get(sm, "light_map_coordinate_index") == 1
    assert sm.get_num_sections(0) == 1 and sm.get_material(0) == mat
    data["meshes"][name] = info
    if new:
        save_new(data, sm)
    return sm


def lab_world():
    world = EDITOR.get_editor_world()
    assert world.get_path_name().split(".")[0] == LAB
    return world


def one(label):
    found = [a for a in ACTORS.get_all_level_actors() if a.get_actor_label() == label]
    assert len(found) == 1, label
    assert found[0].get_path_name().split(".")[0] == LAB
    return found[0]


def hand(data):
    name = "SK_I03_PaperHand"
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
    assert data["morphs"] == ["Cradle", "Paper", "Relax", "Slide", "Tuck"]


def place(data, mode, paper, mat):
    path = package(LAB, ".umap")
    if path.exists():
        assert digest(path) == data.get("empty_copy")
        assert LEVELS.load_level(LAB)
    else:
        assert not ED.does_asset_exist(LAB)
        assert LEVELS.new_level_from_template(LAB, SOURCE)
        lab_world()
        if path.exists():
            data["empty_copy"] = digest(path)
            checkpoint(data)
    world = lab_world()
    props(world.get_world_settings(), default_game_mode=mode)
    obj = one("PR02_121_PickupSlip")
    cup = one("PR02_118_CoffeeCup")
    pos = xyz(obj.get_actor_location())
    assert math.dist(pos, [-6691,-8,-5922]) < .05 and abs(obj.get_actor_rotation().yaw + 99) < .05, pos
    assert math.dist(xyz(cup.get_actor_location()), [-6677,0,-5922]) < .05
    for actor in (obj,cup):
        actor.get_component_by_class(u.StaticMeshComponent).set_mobility(u.ComponentMobility.MOVABLE)
    comp = obj.get_component_by_class(u.StaticMeshComponent)
    comp.set_static_mesh(paper)
    comp.set_material(0,mat)
    comp.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    cup.set_actor_location(cup.get_actor_location()+u.Vector(0,-17,0),False,True)
    start = one("PR03_Start")
    start.set_actor_location_and_rotation(u.Vector(*START),u.Rotator(pitch=-31,yaw=-1.75),False,True)
    cam = one("PR03_Inspect")
    aim = u.MathLibrary.find_look_at_rotation(cam.get_actor_location(),obj.get_actor_location()+u.Vector(2,1,0))
    cam.set_actor_rotation(aim,True)
    cam.get_component_by_class(u.CameraComponent).set_field_of_view(48)
    data["placement"] = {a.get_actor_label():xyz(a.get_actor_location()) for a in [obj,cup,start,cam]}
    assert LEVELS.save_current_level()
    data["sha256"] = digest(path)
    checkpoint(data)


def create():
    assert EDITOR.get_editor_world().get_path_name().split(".")[0] not in (SOURCE,LAB)
    OUT.mkdir(parents=True,exist_ok=True)
    source, target = package(SOURCE,".umap"), package(LAB,".umap")
    assert digest(source) == "88a41c9c2d5be75b460514305dfb312d9f535c0b8ca2ab620afb5bcbdbf57367"
    assert digest(package(PARENT)) == "84e2eaac535c622fdc9fcd7e9956acb306c8683fa65388194b6a751d6bce03c7"
    mode = u.load_class(None,MODE)
    assert mode
    inputs = {q.name:digest(q) for q in ART.iterdir() if q.suffix in (".png",".fbx",".json")}
    inputs.update(source=digest(source),skin=digest(package(HAND_MATERIAL)),parent=digest(package(PARENT)))
    data = json.loads(RECEIPT.read_bytes()) if RECEIPT.exists() else dict(
        assets={},inputs=inputs,meshes={},engine=u.SystemLibrary.get_engine_version(),complete=False)
    assert data["inputs"] == inputs and data["engine"] == u.SystemLibrary.get_engine_version()
    assert not target.exists() or digest(target) in (data.get("empty_copy"),data.get("sha256"))
    directory = package(BASE,"")
    if directory.exists():
        assert {q.name for q in directory.iterdir()} == {k+".uasset" for k in data["assets"]}
    else:
        assert not data["assets"]
        ED.make_directory(BASE)
    u.SystemLibrary.execute_console_command(EDITOR.get_editor_world(),"Interchange.FeatureFlags.Import.FBX 0")
    mat = material(data)
    shape = json.loads((ART/"Receipt.json").read_bytes())
    assert inputs["SM_I03_Receipt.fbx"]==shape["fbx"]
    paper = mesh(data,dict(name="SM_I03_Receipt",lo=shape["low"],hi=shape["high"],triangles=shape["triangles"]),mat)
    hand(data)
    assert len(data["assets"])==7
    if not data.get("sha256"):
        place(data,mode,paper,mat)
    assert digest(target)==data["sha256"]
    assert LEVELS.load_level(LAB)
    assert get(lab_world().get_world_settings(),"default_game_mode")==mode
    slip = one("PR02_121_PickupSlip").get_component_by_class(u.StaticMeshComponent)
    assert get(slip,"static_mesh")==paper and slip.get_material(0)==mat
    for label,pos in data["placement"].items():
        assert math.dist(pos,xyz(one(label).get_actor_location()))<.01
    for k,h in data["assets"].items():
        assert digest(package(BASE+"/"+k))==h,k
    assert digest(source)==inputs["source"]
    data["complete"] = True
    checkpoint(data)
    u.log("I03 MAP_SAVED "+str(data["placement"]))


create()
