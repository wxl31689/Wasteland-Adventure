"""Run on L_Asylum_Arrival_01 via -ExecutePythonScript, D3D12 PIE. No map edits."""
import json
import math
import time
import traceback
from pathlib import Path

import unreal as u

editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels = u.get_editor_subsystem(u.LevelEditorSubsystem)
assert editor.get_editor_world().get_name() == 'L_Asylum_Arrival_01'
assert not editor.get_game_world()
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())) / 'Verification' / 'CH01_Investigation' / time.strftime('%Y%m%d-%H%M%S')
out.mkdir(parents=True)
result = dict(checks=[], shots=[], path=[])
start = time.monotonic()


def command(text):
    u.SystemLibrary.execute_console_command(game, text, pc)


def wait(seconds):
    end = now + seconds
    while now < end:
        yield


def key(name, hold=.11):
    command('Input.+key ' + name)
    yield from wait(hold)
    command('Input.-key ' + name)
    yield from wait(.28)


def look(yaw, pitch):
    pc.set_control_rotation(u.Rotator(yaw=yaw, pitch=pitch))
    yield from wait(.82)


def walk(x, y):
    until = now + 25.
    while True:
        p = pawn.get_actor_location()
        dx, dy = x - p.x, y - p.y
        distance = math.hypot(dx, dy)
        if distance < 16:
            result['path'].append([round(v, 1) for v in (p.x, p.y, p.z)])
            yield from wait(.18)
            return
        assert now < until and p.z > 0, (x, y, p)
        if distance > 70:
            pc.set_control_rotation(u.Rotator(yaw=math.degrees(math.atan2(dy, dx)), pitch=-8))
        pawn.add_movement_input(u.Vector(dx/distance, dy/distance, 0), min(1., max(.09, distance/118)), False)
        yield


def shot(name):
    filename = out / (name + '.png')
    yield from wait(.26)
    command('Shot ShowUI -nosuffix filename=' + filename.as_posix())
    yield from wait(.6)
    result['shots'].append(dict(file=filename.name, captured=filename.is_file()))


def clue_name(clue):
    return clue.name.replace('_', '').lower()


def check(label, stage, notes, journal=False, west=False, focus=None):
    prop = mode.get_editor_property
    state = dict(label=label, time=round(now, 2), stage=prop('stage'),
                 notes=[clue_name(v) for v in prop('observations')],
                 open=prop('journal_open'), west=prop('west_deduced'),
                 focus=clue_name(prop('focused_print')), light=lamp.is_visible(),
                 position=str(pawn.get_actor_location()))
    result['checks'].append(state)
    u.log('INVESTIGATION ' + str(state))
    assert state['stage'] == stage and state['notes'] == notes.split(), state
    assert state['open'] == journal and state['west'] == west, state
    if focus is not None:
        assert state['focus'] == focus, state


def travel_to_turn():
    for x, y in [(-95,-3260), (-200,-1800), (-365,-1270)]:
        yield from walk(x, y)


def travel_to_clinic():
    for x, y in [(-634,-721), (-1120,-202), (-2260,0), (-2930,0)]:
        yield from walk(x, y)


def travel_to_door():
    yield from walk(-3880, 0)
    yield from walk(-4360, 13)
    yield from look(-90, 0)


def bearing(notes):
    command('Input.+key Three')
    yield from wait(.23)
    check('no answer outside journal', 1, notes)
    command('Input.+key J')
    yield from wait(.48)
    check('opening page with key held', 1, notes, True)
    # UE 5.9 RemoveForcedInput flushes ALL pressed keys. Release both
    # injected keys in one tick so Three is not injected as a new press.
    command('Input.-key Three')
    command('Input.-key J')
    yield from wait(.25)
    check('released without a new choice', 1, notes, True)
    yield from shot('03_Direction')
    for choice in ('One', 'Two'):
        yield from key(choice, .48)
        check('retry ' + choice, 1, notes, True)
    yield from key('Three', .42)
    check('west chosen', 1, notes, True, True)
    yield from shot('04_West')
    yield from key('J')
    yield from key('J')
    check('read deduction again', 1, notes, True, True)
    yield from key('J')
    check('back to exploration', 1, notes, west=True)


def direction_checks():
    yield from walk(0, -5660)
    yield from travel_to_turn()
    yield from key('F')
    command('Input.+key V')
    yield
    command('Input.-key V')
    yield from look(113, -35)
    assert not pawn.mesh.get_editor_property('owner_no_see')
    check('third-person beam', 1, '', focus='courtyardturn')
    yield from shot('ThirdPerson')
    yield from key('E')
    check('turn without earlier clues', 1, 'courtyardturn')
    yield from bearing('courtyardturn')
    yield from walk(-634, -721)
    check('can walk after reading', 1, 'courtyardturn', west=True)


def play():
    command('t.MaxFPS 45')
    result.update(map=game.get_name(), mode=mode.get_class().get_name(), player=pawn.get_class().get_name())
    assert result['mode'] == 'WAArrivalMode' and 'L_Asylum_Arrival_01' in result['map']
    # Verify the real authored footprint batches are present in this world.
    meshes = {'SM_Arrival_Print_Ink_Detail', 'SM_GateArt_Soles_Ink_Detail'}
    result['tracks'] = {}
    for actor in u.GameplayStatics.get_all_actors_of_class(game, u.StaticMeshActor):
        component = actor.static_mesh_component
        mesh = component.static_mesh
        if mesh and mesh.get_name() in meshes and component.is_visible():
            result['tracks'][mesh.get_name()] = str(actor.get_actor_location())
    assert set(result['tracks']) == meshes, result['tracks']
    check('start', 0, '')
    if '-DirectionChecks' in u.SystemLibrary.get_command_line():
        yield from direction_checks()
        return
    yield from key('J', .55)
    check('one toggle on hold', 0, '', True)
    yield from key('Three')
    check('no early answer', 0, '', True)
    yield from key('J')
    yield from walk(0, -6390)
    yield from key('E')
    check('seal', 1, 'seal')
    yield from walk(-45, -5500)
    yield from look(93, -35)
    yield from key('E')
    check('unlit', 1, 'seal', focus='none')
    yield from look(0, -20)
    yield from key('F')
    yield from key('E')
    check('aimed aside', 1, 'seal', focus='none')
    assert lamp.is_visible()
    yield from look(93, -35)
    check('light alone does not collect', 1, 'seal', focus='wetprints')
    yield from shot('01_Inspect')
    yield from key('F')
    yield from key('E')
    check('lamp off invalidates focus', 1, 'seal', focus='none')
    yield from key('F')
    yield from wait(.55)
    yield from key('E', .48)
    yield from key('E')
    notes = 'seal wetprints'
    check('wet trail once', 1, notes)
    yield from shot('02_Trail')
    yield from key('J')
    pos = pawn.get_actor_location()
    for name in ('E', 'F', 'Three', 'W'):
        yield from key(name, .34)
    check('reading blocks play', 1, notes, True)
    assert lamp.is_visible() and (pawn.get_actor_location()-pos).length() < 3
    yield from key('J')
    yield from walk(-500, -4870)
    yield from look(0, -19)
    check('too far', 1, notes, focus='none')
    yield from walk(-74, -4870)
    yield from travel_to_turn()
    yield from look(113, -35)
    check('bend found', 1, notes, focus='courtyardturn')
    yield from key('E')
    notes += ' courtyardturn'
    check('bend read', 1, notes)
    yield from bearing(notes)
    yield from travel_to_clinic()
    yield from look(180, -35)
    check('clinic found', 2, notes, west=True, focus='clinictrail')
    yield from key('E')
    notes += ' clinictrail'
    check('inspect without calling', 2, notes, west=True)
    yield from shot('05_Clinic')
    yield from travel_to_door()
    door, = u.GameplayStatics.get_all_actors_with_tag(game, 'TreatmentDoor')
    closed = door.get_actor_location().x
    yield from key('E')
    yield from key('J')
    check('dialogue protected', 3, notes, west=True)
    yield from wait(6.2)
    notes += ' doorreply'
    check('answer and entry', 4, notes, west=True)
    result['door_cm'] = door.get_actor_location().x - closed
    assert abs(result['door_cm']-204.) < 1
    yield from walk(-4360, -406)
    yield from look(-109, -17)
    yield from key('J')
    yield from key('E')
    check('read without tray action', 4, notes, True, True)
    yield from shot('06_Journal')
    yield from key('J')
    yield from key('E')
    yield from key('J')
    check('fall protected', 5, notes, west=True)
    yield from wait(4.)
    yield from key('J')
    yield from key('E')
    check('end review', 6, notes, True, True)
    yield from shot('07_Review')
    yield from key('J')
    command('Input.+key E')
    for _ in range(600):
        yield
        if mode.get_editor_property('stage') == 0:
            break
    command('Input.-key E')
    check('restart clears journal', 0, '')
    assert not lamp.is_visible()
    # No seal, torch, examination or deduction. Traverse with movement inputs again.
    yield from walk(0, -5660)
    yield from travel_to_turn()
    yield from travel_to_clinic()
    yield from travel_to_door()
    check('skipping allowed', 2, '')
    yield from key('E')
    yield from wait(6.6)
    check('unblocked door', 4, 'doorreply')
    yield from walk(-4360, -406)
    yield from look(-109, -17)
    yield from key('E')
    yield from wait(4.1)
    check('same ending', 6, 'doorreply')


def finish(error=None):
    u.unregister_slate_post_tick_callback(handle)
    result['error'] = error
    (out/'Investigation.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    (u.log_error if error else u.log)('INVESTIGATION RESULT ' + (error or 'PASS') + ' ' + str(out))
    levels.editor_request_end_play()
    u.EditorPythonScripting.set_keep_python_script_alive(False)


def tick(dt):
    global game, pc, pawn, mode, now, lamp
    try:
        if time.monotonic() - start > 540:
            raise TimeoutError('Investigation PIE')
        game = editor.get_game_world()
        if not game:
            return
        pawn = u.GameplayStatics.get_player_pawn(game, 0)
        pc = u.GameplayStatics.get_player_controller(game, 0)
        mode = u.GameplayStatics.get_game_mode(game)
        if not pawn or not pc or not mode:
            return
        now = u.GameplayStatics.get_time_seconds(game)
        if now < .7:
            return
        lamp = pawn.get_component_by_class(u.SpotLightComponent)
        next(actions)
    except StopIteration:
        finish()
    except Exception:
        finish(traceback.format_exc())


actions = play()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(tick)
levels.editor_request_begin_play()
