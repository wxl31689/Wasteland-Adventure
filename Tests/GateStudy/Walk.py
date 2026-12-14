"""Rendered PIE checks. Run on freshly loaded maps in a dedicated editor."""
import unreal as u
import json, time, math, traceback
from pathlib import Path

folder=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'Verification'/'GateStudy'
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
scene=editor.get_editor_world().get_name().split('Lvl_')[-1]
assert scene=='RongpuRain',scene
shots=['PlayerDefault','PlayerDetail','Front','Footing','Back','Bench','Porch']
route=[(485,12),(790,0),(1070,-209),(1423,36),(1880,41),(2180,-350),(2300,-737),(2560,-788),(2700,-438),(3093,-110),(3253,-103)]
state=dict(started_at=time.time(),start=time.monotonic(),index=0,visited=[],shots=[],phase='wait')
def reset(phase):
    state.update(phase=phase,since=time.monotonic(),snap=False)
def end(err=None):
    u.unregister_slate_post_tick_callback(handle)
    result=dict(scene=scene,shots=state['shots'],visited=state['visited'],error=err)
    (folder/(scene+'.json')).write_text(json.dumps(result))
    (u.log_error if err else u.log)('GATESTUDY PIE '+str(result))
    if levels.is_in_play_in_editor():
        levels.editor_request_end_play()
    u.EditorPythonScripting.set_keep_python_script_alive(False)
def tick(dt):
    try:
        now=time.monotonic()
        if now-state['start']>300:
            raise RuntimeError('PIE timeout')
        game=editor.get_game_world()
        if not game:
            return
        pc=u.GameplayStatics.get_player_controller(game,0)
        pawn=u.GameplayStatics.get_player_pawn(game,0) if pc else None
        if not pawn:
            return
        phase=state['phase']
        i=state['index']
        def console(cmd):
            u.SystemLibrary.execute_console_command(game,cmd,pc)
        if phase=='wait':
            assert scene in game.get_name()
            if u.GameplayStatics.get_time_seconds(game)<0.5:
                u.GameplayStatics.set_game_paused(game,False)
                return
            state['cams']={a.get_actor_label():a for a in u.GameplayStatics.get_all_actors_of_class(game,u.CameraActor)}
            pc.set_control_rotation(u.Rotator(pitch=-34,yaw=19))
            reset('frame')
            return
        elapsed=now-state['since']
        if phase=='frame':
            if elapsed>(6 if i<2 else 2.5) and not state['snap']:
                path=folder/(shots[i]+'.png')
                console('HighResShot 1672x941 filename='+path.as_posix())
                state['snap']=True
                state['shots'].append(path.name)
                state['shot_time']=now
            if state['snap'] and now-state['shot_time']>1.4:
                if i+1<len(shots):
                    state['index']+=1
                    if i==0:
                        for cvar in ['sg.ShadowQuality 2','sg.PostProcessQuality 2','sg.ReflectionQuality 2',
                                     'r.SSR.Quality 3','r.AntiAliasingMethod 2','r.ScreenPercentage 100']:
                            console(cvar)
                    else:
                        pawn.set_actor_hidden_in_game(True)
                        pc.set_view_target_with_blend(state['cams']['GS_'+shots[i+1]],0.)
                    reset('frame')
                else:
                    state['index']=0
                    pawn.set_actor_hidden_in_game(False)
                    pc.set_view_target_with_blend(pawn,0.)
                    pc.set_control_rotation(u.Rotator(yaw=0,pitch=-10))
                    reset('walk')
            return
        p=pawn.get_actor_location()
        if phase=='done':
            if elapsed>2:
                assert len(state['visited'])==len(route) and len(state['shots'])==len(shots)+1
                assert all((folder/s).is_file() and (folder/s).stat().st_mtime>=state['started_at'] for s in state['shots'])
                end()
            return
        x,y=route[i]
        dx,dy=x-p.x,y-p.y
        D=math.hypot(dx,dy)
        if u.GameplayStatics.is_game_paused(game):
            u.GameplayStatics.set_game_paused(game,False)
        if p.z < -60 or elapsed>12:
            raise RuntimeError('Route '+str(i)+' stopped at '+str(p))
        if D<24:
            state['visited'].append([round(v,1) for v in (p.x,p.y,p.z)])
            state['index']+=1
            if i+1==len(route):
                console('HighResShot 1280x720 filename='+(folder/(scene+'_Walk.png')).as_posix())
                state['shots'].append(scene+'_Walk.png')
                reset('done')
            else:
                reset('walk')
            return
        pawn.add_movement_input(u.Vector(dx/D,dy/D,0),min(1,max(.14,D/90)),False)
    except Exception:
        end(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
levels.editor_request_begin_play()
