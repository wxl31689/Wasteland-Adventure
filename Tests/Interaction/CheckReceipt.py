"""D3D12 PIE. Player keys only, regular and slow-motion pickup, return and inspection."""
import hashlib
import json
import math
import time
import traceback
from pathlib import Path

import unreal as u

ROOT = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
OUT = ROOT / "Saved/Verification" / "I03" / time.strftime("PIE_%Y%m%d_%H%M%S")
OUT.mkdir(parents=True)
LEVEL = "/Game/Maps/Tests/L_I03_Receipt"
DISK = ROOT / "Content/Maps/Tests/L_I03_Receipt.umap"
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels = u.get_editor_subsystem(u.LevelEditorSubsystem)
G = u.GameplayStatics
start = time.monotonic()
record = dict(engine=u.SystemLibrary.get_engine_version(), checks=[], frames=[], screens={},
              poses=["Relax","Slide","Tuck","Paper","Cradle"],complete=False)
hand = None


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


def pose(a):
    return xyz(a.get_actor_location()) + rot(a.get_actor_rotation())


def val(key):
    return mode.get_editor_property(key)


def sample():
    focus = sensor.get_editor_property("focus")
    return dict(phase=phase(),time=clock(),world=now(),visits=val("visits"),seen=val("seen"),
                turn=round(val("turn"),5),zoom=round(val("zoom"),5),visible=hand.is_visible(),
                view=xyz(camera.get_camera_location()),
                move=pc.is_move_input_ignored(),look=pc.is_look_input_ignored(),paper=pose(slip),
                status=focus.get_editor_property("status").name.lower().replace("_",""),
                cue=str(focus.get_editor_property("prompt")))


def check(label,**expected):
    state = sample()
    record["checks"].append(dict(test=label,actual=state,expected=expected))
    u.log("I03 "+label+" "+str(state))
    save()
    for k,v in expected.items():
        assert state[k]==v,(label,k,v,state)
    for key in ("move","look"):
        assert state[key]==(state["phase"]!="idle"),state
    if state["phase"]=="idle":
        assert not state["visible"] and math.dist(state['view'],record['home_view'])<.5
        assert math.dist(state["paper"],record["rest"])<.01,state
    if state["phase"]=="reading":
        assert state["visible"] and math.dist(state['view'],xyz(close.get_actor_location()))<.3
        assert hand.get_morph_target("Cradle" if state["turn"] else "Paper")>.999
        to_palm = hand.get_world_location()+hand.get_forward_vector()*6-camera.get_camera_location()
        direction = xyz(to_palm)
        facing = sum(a*b for a,b in zip(xyz(hand.get_up_vector()),direction))/math.hypot(*direction)
        state["palm_facing"] = round(facing,4)
        assert facing>.72 if state["turn"] else facing<-.72
    return state


def capture():
    if not hand or not hand.is_visible():
        return
    w = [round(hand.get_morph_target(k),7) for k in record["poses"]]
    assert abs(sum(w)-1)<.002 and min(w)>=-.0001,w
    p = transform(hand)
    a = pose(slip)
    record["frames"].append([now(),p[:3],p[3:],w,a[:3],a[3:]])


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


def shot(name):
    path = OUT / (name + ".png")
    before = sample()
    cmd(("Shot ShowUI" if name=="Table" else "Shot") + " -nosuffix filename=" + path.as_posix())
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


def connect():
    global world, pawn, pc, camera, mode, sensor, hand, slip, close
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        yield
        world = editor.get_game_world()
        if not world or world.get_name() != LEVEL.split("/")[-1] or now() < .6:
            continue
        pawn = G.get_player_character(world, 0)
        pc = G.get_player_controller(world, 0)
        if pawn and pc:
            break
    else:
        raise RuntimeError("No playable receipt lab")
    assert "UEDPIE_" in world.get_path_name(), world
    mode = G.get_game_mode(world)
    assert mode.get_class().get_name()=="WAReceiptLabMode"
    components = {c.get_class().get_name():c for c in pawn.get_components_by_class(u.ActorComponent)}
    sensor = components["WAInteractionComponent"]
    hand = components["WAInteractionHand"]
    camera = G.get_player_camera_manager(world,0)
    slip,close = tagged("PR03_Slip"),tagged("PR03_CloseUp")
    actors = G.get_all_actors_of_class(world,u.StaticMeshActor)
    record["props"] = {}
    for key in ("CoffeeCup","EighthCandle","CandleBox"):
        found = [a for a in actors if a.get_actor_label().endswith("_"+key)]
        assert len(found)==1,(key,len(found))
        record["props"][key] = pose(found[0])
    record["hand_asset"] = hand.get_skeletal_mesh_asset().get_path_name()
    record["hand_material"] = hand.get_material(0).get_path_name()
    sm = slip.get_component_by_class(u.StaticMeshComponent)
    record["slip"] = sm.get_editor_property("static_mesh").get_path_name()
    record["slip_material"] = sm.get_material(0).get_path_name()
    assert record["hand_asset"].endswith(".SK_I03_PaperHand")
    assert record["hand_material"].endswith(".M_FP10_Mercer")
    assert record["slip"].endswith(".SM_I03_Receipt") and record["slip_material"].endswith(".MI_I03_Receipt")
    record["rest"] = pose(slip)
    assert math.dist(record["rest"],[-6691,-8,-5922,0,-99,0])<.05
    cmd("t.MaxFPS 45")
    yield from wait(.65)
    record["home_view"] = xyz(camera.get_camera_location())
    record["look"] = rot(camera.get_camera_rotation())
    record["start"] = xyz(pawn.get_actor_location())


def play():
    global hand
    assert not editor.get_game_world()
    assert editor.get_editor_world().get_path_name().split(".")[0]==LEVEL
    record["map"] = digest(DISK)
    u.SystemLibrary.execute_console_command(editor.get_editor_world(),"Editor.AsyncAssetCompilationFinishAll")
    levels.editor_request_begin_play()
    yield from connect()
    check("at table",phase="idle",status="ready",seen=0,visits=0)
    yield from shot("Table")
    initial = pc.get_control_rotation()
    pc.set_control_rotation(u.Rotator(yaw=115))
    yield from wait(.23)
    yield from press("E",.07,.15)
    check("looking away",phase="idle",status="notfacing",seen=0)
    pc.set_control_rotation(initial)
    yield from wait(.3)
    yield from press("E",.09,.02)
    yield from until(lambda:phase()=="lifting" and clock()>.57)
    check("partial pickup",visible=True,seen=0,visits=0)
    yield from press("Q",.06,.01)
    yield from until(lambda:phase()=="idle")
    yield from wait(.35)
    check("cancel restored",phase="idle",status="ready",seen=0,visits=0)

    # A held E must not automatically turn the slip over.
    cmd("Input.+key E")
    yield from until(lambda:phase()=="reading")
    yield from wait(.35)
    check("held through pickup",seen=1,turn=0,visits=1,status="held")
    cmd("Input.-key E")
    yield from wait(.34)
    check("front",phase="reading",status="ready",seen=1,turn=0)
    yield from shot("Front")
    yield from press("R",.09,.39)
    check("closer",phase="reading",zoom=1,seen=1)
    yield from shot("Close")
    yield from press("E",.06,.05)
    yield from press("E",.06,.05)
    check("repeat ignored",phase="turning",seen=1,visits=1)
    yield from until(lambda:phase()=="reading")
    yield from wait(.23)
    check("reverse",phase="reading",seen=3,turn=1,zoom=1,visits=1)
    yield from shot("BackClose")
    yield from press("R",.08,.4)
    check("cupped palm",phase="reading",seen=3,turn=1,zoom=0,visits=1)
    yield from shot("Reverse")
    yield from press("E",.07,.04)
    yield from until(lambda:phase()=="reading")
    check("unfold fingers",phase="reading",seen=3,turn=0,zoom=0,visits=1)
    yield from press("R",.08,.4)
    yield from press("E",.07,.04)
    yield from until(lambda:phase()=="reading")
    check("reverse before return",phase="reading",seen=3,turn=1,zoom=1,visits=1)
    yield from press("Q",.05,.02)
    yield from until(lambda:phase()=="idle")
    yield from wait(.36)
    check("replaced",phase="idle",turn=0,zoom=0,visits=1,seen=3,status="ready")
    assert math.dist(rot(camera.get_camera_rotation()),record["look"])<.5
    cmd("slomo .36")
    yield from wait(.12)
    yield from press("E",.06,.02)
    for t,label in [(.387,"Press"),(.84,"Pinch"),(1.23,"Lift")]:
        yield from until(lambda:phase()=="lifting" and clock()>=t)
        yield from shot(label)
    yield from until(lambda:phase()=="reading")
    check("second pickup",seen=3,turn=0,visits=2)
    yield from press("E",.06,.04)
    yield from until(lambda:val("turn")>=.59)
    assert .15<hand.get_morph_target("Cradle")<.9
    yield from shot("Turn")
    yield from press("Q",.05,.03)
    yield from until(lambda:phase()=="replacing" and clock()<1.26)
    yield from shot("Return")
    cmd("slomo 1")
    yield from until(lambda:phase()=="idle")
    yield from wait(.33)
    check("return during flip",phase="idle",status="ready",turn=0,zoom=0,seen=3,visits=2)
    assert math.dist(rot(camera.get_camera_rotation()),record["look"])<.5
    hand = None
    assert digest(DISK)==record["map"]
    levels.editor_request_end_play()
    while editor.get_game_world():
        yield
    record["complete"] = True


def tick(_):
    try:
        if time.monotonic() - start > 260:
            raise TimeoutError("Receipt test exceeded its time limit")
        capture()
        next(flow)
        return
    except StopIteration:
        u.log("I03 PLAY_OK " + str(len(record["checks"])))
    except Exception:
        record["error"] = traceback.format_exc()
        u.log_error("I03 FAILED " + record["error"])
        if editor.get_game_world():
            levels.editor_request_end_play()
    u.unregister_slate_post_tick_callback(handle)
    save()
    u.EditorPythonScripting.set_keep_python_script_alive(False)


u.log("I03 output " + str(OUT))
flow = play()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(tick)
