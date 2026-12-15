"""Run via -ExecutePythonScript with the arrival map open, a real RHI and no other PIE session."""
import json, math, time, traceback
from pathlib import Path
import unreal as u

out=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'Verification'/'Arrival'/time.strftime('%Y%m%d-%H%M%S')
out.mkdir(parents=True)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert editor.get_editor_world().get_name()=='L_Asylum_Arrival_01'
result=dict(path=[],shots=[],stages=[])
start=time.monotonic()

def command(s):
    u.SystemLibrary.execute_console_command(game,s,pc)

def pause(seconds):
    end=now+seconds
    while now<end:
        yield

def press(key):
    yield from pause(.35)
    u.log('ARRIVAL down '+key+' at '+str(now))
    command('Input.+key '+key)
    for i in range(12):yield
    command('Input.-key '+key)
    yield from pause(.4)
    u.log('ARRIVAL up '+key+' at '+str(now))

def photo(label,yaw,pitch):
    pc.set_control_rotation(u.Rotator(yaw=yaw,pitch=pitch))
    yield from pause(.81)
    command('HighResShot 1600x900 filename='+(out/(label+'.png')).as_posix())
    result['shots'].append(label)
    yield from pause(.44)

def walk(x,y):
    end=now+19
    while True:
        p=pawn.get_actor_location()
        dx,dy=x-p.x,y-p.y
        distance=math.hypot(dx,dy)
        if distance<15:
            result['path'].append([round(v,1) for v in (p.x,p.y,p.z)])
            return
        if now>end or p.z<0:raise RuntimeError(str((x,y,p)))
        if distance>69:pc.set_control_rotation(u.Rotator(yaw=math.degrees(math.atan2(dy,dx)),pitch=-9))
        pawn.add_movement_input(u.Vector(dx/distance,dy/distance,0),min(1,max(.09,distance/118)),False)
        yield

def stage(n):
    actual=mode.get_editor_property('stage')
    assert actual==n,(actual,n,pawn.get_actor_location())
    result['stages'].append(n)

def play():
    command('t.MaxFPS 45')
    result['pawn']=pawn.get_class().get_name()
    result['mode']=mode.get_class().get_name()
    assert result['mode']=='WAArrivalMode'
    trays=u.GameplayStatics.get_all_actors_with_tag(game,'ArrivalTray')
    assert len(trays)==1
    tray=trays[0]
    result['rest']=str(tray.get_actor_location())
    stage(0)
    yield from photo('01Gate',90,9)
    yield from walk(0,-6390)
    yield from press('E')
    stage(1)
    yield from walk(0,-5660)
    yield from photo('02Approach',90,1)
    yield from walk(-95,-3260)
    yield from walk(-200,-1800)
    yield from photo('03Court',89,11)
    yield from photo('04Tracks',119,-24)
    yield from photo('04Banyan',94,0)
    yield from walk(-634,-721)
    yield from walk(-1120,-202)
    yield from photo('05Clinic',174,2)
    yield from walk(-2260,0)
    yield from walk(-2930,0)
    stage(2)
    yield from photo('06West',180,-3)
    yield from press('E')
    stage(2)
    yield from walk(-3880,0)
    yield from photo('07Door',-153,-6)
    yield from walk(-4360,-101)
    yield from press('E')
    stage(3)
    yield from pause(4.6)
    stage(4)
    yield from walk(-4360,-406)
    yield from photo('08Room',-121,-14)
    light=pawn.get_component_by_class(u.SpotLightComponent)
    assert light and not light.is_visible()
    yield from press('F')
    assert light.is_visible()
    yield from press('F')
    assert not light.is_visible()
    yield from press('F')
    assert light.is_visible()
    yield from photo('09Tray',-109,-17)
    yield from press('E')
    stage(5)
    yield from pause(.48)
    command('HighResShot 1600x900 filename='+(out/'10Fall.png').as_posix())
    result['shots'].append('10Fall')
    yield from pause(.62)
    result['floor']=str(tray.get_actor_location())
    assert tray.get_actor_location().z<8 and not light.is_visible()
    yield from pause(2.5)
    stage(6)
    command('Input.+key E')
    for i in range(400):
        yield
        if mode.get_editor_property('stage')==0 and now>.45:break
    command('Input.-key E')
    stage(0)
    assert abs(pawn.get_actor_location().y+6840)<50
    yield from walk(0,-5900)
    stage(1)
    assert all((out/(name+'.png')).is_file() for name in result['shots'])

def finish(error=None):
    u.unregister_slate_post_tick_callback(handle)
    result['error']=error
    (out/'Walk.json').write_text(json.dumps(result,indent=2))
    (u.log_error if error else u.log)('ARRIVAL RESULT '+str(result))
    levels.editor_request_end_play()
    u.EditorPythonScripting.set_keep_python_script_alive(False)

def tick(dt):
    global game,pc,pawn,mode,now
    try:
        if time.monotonic()-start>330:raise TimeoutError()
        game=editor.get_game_world()
        if not game:return
        pawn=u.GameplayStatics.get_player_pawn(game,0)
        pc=u.GameplayStatics.get_player_controller(game,0)
        mode=u.GameplayStatics.get_game_mode(game)
        if not pawn or not pc or not mode:return
        now=u.GameplayStatics.get_time_seconds(game)
        if now<.7:return
        next(actions)
    except StopIteration:finish()
    except Exception:finish(traceback.format_exc())

actions=play()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
levels.editor_request_begin_play()