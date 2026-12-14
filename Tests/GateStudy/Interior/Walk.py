"""Rendered PIE checks. Run on freshly loaded maps in a dedicated editor."""
import unreal as u
import json, time, math, traceback
from pathlib import Path

folder=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'Verification'/'GateStudy'/'Interior'
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
scene=editor.get_editor_world().get_name().split('Lvl_')[-1]
assert scene in ('WardReview','RongpuRain'),scene
shots=['Clinic','Threshold','Theatre','Tray','Crossing','Ward','Mess','Workshop','Stair','Files','Upper','DayRoom']
route=[[480,0],[800,-270],[1110,-520],[1200,-789],[1400,-879],[1400,-1250],[1960,-1250],[2458,-1250],[2460,-1617],[2162,-1682],[2134,-2090],[2290,-2158],[2290,-2410],[2199,-2624],[4032,-2624],[4440,-2390],[4440,-1740],[4440,-1268],[3948,-1270],[3920,-730],[3910,-93],[4610,-80],[4756,-80],[5240,-80],[5700,-80],[5720,-376],[5208,-377],[5212,-877],[5350,-1010],[5830,-1008],[5880,-810],[6075,-763],[6080,-350],[5820,-70],[5620,-80],[5290,-80],[4660,-80],[4586,-326],[5206,-339],[5206,-900],[5330,-996],[5920,-1007],[6075,-910],[6078,-380],[4630,-359],[3920,-190],[3920,1200],[4440,1220],[4450,1665],[4420,2470],[3615,2511],[2258,2531],[2255,2374],[2291,2012],[2460,1820],[2460,1150],[3250,1144],[3250,1720],[3250,1140],[2000,1130],[2000,532],[2270,151],[2833,-104],[3217,-103],[3890,-103],[3376,-100],[2930,-110],[2080,-200],[1174,-72],[488,-32],[170,8]]
pauses={(1960,-1250):('PlayerHall',0),(2460,-1617):('PlayerClinic',-90),
        (4756,-80):('PlayerSteps',0),(5212,-877):('PlayerDuty',-90),
        (5206,-900):('PlayerWard',-20),(3250,1720):('PlayerWorkshop',88)}
state=dict(started_at=time.time(),start=time.monotonic(),index=0,visited=[],shots=[],phase='wait')
def reset(phase):
    state.update(phase=phase,since=time.monotonic(),snap=False)
def end(err=None):
    u.unregister_slate_post_tick_callback(handle)
    result=dict(scene=scene,shots=state['shots'],visited=state['visited'],error=err)
    (folder/(scene+'.json')).write_text(json.dumps(result))
    (u.log_error if err else u.log)('WARD PIE '+str(result))
    if levels.is_in_play_in_editor():
        levels.editor_request_end_play()
    u.EditorPythonScripting.set_keep_python_script_alive(False)
def tick(dt):
    try:
        now=time.monotonic()
        if now-state['start']>860:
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
            pawn.set_actor_hidden_in_game(True)
            pc.set_view_target_with_blend(state['cams']['IN_'+shots[0]],0.)
            reset('frame')
            return
        elapsed=now-state['since']
        if phase=='frame':
            if elapsed>(4 if i==0 else 1.25) and not state['snap']:
                path=folder/(shots[i]+'.png')
                console('HighResShot 1672x941 filename='+path.as_posix())
                state['snap']=True
                state['shots'].append(path.name)
                state['shot_time']=now
            if state['snap'] and now-state['shot_time']>.96:
                if i+1<len(shots):
                    state['index']+=1
                    pc.set_view_target_with_blend(state['cams']['IN_'+shots[i+1]],0.)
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
                assert len(state['visited'])==len(route) and len(state['shots'])==len(shots)+1+len(pauses)
                assert all((folder/s).is_file() and (folder/s).stat().st_mtime>=state['started_at'] for s in state['shots'])
                zmax=max(v[2] for v in state['visited'])
                assert 437<zmax<500 and 85<p.z<110, 'wrong floor'
                end()
            return
        if phase=='watch':
            if elapsed>1.1 and not state['snap']:
                path=folder/(state['point']+'.png')
                console('HighResShot 1672x941 filename='+path.as_posix())
                state['shots'].append(path.name)
                state['snap']=True
            if elapsed>2.3:
                reset('walk')
            return
        x,y=route[i]
        dx,dy=x-p.x,y-p.y
        D=math.hypot(dx,dy)
        if u.GameplayStatics.is_game_paused(game):
            u.GameplayStatics.set_game_paused(game,False)
        if p.z < -60 or elapsed>12:
            raise RuntimeError('Route '+str(i)+' stopped at '+str(p))
        if D<8:
            state['visited'].append([round(v,1) for v in (p.x,p.y,p.z)])
            state['index']+=1
            if i+1==len(route):
                console('HighResShot 1280x720 filename='+(folder/(scene+'_Walk.png')).as_posix())
                state['shots'].append(scene+'_Walk.png')
                reset('done')
            elif (x,y) in pauses:
                state['point'],yaw=pauses[x,y]
                pc.set_control_rotation(u.Rotator(yaw=yaw,pitch=-9))
                reset('watch')
            else:
                reset('walk')
            return
        if D>75:
            pc.set_control_rotation(u.Rotator(yaw=math.degrees(math.atan2(dy,dx)),pitch=-11))
        pawn.add_movement_input(u.Vector(dx/D,dy/D,0),min(1,max(.065,D/117)),False)
    except Exception:
        end(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
levels.editor_request_begin_play()
