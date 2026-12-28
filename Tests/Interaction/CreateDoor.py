"""UE 5.9 only. Create the I02 assets and map from the frozen PR02 station.

Start with an unrelated level in a clean, dedicated editor process. Re-running
checks existing outputs read-only. Only a byte-identical, untouched template
copy or previously completed imports recorded here can resume after failure.
"""
import hashlib
import json
import math
from pathlib import Path

import unreal as u

ROOT = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
ART = ROOT / "ArtSource/Blender/Interaction/I02"
OUT = ROOT / "Saved/Verification/I02"
RECEIPT = OUT / "Import.json"
SOURCE = "/Game/Maps/Prologue/Rooms02/L_PR02_CedarHollowPD"
LAB = "/Game/Maps/Tests/L_I02_WoodDoor"
BASE = "/Game/BenRenZaiChang/CedarHollow/Interaction/I02"
PARENT = "/Game/BenRenZaiChang/CedarHollow/Prologue/Rooms02/M_CH_PR02"
MODE = "/Script/WastelandAdventure.WAWoodDoorLabMode"
CLASS = "/Script/WastelandAdventure.WAWoodDoor"
ORIGIN = (-7430, 2100, -6000)
START = (-7290, 2088, -5898)
PARTS = ("Frame", "Hall", "Leaf", "Lever", "Bolt")
TEXTURES = {"BaseColor": ("Wood", "DEFAULT"), "Normal_DX": ("Normal", "NORMALMAP"), "ORM": ("ORM", "MASKS")}
MI = "MI_I02_Joinery"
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
        name = "T_I02_" + suffix
        tex, new = fetch(data, name, ART / "Textures" / (name + ".png"))
        compression = getattr(u.TextureCompressionSettings, "TC_" + codec)
        if new:
            props(tex, compression_settings=compression, srgb=(key == "BaseColor"), flip_green_channel=False)
            save_new(data, tex)
        # A newly loaded texture can still be showing the async compilation proxy.
        u.SystemLibrary.execute_console_command(EDITOR.get_editor_world(), "Editor.AsyncAssetCompilationFinishAll")
        size = tex.blueprint_get_size_x(), tex.blueprint_get_size_y()
        u.log("I02 " + name + " " + str(size))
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
    sm, new = fetch(data, name, ART / "Exports" / (name + ".fbx"), opts)
    body = get(sm, "body_setup")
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
        boxes = []
        for item in spec["boxes"]:
            x, y, z = item["size"]
            boxes.append(props(u.KBoxElem(), center=u.Vector(*item["center"]), x=x, y=y, z=z))
        props(body, agg_geom=props(get(body, "agg_geom"), box_elems=boxes))
        MESH.set_collision_complexity(sm, u.CollisionTraceFlag.CTF_USE_SIMPLE_AND_COMPLEX)

    bounds = sm.get_bounding_box()
    boxes = [{"center": xyz(get(box, "center")), "size": [get(box, c) for c in "xyz"]}
             for box in get(get(body, "agg_geom"), "box_elems")]
    info = dict(lo=xyz(bounds.min), hi=xyz(bounds.max), tris=sm.get_num_triangles(0),
                uv=MESH.get_num_uv_channels(sm, 0), boxes=boxes)
    u.log("I02 " + name + " " + str(info))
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
    assert MESH.get_simple_collision_count(sm) == len(boxes) == len(spec["boxes"])
    assert MESH.get_convex_collision_count(sm) == 0
    for ref in spec["boxes"]:
        assert any(math.dist(a["center"], ref["center"]) < .01 and
                   math.dist(a["size"], ref["size"]) < .01 for a in boxes), (name, ref)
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


def spawn(cls, label, position=ORIGIN):
    lab_world()
    actor = ACTORS.spawn_actor_from_class(cls, u.Vector(*position), u.Rotator(yaw=180))
    assert actor and actor.get_path_name().split(".")[0] == LAB
    actor.set_actor_label(label)
    actor.set_actor_scale3d(u.Vector(1, 1, 1))
    actor.set_actor_location_and_rotation(u.Vector(*position), u.Rotator(yaw=180), False, True)
    props(actor, tags=[u.Name(label)])
    return actor


def place(data, meshes, mode, door_class):
    lab = package(LAB, ".umap")
    if lab.exists():
        assert digest(lab) == data.get("empty_copy"), "Refuse to replace an existing map"
        assert LEVELS.load_level(LAB)
    else:
        assert not ED.does_asset_exist(LAB)
        assert LEVELS.new_level_from_template(LAB, SOURCE)
        lab_world()
        if lab.exists():
            data["empty_copy"] = digest(lab)
            checkpoint(data)
    world = lab_world()
    old = one("PR02_026_P_FrontDoor")
    for actor in (old, one("PR02_011_P_Entry")):
        assert math.dist(xyz(actor.get_actor_location()), ORIGIN) < .03
        assert abs(actor.get_actor_rotation().yaw - 90) < .05
    assert get(old.get_component_by_class(u.StaticMeshComponent), "static_mesh").get_name() == "SM_CH_PR02_P_FrontDoor"
    start = one("PR03_Start")
    assert isinstance(start, u.PlayerStart)
    props(world.get_world_settings(), default_game_mode=mode)
    assert ACTORS.destroy_actor(old)
    start.set_actor_location_and_rotation(u.Vector(*START), u.Rotator(yaw=-171), False, True)

    for key in ("Frame", "Hall"):
        part = spawn(u.StaticMeshActor, "I02_" + key)
        comp = part.get_component_by_class(u.StaticMeshComponent)
        comp.set_static_mesh(meshes[key])
        comp.set_mobility(u.ComponentMobility.STATIC)
    door = spawn(door_class, "I02_Door")
    for key in ("Leaf", "Lever", "Bolt"):
        comp = get(door, key.lower())
        comp.set_static_mesh(meshes[key])

    # Retain the PR02 overhead. Warm grazing light catches the lock, cool spill
    # becomes visible only as the leaf swings out into the rear passage.
    for label, pos, lumens, radius, rgb in (
            ("I02_Bounce", (-7335, 1972, -5810), 260, 245, (255, 206, 152)),
            ("I02_Spill", (-7550, 2180, -5754), 825, 395, (191, 219, 255)),
            ("I02_Window", (-7860, 2070, -5814), 720, 350, (201, 223, 255))):
        light = spawn(u.PointLight, label, pos).get_component_by_class(u.PointLightComponent)
        light.set_mobility(u.ComponentMobility.MOVABLE)
        props(light, intensity_units=u.LightUnits.LUMENS, intensity=float(lumens),
              attenuation_radius=float(radius), source_radius=12., cast_shadows=True,
              light_color=u.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    ACTORS.set_selected_level_actors([])


def verify(kit, meshes, mode, door_class):
    world = lab_world()
    assert get(world.get_world_settings(), "default_game_mode") == mode
    assert math.dist(xyz(one("PR03_Start").get_actor_location()), START) < .03
    assert not any(a.get_actor_label() == "PR02_026_P_FrontDoor" for a in ACTORS.get_all_level_actors())
    one("PR02_011_P_Entry")
    door = one("I02_Door")
    assert door.get_class() == door_class
    positions = {}
    for key in PARTS:
        fixed = key in ("Frame", "Hall")
        actor = one("I02_" + key) if fixed else door
        assert actor.get_actor_label() in map(str, actor.tags)
        c = actor.get_component_by_class(u.StaticMeshComponent) if fixed else get(door, key.lower())
        assert get(c, "static_mesh") == meshes[key]
        assert get(c, "mobility") == (u.ComponentMobility.STATIC if fixed else u.ComponentMobility.MOVABLE)
        x, y, z = kit[key]["pivot"]
        positions[key] = xyz(c.get_world_location())
        assert math.dist(positions[key], [ORIGIN[0]-x, ORIGIN[1]-y, ORIGIN[2]+z]) < .02, positions
        assert math.dist(xyz(c.get_world_scale()), (1, 1, 1)) < .0001
        assert abs(abs(c.get_world_rotation().yaw) - 180) < .01
    return positions


def create():
    assert not EDITOR.get_game_world()
    assert EDITOR.get_editor_world().get_path_name().split(".")[0] not in (LAB, SOURCE)
    source = package(SOURCE, ".umap")
    lab = package(LAB, ".umap")
    assert digest(source) == "a55ce8942d289119c4e39cf57e94c7320d3e0dc86a7e87a62abb7b84b64a82bb"
    assert digest(package(PARENT)) == "84e2eaac535c622fdc9fcd7e9956acb306c8683fa65388194b6a751d6bce03c7"
    mode, door_class = (u.load_class(None, path) for path in (MODE, CLASS))
    assert mode and door_class
    manifest = ART / "Exports/I02.json"
    kit = json.loads(manifest.read_bytes())
    assert set(kit) == set(PARTS)
    inputs = dict(source=digest(source), parent=digest(package(PARENT)), manifest=digest(manifest))
    for key, spec in kit.items():
        assert spec["name"] == "SM_I02_" + key
        assert digest(ART / "Exports" / (spec["name"] + ".fbx")) == spec["sha256"]
    for suffix, _ in TEXTURES.values():
        inputs[suffix] = digest(ART / "Textures" / ("T_I02_" + suffix + ".png"))

    OUT.mkdir(parents=True, exist_ok=True)
    data = json.loads(RECEIPT.read_bytes()) if RECEIPT.exists() else dict(
        engine=u.SystemLibrary.get_engine_version(), inputs=inputs, level=LAB,
        game_mode=MODE, assets={}, meshes={}, complete=False)
    assert data["inputs"] == inputs and data["engine"] == u.SystemLibrary.get_engine_version()
    assert not lab.exists() or digest(lab) in (data.get("empty_copy"), data.get("sha256")), "Map already exists"
    target = ROOT / "Content" / BASE.removeprefix("/Game/")
    if target.exists():
        assert {a.name for a in target.iterdir()} == {a + ".uasset" for a in data["assets"]}, "Unexpected files"
    else:
        assert not data["assets"]
        ED.make_directory(BASE)
    u.SystemLibrary.execute_console_command(EDITOR.get_editor_world(), "Interchange.FeatureFlags.Import.FBX 0")
    mat = material(data)
    meshes = {k: mesh(data, kit[k], mat) for k in PARTS}
    assert len(data["assets"]) == 9
    if not data.get("sha256"):
        place(data, meshes, mode, door_class)
        verify(kit, meshes, mode, door_class)
        assert LEVELS.save_current_level()
        data["sha256"] = digest(lab)
        checkpoint(data)
    assert digest(lab) == data["sha256"]
    assert LEVELS.load_level(LAB)
    data["positions"] = verify(kit, meshes, mode, door_class)
    assert digest(source) == inputs["source"] and digest(package(PARENT)) == inputs["parent"]
    for name, sha in data["assets"].items():
        assert digest(package(BASE + "/" + name)) == sha, name
    data["complete"] = True
    checkpoint(data)
    u.log("I02 MAP_SAVED " + data["sha256"] + " " + str(data["positions"]))


create()
