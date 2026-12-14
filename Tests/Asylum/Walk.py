"""Rendered walk of the independent level, including a real input hit on the training target."""
import json, math, statistics, time, traceback
from pathlib import Path
import unreal as u

out=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'Verification'/'Asylum'
out.mkdir(exist_ok=True,parents=True)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert editor.get_editor_world().get_name()=='L_Asylum_Blockout_01'
route=[
    (0,-5850),(0,-4460),(0,-2000),(-670,-508),(-1080,0),
    (-3100,0),(-4360,0),(-4360,-464),(-4360,0),(-2880,0),(-2880,1490),
    (-2880,2360),(0,2360),(720,2360),(720,3100),(1280,3100),(1990,3100),
    (2260,3680),(2260,4520),(0,4580),(2260,4580),(2260,3650),
    (1990,3100),(1290,3100),(710,3100),(710,3530),(-2250,3530),(-2250,4600),
    (-1280,4650),(-560,4650),(-550,4210),(0,4210),(0,4510),
    (0,4230),(580,4230),(580,4650),(2280,4650),(2300,3520),(2880,3520),
    (2880,1400),(2880,0),(3300,0),(3310,-644),(3310,0),(3020,0),(3020,600),
    (3750,600),(4560,600),(4560,-475),(3410,-475),(4560,-475),(6270,-505),
    (6270,-760),(6270,-505),(4560,-505),(4560,600),(3720,600),(3020,600),
    (3020,0),(1010,0),(1010,510),(0,605),(-925,510),(-925,0),(-660,-475),
    (0,-1120),(0,-2700),(0,-6610)]
views={1:('Gate',90,5),3:('Court',64,7),6:('West',180,0),8:('Tray',-39,-12),
       11:('Link',0,0),15:('Stairs',0,15),19:('Duty',90,-12),28:('Ward',-159,-8),
       33:('Practice',90,-9),37:('Visits',27,-6),43:('Works',-90,-9),
       46:('Basement',0,-24),50:('Mess',-45,-7),53:('Relay',-90,-20),62:('Tree',-90,4)}
state=dict(index=0,phase='start',start=time.monotonic(),last=time.monotonic())
result=dict(visited=[],shots=[],tests={},caps={})
samples={30:[],60:[]}

def finish(err=None):
    u.unregister_slate_post_tick_callback(handle)
    result['error']=err
    for limit,times in samples.items():
        if times: result['caps'][limit]=[len(times),round(1/statistics.median(times),2)]
    (out/'Walk.json').write_text(json.dumps(result,indent=2))
    (u.log_error if err else u.log)('CAMPUS RESULT '+str(err or result['tests']))
    levels.editor_request_end_play()
    u.EditorPythonScripting.set_keep_python_script_alive(False)

def phase(name,t):
    state.update(phase=name,since=t)

def tick(dt):
    try:
        now=time.monotonic()
        if now-state['start']>560: raise TimeoutError()
        game=editor.get_game_world()
        if not game:return
        pc=u.GameplayStatics.get_player_controller(game,0)
        pawn=u.GameplayStatics.get_player_pawn(game,0)
        if not pawn or not pc:return
        t=u.GameplayStatics.get_time_seconds(game)
        if t<.55:
            u.GameplayStatics.set_game_paused(game,False)
            return
        def cmd(command):u.SystemLibrary.execute_console_command(game,command,pc)
        def look(yaw,pitch=0):pc.set_control_rotation(u.Rotator(yaw=yaw,pitch=pitch))
        def shot(name):
            path=out/(name+'.png')
            cmd('HighResShot 1600x900 filename='+path.as_posix())
            result['shots'].append(name)
        p=pawn.get_actor_location()
        i=state['index']
        action=state['phase']
        checks=result['tests']
        if action=='start':
            checks.update(character=pawn.get_class().get_name(),controller=pc.get_class().get_name(),
                          spawn=str(p),mode=u.GameplayStatics.get_game_mode(game).get_class().get_name())
            checks['render']={k:u.SystemLibrary.get_console_variable_float_value(k) for k in
                ('r.ScreenPercentage','r.AntiAliasingMethod','r.Streaming.MipBias','r.MaxAnisotropy')}
            u.log('CAMPUS START '+str(checks))
            assert checks['render']['r.ScreenPercentage']==100 and checks['render']['r.AntiAliasingMethod']==2
            assert checks['render']['r.Streaming.MipBias']==0
            assert abs(p.y+6630)<40 and 89<p.z<120
            cmd('t.MaxFPS 30')
            look(90,4)
            phase('gate',t)
            return
        elapsed=t-state['since']
        if elapsed>17 or p.z<-315:raise RuntimeError(str((i,action,p)))
        if action=='gate':
            if elapsed>1.6:
                checks['eye']=round(pc.player_camera_manager.get_camera_location().z,2)
                shot('South')
                phase('jump',t)
                pawn.jump()
                checks['highest']=p.z
            return
        if action=='jump':
            checks['highest']=max(checks['highest'],p.z)
            if elapsed>.33:pawn.stop_jumping()
            if elapsed>1.6:
                cmd('Input.+key V')
                phase('orbit',t)
            return
        if action=='orbit':
            cmd('Input.-key V')
            if elapsed>.67:
                checks['orbit']=round((p-pc.player_camera_manager.get_camera_location()).length(),2)
                shot('Orbit')
                cmd('Input.+key V')
                phase('back',t)
            return
        if action=='back':
            cmd('Input.-key V')
            if elapsed>.7:
                checks['back']=round((p-pc.player_camera_manager.get_camera_location()).length(),2)
                phase('walk',t)
            return
        if action=='observe':
            if elapsed>.7:
                shot(views[i][0])
                if i==33:
                    targets=u.GameplayStatics.get_all_actors_of_class(game,u.WATrainingTarget)
                    assert len(targets)==1
                    state['target']=targets[0]
                    checks['hp_before']=targets[0].get_health_component().get_current_health()
                    cmd('Input.+key LeftMouseButton')
                    phase('strike',t)
                else:phase('resume',t)
            return
        if action=='strike':
            cmd('Input.-key LeftMouseButton')
            if elapsed>1.8:
                checks['hp_after']=state['target'].get_health_component().get_current_health()
                u.log('CAMPUS HIT '+str(checks))
                cmd('Input.+key T')
                phase('reset',t)
            return
        if action=='reset':
            cmd('Input.-key T')
            if elapsed>.5:
                checks['hp_reset']=state['target'].get_health_component().get_current_health()
                phase('resume',t)
            return
        if action=='resume':
            if elapsed>.33:
                if i==33:cmd('t.MaxFPS 60')
                phase('walk',t)
            return
        if i==len(route):
            assert checks['hp_after']<checks['hp_before']==checks['hp_reset']
            assert checks['orbit']>300 and checks['back']<100 and checks['highest']>160
            assert 440<result['visited'][18][2]<490 and -285<result['visited'][51][2]<-240
            assert all((out/(name+'.png')).is_file() for name in result['shots'])
            finish()
            return
        if elapsed>.17:samples[30 if i<33 else 60].append(now-state['last'])
        state['last']=now
        x,y=route[i]
        dx,dy=x-p.x,y-p.y
        distance=math.hypot(dx,dy)
        if distance<16:
            result['visited'].append([round(k,1) for k in (p.x,p.y,p.z)])
            state['index']+=1
            u.log('Reached campus waypoint '+str(i+1))
            if i+1 in views:
                label,yaw,pitch=views[i+1]
                look(yaw,pitch)
                u.log('CAMPUS '+label+' '+str(p))
                phase('observe',t)
            else:phase('walk',t)
            return
        if distance>77:look(math.degrees(math.atan2(dy,dx)),-6)
        pawn.add_movement_input(u.Vector(dx/distance,dy/distance,0),min(1,max(.085,distance/118)),False)
    except Exception:finish(traceback.format_exc())

u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
levels.editor_request_begin_play()
