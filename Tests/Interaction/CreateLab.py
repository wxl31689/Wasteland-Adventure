"""Create the I01 lab from a read-only station template. Run once in UE 5.9."""
import hashlib
import json
from pathlib import Path

import unreal as u

ROOT = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
OUT = ROOT / "Saved/Verification/I01"
SOURCE = "/Game/Maps/Prologue/Rooms02/L_PR02_CedarHollowPD"
LAB = "/Game/Maps/Tests/L_I01_Interaction"
STATION_HASH = "a55ce8942d289119c4e39cf57e94c7320d3e0dc86a7e87a62abb7b84b64a82bb"
MODE = "/Script/WastelandAdventure.WAInteractionLabMode"


def package(name):
    return ROOT / "Content" / (name.removeprefix("/Game/") + ".umap")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def create():
    OUT.mkdir(exist_ok=True, parents=True)
    editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
    levels = u.get_editor_subsystem(u.LevelEditorSubsystem)
    actors = u.get_editor_subsystem(u.EditorActorSubsystem)
    assert not editor.get_game_world()
    assert digest(package(SOURCE)) == STATION_HASH, "Recheck the station layout first"
    assert not package(LAB).exists() and not u.EditorAssetLibrary.does_asset_exist(LAB), "Lab already exists"
    mode = u.load_class(None, MODE)
    assert mode, MODE
    # Only mutate actors after verifying the new package. No global dirty-package save.
    assert levels.new_level_from_template(LAB, SOURCE)
    world = editor.get_editor_world()
    assert world.get_path_name().split(".")[0] == LAB
    world.get_world_settings().set_editor_property("default_game_mode", mode)
    listed = list(actors.get_all_level_actors())

    def one(label):
        found = [a for a in listed if a.get_actor_label() == label]
        assert len(found) == 1, (label, len(found))
        return found[0]

    start = one("PR03_Start")
    assert isinstance(start, u.PlayerStart)
    start.set_actor_location_and_rotation(u.Vector(-6835, 2090, -5906), u.Rotator(yaw=-9), False, True)
    tags = {"PR02_128_BankLamp": "I01_Lamp", "PR02_Light_08": "I01_Light",
            "PR02_Light_09": "I01_Light", "PR02_051_P_Transom": "I01_Partition"}
    for label, tag in tags.items():
        actor = one(label)
        actor.set_editor_property("tags", list(actor.tags) + [u.Name(tag)])
        if tag == "I01_Light":
            light = actor.get_component_by_class(u.LightComponent)
            assert light and light.get_editor_property("mobility") == u.ComponentMobility.MOVABLE
    for tag in ["PR03_Ledger", "PR03_Phone", "PR03_Door", "PR03_CloseUp"]:
        assert sum(tag in map(str, a.tags) for a in listed) == 1, tag
    assert levels.save_current_level()
    assert digest(package(SOURCE)) == STATION_HASH
    result = {"engine": u.SystemLibrary.get_engine_version(), "template": STATION_HASH, "level": LAB,
              "sha256": digest(package(LAB)), "actors": len(listed), "tags": tags, "game_mode": MODE}
    (OUT / "Map.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    u.log("I01 MAP_SAVED " + str(result))


create()
