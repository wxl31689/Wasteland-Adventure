"""Exercise first-person mouse axes and sensitivity keys in a rendered RainNight PIE session."""
import json
import math
import time
import traceback
from pathlib import Path
import unreal as u

out=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'Verification'/'RainNight'
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert editor.get_editor_world().get_name()=='Lvl_RainNight'
start=time.monotonic()
samples=[]
frame=0
initial=None

def finish(error=None):
    u.unregister_slate_post_tick_callback(handle)
    (out/'Look.json').write_text(json.dumps(dict(error=error,initial=initial,samples=samples),indent=2))
    (u.log_error if error else u.log)('NIGHT LOOK '+str(error or 'PASS'))
    levels.editor_request_end_play()
    u.EditorPythonScripting.set_keep_python_script_alive(False)

def tick(dt):
    global frame,initial,last
    try:
        if time.monotonic()-start>150: raise TimeoutError('First-person mouse test')
        game=editor.get_game_world()
        if not game:return
        pc=u.GameplayStatics.get_player_controller(game,0)
        pawn=u.GameplayStatics.get_player_pawn(game,0)
        if not pc or not pawn:return
        if u.GameplayStatics.get_time_seconds(game)<.5:
            u.GameplayStatics.set_game_paused(game,False)
            return
        def console(cmd): u.SystemLibrary.execute_console_command(game,cmd,pc)
        sensitivity=pawn.get_editor_property('look_sensitivity')
        rot=pc.get_control_rotation()
        frame+=1
        if frame==1:
            initial=sensitivity
            console('Input.+key MouseX 4')
            console('Input.+key MouseY 1')
        test_key,restore_key=('Equals','Hyphen') if initial==10 else ('Hyphen','Equals')
        if frame==14: console('Input.+key '+test_key)
        if frame==15: console('Input.-key '+test_key)
        if frame==24: console('Input.+key '+restore_key)
        if frame==25: console('Input.-key '+restore_key)
        if frame in (9,10,19,20,29,30):
            dx,dy=pc.get_input_mouse_delta()
            yaw=(rot.yaw-last.yaw+180)%360-180
            pitch=(rot.pitch-last.pitch+180)%360-180
            samples.append(dict(frame=frame,dx=dx,dy=dy,yaw=yaw,pitch=pitch,percent=sensitivity))
        if frame==31:
            console('Input.-key MouseX')
            console('Input.-key MouseY')
            assert 10<=initial<=300 and sensitivity==initial
            for s in samples:
                adjusted=20 if initial==10 else initial-10
                expected=adjusted if 19<=s['frame']<=20 else initial
                assert s['percent']==expected,s
                for axis,angle in [('dx','yaw'),('dy','pitch')]:
                    assert abs(s[axis])>.001 and math.isclose(s[angle],s[axis]*1.6*expected/100,abs_tol=.02),s
            finish()
        last=rot
    except Exception: finish(traceback.format_exc())

u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
levels.editor_request_begin_play()
