"""Targeted I01 D3D12 PIE test. No map saves or direct calls to gameplay actions."""
import hashlib
import json
import math
import time
import traceback
from pathlib import Path

import unreal as u

ROOT = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
OUT = ROOT / "Saved/Verification/I01" / time.strftime("PIE_%Y%m%d_%H%M%S")
OUT.mkdir(parents=True)
LEVEL = "/Game/Maps/Tests/L_I01_Interaction"
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels = u.get_editor_subsystem(u.LevelEditorSubsystem)
G = u.GameplayStatics
start = time.monotonic()
record = {"engine": u.SystemLibrary.get_engine_version(), "checks": [], "screens": {}}


def save():
    (OUT / "Result.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf8")


def xyz(v):
    return [round(x, 4) for x in (v.x, v.y, v.z)]


def cmd(line):
    u.SystemLibrary.execute_console_command(world, line, pc)


def wait(seconds):
    end = G.get_time_seconds(world) + seconds
    while G.get_time_seconds(world) < end:
        yield


def press(key="E", duration=.10, after=.36):
    cmd("Input.+key " + key)
    yield from wait(duration)
    cmd("Input.-key " + key)
    yield from wait(after)


def aim(point, yaw=0., pitch=0.):
    look = u.MathLibrary.find_look_at_rotation(camera.get_camera_location(), point)
    pc.set_control_rotation(u.Rotator(yaw=look.yaw + yaw, pitch=look.pitch + pitch))
    yield from wait(.2)


def place(x, y):
    pawn.set_actor_location(u.Vector(x, y, -5906), False, True)
    yield from wait(.26)
    loc = pawn.get_actor_location()
    assert abs(loc.x - x) < .5 and abs(loc.y - y) < .5, (loc, x, y)


def tagged(tag):
    found = G.get_all_actors_with_tag(world, u.Name(tag))
    assert len(found) == 1, (tag, len(found))
    return found[0]


def sample():
    focus = sensor.get_editor_property("focus")
    obstacle = focus.get_editor_property("obstacle")
    lights = G.get_all_actors_with_tag(world, u.Name("I01_Light"))
    assert len(lights) == 2
    return dict(status=focus.get_editor_property("status").name.lower().replace("_", ""),
                action=str(focus.get_editor_property("id")), cue=str(focus.get_editor_property("prompt")),
                blocker=obstacle.get_actor_label() if obstacle else None,
                distance=round(focus.get_editor_property("distance"), 3),
                dot=round(focus.get_editor_property("alignment"), 6),
                changes=pawn.get_editor_property("lamp_changes"),
                lights=[a.get_component_by_class(u.LightComponent).is_visible() for a in lights],
                step=pawn.get_editor_property("step").name.lower(), inspecting=pawn.get_editor_property("inspecting"),
                position=xyz(pawn.get_actor_location()), time=round(G.get_time_seconds(world), 3))


def check(label, **expected):
    data = sample()
    record["checks"].append(dict(test=label, expected=expected, actual=data))
    save()
    u.log("I01 " + label + " " + str(data))
    for key, val in expected.items():
        assert data[key] == val, (label, key, data[key], val)
    assert bool(data["cue"]) == (data["status"] == "ready"), (label, data)
    return data


def shot(key):
    path = OUT / (key + ".png")
    cmd("Shot ShowUI -nosuffix filename=" + path.as_posix())
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        yield
        if path.exists():
            try:
                blob = path.read_bytes()
            except OSError:
                continue
            if blob.startswith(b"\x89PNG") and b"IEND" in blob[-24:]:
                record["screens"][key] = hashlib.sha256(blob).hexdigest()
                save()
                yield from wait(.08)
                return
    raise RuntimeError("Missing " + str(path))


def connect(before_reset=None):
    global world, pawn, pc, camera, sensor, phone, ledger, lamp
    deadline = time.monotonic() + 95
    while time.monotonic() < deadline:
        yield
        world = editor.get_game_world()
        if world and world.get_name() == LEVEL.split("/")[-1] and G.get_time_seconds(world) > .55:
            if before_reset is not None and G.get_time_seconds(world) >= before_reset:
                continue  # Same map name, but travel hasn't retired the old play world yet.
            pawn = G.get_player_character(world, 0)
            pc = G.get_player_controller(world, 0)
            if pc and pawn:
                break
    else:
        raise RuntimeError("No playable lab")
    assert "UEDPIE_" in world.get_path_name(), world
    assert G.get_game_mode(world).get_class().get_name() == "WAInteractionLabMode"
    assert pawn.get_class().get_name() == "WAInteractionLabPlayer"
    sensor = pawn.get_editor_property("interaction")
    assert sensor.get_class().get_name() == "WAInteractionComponent"
    camera = G.get_player_camera_manager(world, 0)
    phone = tagged("PR03_Phone")
    # The handset aim point is 5.37 cm along the phone's local Y, 13.15 cm above its pivot.
    phone = phone.get_actor_location() + phone.get_actor_right_vector() * 5.37 + u.Vector(0, 0, 13.15)
    ledger = tagged("PR03_Ledger").get_actor_location() + u.Vector(0, 0, 2.5)
    lamp = tagged("I01_Lamp").get_actor_location() + u.Vector(0, 0, 28)
    record["points"] = dict(phone=xyz(phone), ledger=xyz(ledger), lamp=xyz(lamp))
    record["world"] = world.get_path_name()
    cmd("t.MaxFPS 45")
    yield from wait(.55)

def play():
    global world, pawn, pc, camera, sensor
    assert not editor.get_game_world()
    assert editor.get_editor_world().get_path_name().split(".")[0] == LEVEL
    disk = ROOT / "Content/Maps/Tests/L_I01_Interaction.umap"
    record["map"] = hashlib.sha256(disk.read_bytes()).hexdigest()
    u.SystemLibrary.execute_console_command(editor.get_editor_world(), "Editor.AsyncAssetCompilationFinishAll")
    levels.editor_request_begin_play()
    yield from connect()
    yield from aim(phone)
    check("start", status="outofrange", step="call", changes=0, lights=[True, True])
    yield from shot("Approach")
    # Real movement while holding a previously rejected E must never auto-answer.
    cmd("Input.+key E")
    yield from wait(.15)
    check("out of reach press latched", status="held", step="call")
    cmd("Input.+key W")
    while pawn.get_actor_location().x < -6730:
        assert G.get_time_seconds(world) < 24
        yield
    # UE 5.9 RemoveForcedInput flushes every simulated key. Stop W only AFTER checking
    # the held E, otherwise a synthetic release followed by a fresh E invalidates this test.
    assert math.dist(xyz(pawn.get_actor_location()), xyz(phone)) < 190
    check("walk into range holding E", status="held", step="call")
    cmd("Input.-key E")
    cmd("Input.-key W")
    yield from wait(.35)
    yield from aim(phone)
    check("release after rejection", status="ready", step="call", action="Answer")

    # The boundary is a 3D sphere about the player, measured independently of the camera.
    dz = pawn.get_actor_location().z - phone.z
    for distance in (191., 189.):
        yield from place(phone.x - math.sqrt(distance**2 - dz**2), phone.y)
        yield from aim(phone)
        row = check("distance " + str(distance), status="outofrange" if distance > 190 else "ready",
                    action="Answer", step="call")
        assert abs(row["distance"] - distance) < .25
        if distance > 190:
            yield from press()
            check("outside rejected", status="outofrange", step="call")
    yield from aim(phone, yaw=180)
    yield from press()
    check("back turned", status="notfacing", step="call", changes=0)
    yield from aim(phone, pitch=15)
    yield from press()
    check("above cone", status="notfacing", step="call")
    yield from aim(phone, pitch=13)
    check("inside cone", status="ready", action="Answer", cue="接听电话")

    # Walk up to the counter and then left through the gap in the queue rails.
    # This position must be reachable with the player's real capsule.
    pc.set_control_rotation(u.Rotator(yaw=0., pitch=-18.))
    yield from press("W", .72, .24)
    cmd("Input.+key A")
    timeout = G.get_time_seconds(world) + 3
    while pawn.get_actor_location().y > 1920:
        assert G.get_time_seconds(world) < timeout, xyz(pawn.get_actor_location())
        yield
    cmd("Input.-key A")
    yield from wait(.25)
    yield from aim(phone)
    blocked = check("through divider", status="obstructed", blocker="PR02_051_P_Transom", action="Answer")
    assert blocked["dot"] > .999 and blocked["distance"] < 190
    yield from shot("Obstruction")
    yield from press()
    check("through divider rejected", status="obstructed", step="call", changes=0)

    yield from place(-6706, 2096)
    yield from aim(ledger)
    yield from press()
    check("ledger gated", status="unavailable", action="Read", step="call", inspecting=False)
    # Both ledger and lamp fit inside the cone. The locked ledger is slightly closer to the dot.
    between = ledger * .61 + lamp * .39
    yield from aim(between)
    check("usable before locked", status="ready", action="Lamp", changes=0)
    yield from aim(lamp)
    check("lamp prompt", status="ready", cue="关闭台灯", action="Lamp")
    yield from shot("LampOn")
    cmd("Input.+key E")
    yield from wait(1.15)
    check("long press", status="held", changes=1, lights=[False, False])
    yield from aim(phone)
    check("change target while held", status="held", changes=1, step="call")
    cmd("Input.-key E")
    yield from wait(.18)
    yield from aim(lamp)
    check("lamp prompt changed", status="ready", changes=1, cue="打开台灯")
    yield from shot("LampOff")
    # Slow down game time so both genuine press/release pairs land within the debounce interval.
    cmd("slomo 0.2")
    yield from wait(.06)
    yield from press(duration=.04, after=.04)
    check("release cooldown", status="cooldown", changes=2, lights=[True, True])
    yield from press(duration=.04, after=.05)
    check("fast second press filtered", changes=2, lights=[True, True])
    cmd("slomo 1")
    yield from wait(.42)
    yield from press()
    check("next intentional press", status="ready", changes=3, lights=[False, False])
    yield from press()
    check("restore lamp", status="ready", changes=4, lights=[True, True])

    yield from aim(phone)
    check("clear sight", status="ready", cue="接听电话", action="Answer")
    yield from shot("Phone")
    cmd("Input.+key E")
    yield from wait(1.08)
    check("receiver lifted", status="busy", step="report", inspecting=False)
    assert tagged("PR03_Phone").get_editor_property("hidden")
    hand = next(m for m in pawn.get_components_by_class(u.SkeletalMeshComponent) if m.get_name() == "RightHand")
    assert hand.is_visible() and hand.get_morph_target("Phone") > .85
    yield from shot("Answer")
    yield from wait(2.35)
    check("held through recovery", status="held", step="report", inspecting=False)
    cmd("Input.-key E")
    yield from wait(.2)
    assert not hand.is_visible() and not tagged("PR03_Phone").get_editor_property("hidden")
    check("call consumed", status="unavailable", action="Answer")
    yield from aim(between)
    check("closest aim after unlock", status="ready", action="Read")
    yield from aim(ledger)
    check("ledger unlocked", status="ready", cue="查看出勤簿", action="Read")
    yield from shot("Ledger")
    yield from press(after=.57)
    check("modal prompt", status="ready", inspecting=True, cue="签出", step="report")
    yield from press("Q", after=.55)
    check("cancel inspect", status="ready", inspecting=False, step="report", action="Read")
    yield from press(after=.55)
    yield from press(duration=1.3, after=.32)
    check("one signature", status="ready", inspecting=True, step="signed", cue="离开柜台")
    yield from shot("Signed")
    yield from press(after=.55)
    check("stand", status="unavailable", inspecting=False, step="signed")
    yield from press()
    check("no double sign", step="signed", inspecting=False, changes=4)
    yield from aim(lamp)
    check("lamp remains usable", action="Lamp", status="ready")
    # Reset must restore the isolated level, never travel to chapter one.
    cmd("Input.+key R")
    yield from wait(.45)
    check("hold reset", step="signed", changes=4)
    previous_time = G.get_time_seconds(world)
    cmd("Input.-key R")
    world = pawn = pc = camera = sensor = hand = None
    yield from connect(previous_time)
    check("fresh local reset", step="call", inspecting=False, changes=0, lights=[True, True])
    assert hashlib.sha256(disk.read_bytes()).hexdigest() == record["map"]
    levels.editor_request_end_play()
    while editor.get_game_world():
        yield
    record["complete"] = True


def tick(_):
    try:
        if time.monotonic() - start > 260:
            raise TimeoutError("Lab time limit")
        next(flow)
        return
    except StopIteration:
        u.log("I01 PLAY_OK " + str(len(record["checks"])))
    except Exception:
        record["error"] = traceback.format_exc()
        u.log_error("I01 FAILED " + record["error"])
        if editor.get_game_world():
            levels.editor_request_end_play()
    u.unregister_slate_post_tick_callback(handle)
    save()
    u.EditorPythonScripting.set_keep_python_script_alive(False)


u.log("I01 output " + str(OUT))
flow = play()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(tick)
