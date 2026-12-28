"""UE 5.9 D3D12 PIE. Only simulated player inputs trigger the I02 interaction.
Run with sound enabled for the full test. -I02HandReview selects just the FP10
visual and input checks. Result.json retains the visible poses for CheckContact.py.
"""
import hashlib
import json
import math
import time
import traceback
from pathlib import Path

import unreal as u

ROOT = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
HAND_REVIEW = "-I02HandReview" in u.SystemLibrary.get_command_line().split()
OUT = ROOT / "Saved/Verification" / ("I02Hand" if HAND_REVIEW else "I02") / time.strftime("PIE_%Y%m%d_%H%M%S")
OUT.mkdir(parents=True)
LEVEL = "/Game/Maps/Tests/L_I02_WoodDoor"
DISK = ROOT / "Content/Maps/Tests/L_I02_WoodDoor.umap"
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels = u.get_editor_subsystem(u.LevelEditorSubsystem)
G = u.GameplayStatics
start = time.monotonic()
record = dict(engine=u.SystemLibrary.get_engine_version(), checks=[], frames=[], mechanics=[],
              screens={}, states=[], audio={})
take = None


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save():
    (OUT / "Result.json").write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf8")


def now():
    return round(G.get_time_seconds(world), 6)


def xyz(v):
    return [round(x, 6) for x in (v.x, v.y, v.z)]


def rot(r):
    return [round(x, 6) for x in (r.pitch, r.yaw, r.roll)]


def transform(component):
    return xyz(component.get_world_location()) + rot(component.get_world_rotation())


def cmd(line):
    u.SystemLibrary.execute_console_command(world, line, pc)


def phase():
    return mode.get_editor_property("phase").name.lower()


def clock():
    return round(mode.get_editor_property("action_time"), 6)


def sample():
    focus = sensor.get_editor_property("focus")
    obstacle = focus.get_editor_property("obstacle")
    return dict(phase=phase(), time=clock(), world=now(), position=xyz(pawn.get_actor_location()),
                commits=mode.get_editor_property("commits"), locked=mode.get_editor_property("locked"),
                ignores_move=pc.is_move_input_ignored(), ignores_look=pc.is_look_input_ignored(),
                visible=hand.is_visible(), status=focus.get_editor_property("status").name.lower().replace("_", ""),
                cue=str(focus.get_editor_property("prompt")), distance=round(focus.get_editor_property("distance"), 4),
                blocker=obstacle.get_actor_label() if obstacle else None, yaw=transform(leaf)[4], roll=transform(lever)[5])


def check(name, **expected):
    data = sample()
    record["checks"].append(dict(test=name, actual=data, expected=expected))
    u.log("I02 " + name + " " + str(data))
    save()
    for k, v in expected.items():
        assert data[k] == v, (name, k, data[k], v)
    if not data["locked"]:
        assert not (data["ignores_move"] or data["ignores_look"]), (name, data)
    if data["status"] == "ready":
        assert data["cue"].strip(), name
    return data


def capture():
    # Called every Slate tick, including while screenshots are waiting on the renderer.
    if not take:
        return
    states = record["states"]
    if states and states[-1]["take"] == take and states[-1]["world"] == now():
        return
    row = dict(take=take, time=clock(), phase=phase(), world=now(), wall=round(time.monotonic()-start, 6),
               position=xyz(pawn.get_actor_location()), camera=xyz(camera.get_camera_location()) +
               rot(camera.get_camera_rotation()), commits=mode.get_editor_property("commits"),
               locked=mode.get_editor_property("locked"), visible=hand.is_visible(),
               leaf=transform(leaf), lever=transform(lever), bolt=transform(bolt))
    states.append(row)
    if row["visible"]:
        weights = [round(hand.get_morph_target(key), 7) for key in ("Relax", "Hook", "Phone")]
        record["frames"].append(dict(row, hand=transform(hand), weights=weights, frame=transform(frame)))
        assert abs(sum(weights) - 1) < .002, (take, row, weights)
    elif row["commits"] and (row["locked"] or not record["mechanics"] or
                             record["mechanics"][-1]["phase"] != "open"):
        # Preserve the rest of the inertial swing for source-mesh intersection replay.
        record["mechanics"].append(dict(row, frame=transform(frame)))


def wait(seconds):
    end = now() + seconds
    while now() < end:
        yield


def until(predicate, timeout=5):
    end = now() + timeout
    while not predicate():
        assert now() < end, sample()
        yield


def press(key, duration=.10, after=.36):
    cmd("Input.+key " + key)
    yield from wait(duration)
    cmd("Input.-key " + key)
    yield from wait(after)


def aim(point, yaw=0):
    look = u.MathLibrary.find_look_at_rotation(camera.get_camera_location(), point)
    pc.set_control_rotation(u.Rotator(yaw=look.yaw + yaw, pitch=look.pitch))
    yield from wait(.20)


def place(loc):
    pawn.set_actor_location(loc, False, True)
    yield from wait(.3)
    assert math.dist(xyz(pawn.get_actor_location())[:2], xyz(loc)[:2]) < .6, (loc, sample())


def shot(name):
    path = OUT / (name + ".png")
    before = sample()
    cmd(("Shot" if HAND_REVIEW else "Shot ShowUI") + " -nosuffix filename=" + path.as_posix())
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        yield
        if path.exists():
            try:
                data = path.read_bytes()
            except OSError:
                continue
            if data.startswith(b"\x89PNG") and b"IEND" in data[-24:]:
                record["screens"][name] = dict(sha256=digest(path), requested=before, received=sample())
                return
    raise RuntimeError("Missing screenshot " + name)


def tagged(tag):
    found = G.get_all_actors_with_tag(world, u.Name(tag))
    assert len(found) == 1, (tag, len(found))
    return found[0]


def connect(previous_time=None):
    global world, pawn, pc, camera, mode, sensor, hand, leaf, lever, bolt, frame, grip, origin, home
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        yield
        world = editor.get_game_world()
        if not world or world.get_name() != LEVEL.split("/")[-1] or now() < .6:
            continue
        if previous_time is not None and now() >= previous_time:
            continue
        pawn = G.get_player_character(world, 0)
        pc = G.get_player_controller(world, 0)
        if pawn and pc:
            break
    else:
        raise RuntimeError("No playable door lab")
    assert "UEDPIE_" in world.get_path_name(), world
    mode = G.get_game_mode(world)
    assert mode.get_class().get_name() == "WAWoodDoorLabMode"
    components = {c.get_class().get_name(): c for c in pawn.get_components_by_class(u.ActorComponent)}
    sensor = components["WAInteractionComponent"]
    hand = components["WAInteractionHand"]
    record["hand_asset"] = hand.get_skeletal_mesh_asset().get_path_name()
    camera = G.get_player_camera_manager(world, 0)
    door = tagged("I02_Door")
    origin = door.get_actor_location()
    assert math.dist(xyz(origin), [-7430, 2100, -6000]) < .05, origin
    grip = origin + u.Vector(4.4, -33, 104)
    leaf, lever, bolt = [door.get_editor_property(key) for key in ("leaf", "lever", "bolt")]
    frame = tagged("I02_Frame").get_component_by_class(u.StaticMeshComponent)
    cmd("t.MaxFPS 45")
    yield from wait(.55)
    home = pawn.get_actor_location()
    record["world"] = world.get_path_name()
    record["player"] = pawn.get_class().get_name()


def restart():
    global world, pawn, pc, camera, mode, sensor, hand, leaf, lever, bolt, frame
    cmd("Input.+key R")
    yield from wait(.40)
    check("hold reset", phase="open", commits=1)
    previous = now()
    cmd("Input.-key R")
    world = pawn = pc = camera = mode = sensor = hand = leaf = lever = bolt = frame = None
    yield from connect(previous)
    check("reset on release", phase="idle", commits=0, locked=False, visible=False, status="ready")


def blocker():
    # Use a transient fixture on the PIE copy of the station transom. Restore it
    # before moving the player. No editor actors, packages or mesh assets are changed.
    prop = next(a for a in G.get_all_actors_of_class(world, u.StaticMeshActor)
                if a.get_actor_label() == "PR02_051_P_Transom")
    assert "UEDPIE_" in prop.get_path_name(), prop
    part = prop.get_component_by_class(u.StaticMeshComponent)
    old = prop.get_actor_transform()
    mesh = part.get_editor_property("static_mesh")
    mobility = part.get_editor_property("mobility")
    profile = part.get_collision_profile_name()
    try:
        part.set_mobility(u.ComponentMobility.MOVABLE)
        cube = u.load_asset("/Engine/BasicShapes/Cube")
        assert cube
        part.set_static_mesh(cube)
        part.set_collision_profile_name(u.Name("BlockAllDynamic"))
        prop.set_actor_scale3d(u.Vector(.32, .32, .80))
        prop.set_actor_location((camera.get_camera_location() + grip) * .5, False, True)
        yield from wait(.35)
        yield from press("E")
        check("line of sight denied", status="obstructed", commits=0, locked=False, visible=False)
        prop.set_actor_location(origin + u.Vector(-62, -17, 104), False, True)
        yield from wait(.4)
        yield from press("E", after=2.1)
        check("occupied swing denied", phase="idle", commits=0, locked=False, visible=False)
    finally:
        prop.set_actor_transform(old, False, True)
        part.set_static_mesh(mesh)
        part.set_collision_profile_name(profile)
        part.set_mobility(mobility)
    yield from wait(.4)


def begin_audio():
    info = record["audio"]
    info.update(name="I02_" + OUT.name, start=now(), wall_start=round(time.monotonic() - start, 6))
    try:
        mixer = getattr(u, "AudioMixerLibrary", None) or u.AudioMixerBlueprintLibrary
        mixer.start_recording_output(world, 8.0)
        return mixer
    except Exception:
        info["error"] = traceback.format_exc()
        u.log_warning("I02 MIX " + info["error"])


def end_audio(mixer):
    info = record["audio"]
    info.update(stop=now(), wall_stop=round(time.monotonic() - start, 6))
    if not mixer:
        return
    try:
        export = u.AudioRecordingExportType.WAV_FILE
        stop = getattr(mixer, "stop_recording_output", None) or mixer.finish_recording_output
        stop(world, export, info["name"], "")
        wave = ROOT / "Saved/BouncedWavFiles" / (info["name"] + ".wav")
        end = time.monotonic() + 10
        while time.monotonic() < end:
            yield
            if wave.exists() and wave.stat().st_size > 44:
                blob = wave.read_bytes()
                if blob[:4] == b"RIFF" and int.from_bytes(blob[4:8], "little") + 8 == len(blob):
                    info.update(wav=str(wave.relative_to(ROOT)), sha256=digest(wave), bytes=len(blob))
                    return
        raise RuntimeError("No complete bounce " + str(wave))
    except Exception:
        info["error"] = traceback.format_exc()
        u.log_warning("I02 MIX " + info["error"])


def verify_motion():
    def latch_extension(row):
        # Remove the concurrent hinge rotation before measuring the tongue's stroke.
        x, y, _, _, yaw, _ = row["leaf"]
        angle = math.radians(yaw)
        return (row["bolt"][1] - y) * math.cos(angle) - (row["bolt"][0] - x) * math.sin(angle)

    rows = [r for r in record["states"] if r["take"] == "normal"]
    frames = [r for r in record["frames"] if r["take"] == "normal"]
    assert frames and all(r["locked"] for r in frames)
    grip = [r for r in frames if r["weights"][2] > .99]
    assert grip and any(r["commits"] for r in grip)
    progress = [abs((180 - r["leaf"][4] + 180) % 360 - 180) for r in rows]
    assert all(b >= a - .05 for a, b in zip(progress, progress[1:]))
    assert max(v for v, r in zip(progress, rows) if not r["commits"]) < .05
    assert abs(progress[-1] - 98.) < .05 and abs(rows[-1]["lever"][5]) < .05
    assert max(r["commits"] for r in rows) == 1
    pivot = rows[0]["leaf"][:3]
    assert max(math.dist(pivot, r["leaf"][:3]) for r in rows) < .02
    deepest = min(grip, key=lambda r: r["lever"][5])
    bolt = latch_extension(rows[0]) - latch_extension(deepest)
    assert abs(deepest["lever"][5] + 29.) < .15 and abs(bolt - 2.4) < .05, (deepest, bolt)
    assert abs(latch_extension(rows[-1]) - latch_extension(rows[0])) < .05
    forward = frames[0]["position"][0] - rows[-1]["position"][0]
    assert abs(forward - 9.) < .05
    record["motion"] = dict(visible=len(frames), grip=len(grip), peak_roll=deepest["lever"][5],
                            bolt_travel=bolt, arc=progress[-1], pivot=pivot,
                            alignment=math.dist(rows[0]["position"], frames[0]["position"]), forward=forward)


def play():
    global take
    assert not editor.get_game_world()
    assert editor.get_editor_world().get_path_name().split(".")[0] == LEVEL
    record["map"] = digest(DISK)
    u.SystemLibrary.execute_console_command(editor.get_editor_world(), "Editor.AsyncAssetCompilationFinishAll")
    levels.editor_request_begin_play()
    yield from connect()
    check("first view", status="ready", phase="idle", commits=0, locked=False, visible=False)
    yield from shot("Approach")
    yield from place(home + u.Vector(135, 0, 0))
    yield from aim(grip)
    yield from press("E")
    check("distance rejected", status="outofrange", phase="idle", commits=0, locked=False)
    yield from place(home)
    yield from aim(grip, 90)
    yield from press("E")
    check("facing rejected", status="notfacing", phase="idle", commits=0, locked=False)
    yield from aim(grip)
    yield from blocker()
    pc.set_control_rotation(u.Rotator(yaw=180, pitch=-9))
    yield from wait(.25)
    yield from press("W", .85, .28)
    stop = check("closed door blocks capsule", phase="idle", commits=0, locked=False)
    assert origin.x + 20 < stop["position"][0] < home.x - 25, stop

    yield from place(home)
    yield from aim(grip)
    check("cancel ready", status="ready")
    take = "cancel"
    yield from press("E", after=.05)
    yield from until(lambda: phase() == "reach" and clock() > .87)
    check("cancel during turn", locked=True, commits=0, visible=True)
    yield from press("Q", after=.05)
    yield from until(lambda: phase() == "idle")
    yield from wait(.32)
    take = None
    closed = check("released on cancel", phase="idle", commits=0, locked=False, visible=False)
    assert abs(closed["roll"]) < .05 and abs(abs(closed["yaw"]) - 180) < .05

    # Time the mix at normal speed with no screenshot stalls. Hold E through recovery.
    yield from place(home)
    yield from aim(grip)
    check("ready again", status="ready")
    take = "normal"
    mixer = begin_audio()
    yield from wait(.45)
    record["audio"]["input"] = now()
    cmd("Input.+key E")
    yield from until(lambda: phase() == "open", 7)
    yield from wait(.8)
    take = None
    yield from end_audio(mixer)
    check("held through opening", phase="open", commits=1, locked=False, visible=False)
    verify_motion()
    cmd("Input.-key E")
    yield from wait(.25)
    yield from press("E")
    check("opened only once", phase="open", commits=1, locked=False)
    pc.set_control_rotation(u.Rotator(yaw=180., pitch=-4.))
    yield from wait(.26)
    cmd("Input.+key W")
    yield from until(lambda: pawn.get_actor_location().x < origin.x - 110, 2.5)
    cmd("Input.-key W")
    yield from wait(.25)
    passed = check("walked through", phase="open", commits=1, locked=False)
    assert passed["position"][0] < origin.x - 100
    yield from shot("Through")
    for sign in (-1, 1):
        yield from place(u.Vector(origin.x - 417, origin.y, home.z))
        pc.set_control_rotation(u.Rotator(yaw=sign * 90.0))
        yield from wait(.2)
        yield from press("W", .8, .2)
        bench = check("bench collision " + str(sign), phase="open", commits=1, locked=False)
        assert 40 < sign * (bench["position"][1] - origin.y) < 105, bench
    yield from restart()

    # Slow-motion visual pass for contact, re-entry and a late Q after the commit.
    cmd("slomo .32")
    yield from wait(.10)
    take = "detail"
    yield from press("E", .06, .02)
    yield from press("E", .06, .02)
    check("second press during alignment", locked=True, commits=0)
    for sec, name in [(.42, "Reach"), (.808, "Grip"), (1.105, "Turn"), (1.35, "Push")]:
        yield from until(lambda: clock() >= sec)
        yield from shot(name)
    check("contact committed", commits=1, locked=True, visible=True)
    yield from press("Q", .05, .02)
    yield from press("E", .05, .02)
    yield from until(lambda: clock() >= 1.79)
    yield from shot("Withdraw")
    yield from until(lambda: phase() == "open")
    take = None
    cmd("slomo 1")
    yield from wait(.3)
    check("late cancel and repeated E", phase="open", commits=1, locked=False, visible=False)
    yield from shot("Open")
    assert digest(DISK) == record["map"]
    levels.editor_request_end_play()
    while editor.get_game_world():
        yield
    record["complete"] = True


def hand_review():
    global take
    assert not editor.get_game_world()
    assert editor.get_editor_world().get_path_name().split(".")[0] == LEVEL
    record["map"] = digest(DISK)
    u.SystemLibrary.execute_console_command(editor.get_editor_world(), "Editor.AsyncAssetCompilationFinishAll")
    levels.editor_request_begin_play()
    yield from connect()
    check("hand stowed", status="ready", phase="idle", commits=0, locked=False, visible=False)
    package = "/Game/BenRenZaiChang/CedarHollow/Interaction/I02Hand/"
    asset = hand.get_skeletal_mesh_asset()
    record["material"] = hand.get_material(0).get_path_name()
    record["morphs"] = sorted(map(str, asset.get_all_morph_target_names()))
    assert record["hand_asset"] == package + "SK_FP10_Mercer.SK_FP10_Mercer"
    assert record["material"] == package + "M_FP10_Mercer.M_FP10_Mercer"
    assert record["morphs"] == ["Hook", "Phone", "Relax"]
    yield from wait(.55)
    take = "cancel"
    yield from press("E", after=.04)
    yield from until(lambda: phase() == "reach" and clock() > .83)
    check("turn before cancel", locked=True, commits=0, visible=True)
    yield from press("Q", after=.04)
    yield from until(lambda: phase() == "idle")
    yield from wait(.32)
    take = None
    check("stowed after cancel", phase="idle", commits=0, locked=False, visible=False)

    take = "normal"
    yield from press("E", after=.05)
    yield from until(lambda: clock() >= .92)
    check("full grip", locked=True, visible=True)
    assert hand.get_morph_target("Phone") > .999
    yield from until(lambda: phase() == "open")
    take = None
    check("released", phase="open", commits=1, locked=False, visible=False)
    yield from restart()
    cmd("slomo .27")
    yield from wait(.18)
    take = "detail"
    yield from press("E", .06, .02)
    record["palm"] = {}
    for sec, name in [(.225, "Offer"), (.36, "Reach"), (.605, "Hook"), (.845, "Grip"), (1.105, "Turn"),
                      (1.35, "Push"), (1.665, "Release"), (1.79, "Withdraw"), (1.92, "OpenPalm")]:
        yield from until(lambda: clock() >= sec)
        assert hand.is_visible()
        # Local +Z is dorsal. Measure from the eye to a point inside the palm.
        to_palm = hand.get_world_location() + hand.get_forward_vector()*6 - camera.get_camera_location()
        direction = xyz(to_palm)
        facing = sum(a*b for a,b in zip(xyz(hand.get_up_vector()),direction))/math.hypot(*direction)
        record["palm"][name] = dict(facing=round(facing,4), relaxed=hand.get_morph_target("Relax"))
        yield from shot(name)
    assert record["palm"]["Offer"]["facing"] > .25
    assert record["palm"]["Grip"]["facing"] < 0
    assert record["palm"]["OpenPalm"]["facing"] > .72
    assert record["palm"]["OpenPalm"]["relaxed"] > .6
    yield from until(lambda: phase() == "open")
    take = None
    cmd("slomo 1")
    yield from wait(.30)
    check("stowed after visual pass", phase="open", commits=1, locked=False, visible=False)
    assert digest(DISK) == record["map"]
    levels.editor_request_end_play()
    while editor.get_game_world():
        yield
    record["complete"] = True


def tick(_):
    try:
        if time.monotonic() - start > 260:
            raise TimeoutError("Door test exceeded its time limit")
        capture()
        next(flow)
        return
    except StopIteration:
        u.log("I02 PLAY_OK " + str(len(record["checks"])))
    except Exception:
        record["error"] = traceback.format_exc()
        u.log_error("I02 FAILED " + record["error"])
        if editor.get_game_world():
            levels.editor_request_end_play()
    u.unregister_slate_post_tick_callback(handle)
    save()
    u.EditorPythonScripting.set_keep_python_script_alive(False)


u.log("I02 output " + str(OUT))
flow = hand_review() if HAND_REVIEW else play()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(tick)
