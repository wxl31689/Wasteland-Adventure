"""Real rendered PIE walk. Drive the spawned character through movement input and the same actions as the keyboard."""
import unreal as u
import json, time, math, traceback
from pathlib import Path
folder=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'Verification'/'RainNight'
folder=folder/'Records'
folder.mkdir(exist_ok=True,parents=True)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
scene=editor.get_editor_world().get_name().split('Lvl_')[-1]
assert scene=='RainNight',scene
routes=[
    [(-6810,0)],
    [(-6750,2100)],
    [(480,0),(800,-270),(1110,-520),(1200,-789),(1400,-876)],
    [(1400,-1250),(1960,-1250),(2458,-1250),(2460,-1617),(2460,-1730)],
    [(8500,-122),(8845,-122),(9010,0),(9200,0),(9635,0)],
    [(10060,2580)],
    [(3890,-843),(4379,-914)],
    [(3300,-100),(2760,-100),(2020,182),(1475,418)],
    [(8160,-2640),(9260,-2640),(9500,-2400),(9675,-2400)],
    [(5476,916),(5480,1144)],
    [(2400,-1767)],
    [(5240,-80),(5700,-80),(5730,-360),(6080,-360),(6080,-810),(6060,-947)],
    [(5890,-1167)],
    [(-6810,0)],[],[]]
focus=[(-6660,0),(-6600,2100),(1400,-944),(2610,-1767),(9780,0),(10142,2720),
       (4470,-1034),(1590,517),(9820,-2400),(5517,1255),(2400,-1922),(6121,-1089),
       (5820,-1317),(-6660,0),(2400,-1922)]
shots=['Home','Police','Gate','Tray','Transfer','Seventh','Records','Courtyard',
       'Relay','Waiting','Table','Upstairs','Bed','Birthday','Dawn']
answers=[3,1,2]
state=dict(started=time.time(),index=0,beat=-1,visited=[],shots=[],trail=[],endings=[],since=0,phase='walk')
def end(err=None):
    u.unregister_slate_post_tick_callback(handle)
    result=dict(scene=scene,error=err,**state)
    (folder/(scene+'.json')).write_text(json.dumps(result,indent=2))
    (u.log_error if err else u.log)('NIGHT PIE '+str(err or state['endings']))
    if levels.is_in_play_in_editor():
        levels.editor_request_end_play()
    u.EditorPythonScripting.set_keep_python_script_alive(False)

def tick(dt):
    try:
        if time.time()-state['started']>900:
            raise RuntimeError('PIE timeout')
        game=editor.get_game_world()
        if not game:
            return
        pc=u.GameplayStatics.get_player_controller(game,0)
        pawn=u.GameplayStatics.get_player_pawn(game,0) if pc else None
        if not pawn:
            return
        if u.GameplayStatics.is_game_paused(game):
            u.GameplayStatics.set_game_paused(game,False)
        t=u.GameplayStatics.get_time_seconds(game)
        if t<.3:
            u.GameplayStatics.set_game_paused(game,False)
            return
        def prop(k):
            return pawn.get_editor_property(k)
        beat=prop('beat')
        p=pawn.get_actor_location()
        if beat!=state['beat']:
            assert (state['beat']+1)%16==beat,(state['beat'],beat)
            state.update(beat=beat,index=0,since=t,phase='walk',entered=t)
            state['trail'].append(beat)
            u.log('NightCheck '+str(beat)+' '+str(p))
            assert pc.get_view_target()==pawn
            if beat in (0,5,13,15):
                for tag,visible in [('Birthday',beat==13 or (beat==15 and prop('ending')==1)),('Borrowed',beat==5)]:
                    tagged=u.GameplayStatics.get_all_actors_with_tag(game,u.Name(tag))
                    assert tagged and all(a.get_editor_property('hidden')!=visible for a in tagged),tag
            if beat==0:
                pawn.read_or_answer(0)  # too far away
                assert not prop('compared_records') and prop('evidence_page')==0
                pawn.toggle_lamp()
                pawn.toggle_lamp()
        elapsed=t-state['since']
        if elapsed>22 or p.z<-6510:
            raise RuntimeError('Route '+str((beat,state['index'],state['phase']))+' stopped at '+str(p))
        first=not state['endings']
        if t-state['entered']<(.96 if first else .15):
            return
        if state['phase']=='wait':
            return
        def snap(label):
            path=folder/(label+'.png')
            u.SystemLibrary.execute_console_command(game,'HighResShot 1600x900 filename='+path.as_posix(),pc)
            state['shots'].append(path.name)
        if first and beat in (2,4,5,7,8,11) and shots[beat]+'Entry.png' not in state['shots']:
            snap(shots[beat]+'Entry')
            return
        j=state['index']
        if j<len(routes[beat]):
            x,y=routes[beat][j]
            dx,dy=x-p.x,y-p.y
            D=math.hypot(dx,dy)
            if D<13:
                state['visited'].append([beat]+[round(v,1) for v in (p.x,p.y,p.z)])
                state.update(index=j+1,since=t)
                return
            if D>72:
                pc.set_control_rotation(u.Rotator(yaw=math.degrees(math.atan2(dy,dx)),pitch=-8))
            pawn.add_movement_input(u.Vector(dx/D,dy/D,0),min(1,max(.07,D/61)),False)
            return
        if beat==15:
            if elapsed<1.6:
                return
            if state['phase']=='walk':
                snap('Ending'+str(prop('ending')))
                state.update(phase='shot',since=t)
                return
            assert abs(p.z+5909)<12 and abs(p.y-{3:4079,1:0,2:6090}[prop('ending')])<12,p
        x,y=focus[min(beat,14)]
        if beat<15:
            pc.set_control_rotation(u.Rotator(yaw=math.degrees(math.atan2(y-p.y,x-p.x)),pitch=-21 if beat!=2 else -3))
        if elapsed<(.77 if first else .27):
            return
        if first and state['phase']=='walk':
            snap(shots[beat])
            state.update(phase='shot',since=t)
            return
        if beat in (6,11):
            if state['phase']!='reading':
                pawn.read_or_answer(3)
                assert prop('evidence_page')==0
                pawn.read_or_answer(0)
                assert prop('evidence_page')==(1 if beat==6 else 4)
                state.update(phase='reading',since=t)
                if first:
                    path=folder/('Handwritten.png' if beat==6 else 'DriverLog.png')
                    u.SystemLibrary.execute_console_command(game,'Shot ShowUI filename='+path.as_posix(),pc)
                return
            if beat==6:
                pawn.close_evidence()
                assert prop('evidence_page')==0 and prop('beat')==6
                pawn.read_or_answer(0)
                for key,page in [(0,1),(2,2),(1,1),(2,2),(0,3),(1,5),(1,1),(2,2),(0,3),(2,6)]:
                    pawn.read_or_answer(key)
                    assert prop('evidence_page')==page,(key,page)
                pawn.close_evidence()
                pawn.read_or_answer(0)
                assert prop('evidence_page')==6
            assert prop('compared_records')
        if beat==5:
            assert all(a.get_editor_property('hidden') for a in u.GameplayStatics.get_all_actors_with_tag(game,u.Name('Borrowed')))
            assert prop('echoes')==1
        if beat==11:
            assert 438<p.z<475,p
        answer=answers[len(state['endings'])]
        state.update(phase='wait',since=t)
        if beat==14:
            return
        if beat==15:
            assert prop('ending')==answer and prop('echoes')==1
            state['endings'].append(answer)
            if len(state['endings'])==len(answers):
                assert state['trail']==list(range(16))*len(answers)
                assert all((folder/s).is_file() and (folder/s).stat().st_mtime>=state['started'] for s in state['shots'])
                end()
            else:
                u.GameplayStatics.set_global_time_dilation(game,2.)
                pawn.reset_story()
        else:
            pawn.read_or_answer(answer if beat==12 else 0)
    except Exception:
        end(traceback.format_exc())

u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
levels.editor_request_begin_play()
