"""UE 5.9 PIE. -SceneRoute from default Home or -SceneGate from the installed chapter-one map."""
import unreal as u
import time,json,struct,math,hashlib,traceback
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
gate_only='-scenegate' in u.SystemLibrary.get_command_line().lower().split()
route=gate_only or '-sceneroute' in u.SystemLibrary.get_command_line().lower().split()
grips='-hands09' in u.SystemLibrary.get_command_line().lower().split()
hands=grips or '-hands08' in u.SystemLibrary.get_command_line().lower().split()
proof=root/'Saved/Verification'/('Hands09' if grips else 'Hands08' if hands else 'Scenes05' if route else 'PR03')
out=proof/('Play_'+time.strftime('%Y%m%d_%H%M%S'))
out.mkdir(parents=True)
reference=json.loads((Path(__file__).with_name('Reference.json')).read_text(encoding='utf-8'))
art_maps=json.loads(Path(__file__).with_name('Art14Maps.json').read_bytes())
finish_maps=json.loads(Path(__file__).with_name('Art15Maps.json').read_bytes())
for key,release in finish_maps.items():
    assert release['verified'] and release['before']==art_maps[key]['after']
    art_maps[key]['after']=release['after']
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
G=u.GameplayStatics
V=u.Vector
clock=time.monotonic
start=clock()
data={'version':u.SystemLibrary.get_engine_version(),'checks':[],'pictures':{},'levels':{},'path':[]}
def log(s):u.log(('HANDS09 ' if grips else 'HANDS08 ' if hands else 'SCENES05 ' if route else 'PR03 ')+str(s))
def save():
    (out/'Play.json').write_text(json.dumps(data,indent=1,ensure_ascii=False),encoding='utf-8')
def vec(o):return [round(t,3) for t in (o.x,o.y,o.z)]
def rot(o):return [round(t,3) for t in (o.pitch,o.yaw,o.roll)]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def cmd(t):u.SystemLibrary.execute_console_command(game,t,pc)
def pause(s,n=3):
    until=clock()+s
    while clock()<until or n>0:
        n-=1
        yield
def settle(s):
    t=G.get_time_seconds(game)
    while G.get_time_seconds(game)-t<s:yield
def press(k='E',duration=.115,after=.85):
    cmd('Input.+key '+k)
    yield from settle(duration)
    cmd('Input.-key '+k)
    yield from settle(after)
def face(y,p=-10.):
    pc.set_control_rotation(u.Rotator(yaw=y,pitch=p))
    yield from settle(.2)
def state(label,step,inside=False,carry=False):
    sp=pawn.get_editor_property
    pt=vec(pawn.get_actor_location())
    observed=[sp('step').name.lower(),sp('inspecting'),sp('has_slip')]
    data['checks'].append(dict(key=label,state=observed,position=pt,world=game.get_name(),t=G.get_time_seconds(game)))
    log((label,observed,pt));save()
    assert observed==[step,inside,carry],(label,observed,step,inside,carry)
def walk(x,yaw):
    yield from face(yaw)
    pos=vec(pawn.get_actor_location())
    start_x=pos[0]
    sign=1 if x>start_x else -1
    t=clock()
    cmd('Input.+key W')
    try:
        while True:
            yield
            pos=vec(pawn.get_actor_location())
            if (x-pos[0])*sign<=12:break
            assert clock()-t<14 and abs(pos[2]+5909)<20,('blocked',pos,x,start_x)
    finally:cmd('Input.-key W')
    yield from settle(.4)
    pos=vec(pawn.get_actor_location())
    log('WALK '+str(pos))
    assert abs(pos[0]-x)<50,(pos,x)
    data['path'].append([game.get_name(),start_x,pos])
def shot(key,ui=False,normal=False):
    if route and key not in ('Home_01_Morning_HQ','Home_Player','Home_Eighth','Station_01_SignOut_HQ','Station_Ink','Station_Player','Arrival_Gate','Arrival_Wall','Arrival_Campus','Arrival_Left','Arrival_Inside'):return
    p=out/(key+'.png')
    assert not p.exists()
    mode='Shot ShowUI -nosuffix' if ui else ('Shot -nosuffix' if normal else 'HighResShot 1920x1200')
    a=G.get_player_camera_manager(game,0)
    row=dict(world=game.get_name(),mode=mode,pos=vec(a.get_camera_location()),rot=rot(a.get_camera_rotation()),fov=a.get_fov_angle())
    cmd(mode+' filename='+p.as_posix())
    t=clock()
    while clock()-t<36:
        yield
        if p.exists() and p.stat().st_size>2048:
            try:raw=p.read_bytes()
            except OSError:continue
            if b'IEND' in raw[-24:]:break
    else:raise RuntimeError('Screenshot missing '+str(p))
    row.update(size=struct.unpack('>II',raw[16:24]),sha256=digest(p))
    if not ui and not normal:assert row['size']==(1920,1200)
    data['pictures'][key]=row;save()
    log('PNG '+key+' '+str(row['size']))
    yield from pause(.18,4)
def connect(room):
    global game,pc,pawn
    wanted={'Home':'L_PR02_MercerHome','Station':'L_PR02_CedarHollowPD','Arrival':'L_Asylum_Arrival_01'}[room]
    t=clock()
    while clock()-t<135:
        yield
        game=ed.get_game_world()
        if not game or wanted not in game.get_name():continue
        pc=G.get_player_controller(game,0)
        pawn=G.get_player_character(game,0)
        if pc and pawn and G.get_game_mode(game) and G.get_time_seconds(game)>.5:break
    else:raise RuntimeError('travel incomplete '+room)
    assert 'UEDPIE_' in game.get_path_name()
    row=dict(world=game.get_path_name(),mode=G.get_game_mode(game).get_class().get_name(),pawn=pawn.get_class().get_name(),
        position=vec(pawn.get_actor_location()))
    row['settings']={key:u.SystemLibrary.get_console_variable_int_value(key) for key in
         ['r.ShadowQuality','r.AmbientOcclusionLevels','r.ContactShadows','r.AntiAliasingMethod','r.Shadow.MaxResolution']}
    row['offset']=u.SystemLibrary.get_console_variable_float_value('r.ExposureOffset')
    data['levels'][room]=row;save()
    log('IN '+str(row))
    if room=='Arrival':
        assert row['mode']=='WAArrivalMode' and G.get_game_mode(game).get_editor_property('stage')==0
        return
    assert row['mode']=='WAPrologueMode' and row['pawn']=='WAProloguePlayer'
    assert row['settings']['r.ShadowQuality']>0 and row['offset']==0.
    cmds=[a for a in G.get_all_actors_of_class(game,u.StaticMeshActor) if a.get_actor_label().startswith('PR02_')]
    assert len(cmds)==(60 if room=='Home' else 77)
    slip=act('Slip') if room=='Home' else None
    for a in cmds:
        if a==slip:
            assert a.static_mesh_component.static_mesh.get_name()=='SM_I03_Receipt'
            assert a.static_mesh_component.get_material(0).get_name()=='MI_I03_Receipt'
            continue
        finish=next((d for d in finish_maps[room]['changes'].values() if d['label']==a.get_actor_label()),None)
        if finish:
            assert [m.get_path_name().split('.')[0] for m in a.static_mesh_component.get_materials()]==finish['mats'],a
        else:
            assert '/Finish03/M_PR03_' in a.static_mesh_component.get_material(0).get_path_name(),a
    disk=root/'Content/Maps/Prologue/Rooms02'/(wanted+'.umap')
    row.update(meshes=len(cmds),sha256=digest(disk))
    assert reference[room]['hash']==art_maps[room]['before'].upper()
    assert row['sha256']==art_maps[room]['after'].upper()
    cmd('t.MaxFPS 45')
    for k in ['r.ShadowQuality','r.ExposureOffset','r.ContactShadows','r.AmbientOcclusionLevels','r.ScreenPercentage']:cmd(k)
    yield from settle(.5)
def photo_set(room):
    before=reference[room]['frames']
    cams={c.get_actor_label():c for c in G.get_all_actors_of_class(game,u.CameraActor)}
    for i,(label,old) in enumerate(before.items()):
        if route and i:break
        a=cams['PR02_'+label]
        pc.set_view_target_with_blend(a,0.)
        yield from pause(2.7 if i==0 else 1.1,30 if i==0 else 15)
        if i==0:yield from shot(label+'_Viewport',normal=True)
        name=label+('_HQ' if i in [0,1,2,4] else '')
        yield from shot(name,normal=i not in [0,1,2,4])
        row=data['pictures'][name]
        assert math.dist(row['pos'],old['pos'])<.26 and abs(row['fov']-old['fov'])<.2
        assert max(abs(math.remainder(p-q,360)) for p,q in zip(row['rot'],old['rot']))<.07
    pc.set_view_target_with_blend(pawn,0.)
    yield from settle(.6)
def act(tag):
    found=G.get_all_actors_with_tag(game,u.Name('PR03_'+tag))
    assert len(found)==1,(tag,len(found))
    return found[0]
def end_scene(next_room):
    global game,pc,pawn
    yield from press(after=.14)
    game=pc=pawn=None
    yield from connect(next_room)
def cross_gate():
    """Exercise the production gate on foot after leaving the real police map."""
    mode=G.get_game_mode(game)
    actual='L_Asylum_Arrival_01'
    assert game.get_name()==actual
    row=data['levels']['Arrival']
    row['sha256']=digest(root/'Content/Maps/Asylum'/(actual+'.umap'))
    assert row['sha256']==art_maps['Campus']['after'].upper()
    objs={a.get_actor_label():a for a in G.get_all_actors_of_class(game,u.StaticMeshActor)}
    def mesh(k):
        return objs[k].static_mesh_component.static_mesh.get_path_name().split('.')[0]
    row['pillars']={k:mesh(k) for k in ('RP_GatePillar_A','RP_GatePillar_B')}
    assert mesh('RP_GatePillar_A').endswith('/GameReady_B01/SM_CH_GatePillar_B01')
    assert mesh('RP_GatePillar_B').endswith('/GameReady_A03/SM_CH_GatePillar_A03')
    kit={'RP_IronGate_R':'LeafA','RP_IronGate_L':'LeafB'}
    kit.update({'CH_Entry_'+k:k for k in ['Beam','Type','Mounts','Evidence','Chain','Padlock']})
    row['entrance']={}
    for k,n in kit.items():
        prefix='/Art14/' if n=='Type' else '/Gate/Meshes/'
        assert mesh(k).endswith(prefix+'SM_CH_'+n)
        sm=objs[k].static_mesh_component
        assert sm.is_visible() and sm.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
        assert all(m and m.get_name().startswith('MI_CH_') for m in sm.get_materials())
        row['entrance'][k]=[mesh(k),vec(objs[k].get_actor_location())]
    for k in ['RP_Nameboard','RP_Notice_L','RP_Notice_R','RP_ChainLock_L','RP_ChainLock_R']:
        assert not objs[k].static_mesh_component.is_visible()
    row['walls']={}
    base='/Game/BenRenZaiChang/CedarHollow/Architecture/Wall01/SM_CH_W01_'
    assert mesh('Campus_Ground_Lime')==base+'Return'
    for side,order in [('L',['PierL','C','A','B','Short']),('R',['PierR','A','B','C','Short'])]:
        sign=1 if side=='L' else -1
        for i,(piece,x) in enumerate(zip(order,[511,511,823,1135,1447])):
            label='CH_W01_'+side+str(i)+'_'+piece
            pos=vec(objs[label].get_actor_location())
            assert math.dist(pos,[sign*x,-6200,0])<.02 and mesh(label)==base+piece,label
            sm=objs[label].static_mesh_component
            assert sm.get_material(0).get_name()=='MI_CH_W01'
            assert str(sm.get_collision_profile_name())=='BlockAll'
            row['walls'][label]=pos
    assert len([k for k in objs if k.startswith('CH_W01_')])==10
    row['wall_hits']=[]
    for sign in [-1,1]:
        for part in [460,510.9,511.1,822.9,823.1,1134.9,1135.1,1446.9,1447.1,1550.9,1551.1]:
            for z in [30,156,274]:
                x=sign*part
                hit=u.SystemLibrary.line_trace_single(game,V(x,-6280,z),V(x,-6120,z),
                    u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[],u.DrawDebugTrace.NONE,True)
                assert hit,(x,z)
                info=hit.to_tuple()
                name=info[9].get_actor_label()
                assert (name.startswith('CH_W01_') if part<1551 else name=='Campus_Ground_Lime') and abs(info[5].y+6215)<.15,(x,z,name,vec(info[5]))
                row['wall_hits'].append([x,z,name])
    def approach(x,y):
        t=clock()
        while True:
            p=pawn.get_actor_location()
            dx,dy=x-p.x,y-p.y
            r=math.hypot(dx,dy)
            if r<15:break
            assert clock()-t<30 and p.z>0,('gate path',vec(p),x,y)
            if r>69:pc.set_control_rotation(u.Rotator(yaw=math.degrees(math.atan2(dy,dx)),pitch=-6))
            pawn.add_movement_input(V(dx/r,dy/r,0),min(1,max(.09,r/118)),False)
            yield
        yield from settle(.32)
        row.setdefault('walk',[]).append(vec(pawn.get_actor_location()))
        save()
    yield from face(90.,5.)
    yield from pause(1.5,18)
    yield from shot('Arrival_Gate')
    yield from approach(292,-6510)
    yield from face(78.,0.)
    yield from pause(1.0,12)
    yield from shot('Arrival_Left')
    yield from approach(0,-6680)
    yield from approach(-580,-6670)
    yield from approach(-331,-6550)
    yield from face(96.,0.)
    yield from pause(1.1,12)
    yield from shot('Arrival_Wall')
    yield from approach(-585,-6420)
    yield from face(90.,0.)
    yield from press('W',duration=1.6,after=.25)
    radius=pawn.get_component_by_class(u.CapsuleComponent).get_scaled_capsule_radius()
    row['wall_stop']=vec(pawn.get_actor_location())
    assert abs(row['wall_stop'][1]+6215+radius)<2.5,row['wall_stop']
    yield from approach(-585,-6570)
    yield from approach(0,-6570)
    yield from approach(0,-6390)
    assert mode.get_editor_property('stage')==0
    yield from face(90.,-8.)
    yield from press()
    assert mode.get_editor_property('stage')==1
    yield from approach(0,-5660)
    yield from face(-90.,6.)
    yield from pause(1,15)
    yield from shot('Arrival_Inside')
    yield from face(90.,7.)
    yield from pause(1,15)
    yield from shot('Arrival_Campus')
    row['passed_gate']=row['walk'][-1][1]>-5750 and mode.get_editor_property('stage')==1
    assert row['passed_gate']
    log('SCENES05 verified B01, ten W01 pieces, wall traces, pawn stop and gate crossing')
    save()
def hand():
    return next((m for m in pawn.get_components_by_class(u.SkeletalMeshComponent)
                 if m.get_name() in ('RightHand','TrayHand')),None)
def prop(key):
    return next(m for m in pawn.get_components_by_class(u.StaticMeshComponent) if m.get_name()==key)
def capture(label,pose):
    h=hand()
    assert h and h.is_visible(),label
    assert h.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
    row=dict(frame=label,pose=pose,weight=h.get_morph_target(pose),origin=vec(h.get_world_location()),
             angles=rot(h.get_world_rotation()),world=game.get_name())
    assert row['weight']>.84,row
    data.setdefault('contacts',[]).append(row)
    log(row)
    yield from shot(label)
# -Hands09 stops at the police desk. Record evaluated component transforms, including
# every Slate tick during the screenshot readbacks, for mesh intersection checks in Blender.
trace=None
def sample_grip():
    if not trace:return
    name,t,object_part,poses=trace
    h=hand()
    if not h or not h.is_visible():return
    weights=[h.get_morph_target(key) for key in poses]
    assert abs(sum(weights)-1)<.002,(name,weights)
    row=[round(G.get_time_seconds(game)-t,5),vec(h.get_world_location()),rot(h.get_world_rotation()),
         weights,vec(object_part.get_world_location()),rot(object_part.get_world_rotation())]
    frames=data['traces'][name]['frames']
    if not frames or frames[-1][0]<row[0]:frames.append(row)

def test_grip(name,carry):
    global trace
    h=hand()
    assert not h.is_visible() and h.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
    obj=prop('Receiver') if name=='Phone' else act('Slip' if name=='Paper' else 'Cup').static_mesh_component
    poses,shots,duration={
        'Cup':(['Relax','Fan','Cage','Cup'],[(.267,'Open'),(.48,'Close'),(.81,''),(1.20,'Set'),(1.41,'Back')],1.69),
        'Paper':(['Relax','Slide','Tuck','Paper'],[(.35,'Press'),(.61,'Edge'),(.87,''),(1.055,'Pull')],1.44),
        'Phone':(['Relax','Hook','Phone'],[(.47,'Hook'),(.938,''),(1.38,'Ear'),(2.17,'Set'),(2.49,'Back')],2.81)
    }[name]
    rest=vec(obj.get_world_location())
    data.setdefault('traces',{})[name]=dict(poses=poses,rest=rest,frames=[])
    cmd('slomo 0.22')
    yield from settle(.03)
    t=G.get_time_seconds(game)
    trace=(name,t,obj,poses)
    cmd('Input.+key E')
    yield from settle(.135)
    assert math.dist(rest,vec(obj.get_world_location()))<.02
    if name=='Cup':
        state('before touch','breakfast',True)
        yield from press('Q',.036,.024)
        state('locked on reach','breakfast',True)
    elif name=='Paper':state('before pinch','eighth',True)
    else:state('before answer','call',False,carry)
    for at,label in shots:
        yield from settle(at-(G.get_time_seconds(game)-t))
        if not label:
            if name=='Cup':assert -17<obj.get_world_location().y<0 and obj.get_world_location().z>rest[2]+1
            if name=='Paper':assert not act('Slip').get_editor_property('hidden')
            if name=='Phone':
                assert act('Phone').get_editor_property('hidden') and prop('Cradle').is_visible()
                assert prop('PhoneCord').is_visible() and prop('PhoneCord').get_instance_count()==12
                assert prop('PhoneCord').get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
                assert obj.get_world_location().z>rest[2]+9
            yield from capture(name,name)
        else:yield from shot(name+label)
    yield from settle(duration+.09-(G.get_time_seconds(game)-t))
    trace=None
    cmd('Input.-key E')
    cmd('slomo 1')
    yield from settle(.43)
    assert not h.is_visible() and all(h.get_morph_target(k)<.001 for k in poses)
    rows=data['traces'][name]['frames']
    assert len(rows)>60 and all(max(v[3][idx] for v in rows)>.85 for idx in range(len(poses)))
    if name=='Phone':
        assert not prop('PhoneCord').is_visible() and prop('PhoneCord').get_instance_count()==0
        assert math.dist(rest,vec(obj.get_world_location()))<.02
    log(('stowed',name,len(rows)))
    save()
def test_write():
    h=hand()
    assert h and not h.is_visible()
    cmd('slomo 0.20')
    yield from settle(.03)
    cmd('Input.+key E')
    yield from settle(.14)
    state('not signed yet','report',True,True)
    yield from settle(.385)
    assert prop('PenInHand').is_visible()
    yield from capture('Write','Write')
    cmd('slomo 1')
    yield from settle(.75)
    cmd('Input.-key E')
    yield from settle(.15)
    assert not h.is_visible() and h.get_morph_target('Write')<.001
def hand_play(tray_only):
    u.SystemLibrary.execute_console_command(ed.get_editor_world(),'Editor.AsyncAssetCompilationFinishAll')
    levels.editor_request_begin_play()
    if '-phoneonly' in u.SystemLibrary.get_command_line().lower().split():
        yield from connect('Station')
        state('station direct','call')
        yield from walk(-6734,0.)
        yield from face(-16.,-23.)
        yield from test_grip('Phone',False)
        state('receiver down','report')
        assert not act('Phone').get_editor_property('hidden') and not prop('Receiver').is_visible()
        assert not prop('Cradle').is_visible()
        yield from shot('Returned')
        yield from face(0.,-24.)
        yield from press()
        state('input restored','report',True)
        yield from press('Q')
        state('exit desk','report')
        levels.editor_request_end_play()
        while ed.get_game_world():yield
        data['complete']=True
        return
    if not tray_only:
        yield from connect('Home')
        asset=hand().get_editor_property('skeletal_mesh_asset')
        assert asset.get_editor_property('skeleton')
        assert sorted(map(str,asset.get_all_morph_target_names()))==['Cage','Cup','Fan','Hook','Paper','Phone','Relax','Slide','Tuck','Write']
        yield from press()
        state('far','breakfast')
        yield from walk(-6810,0.)
        yield from face(0.,-24.)
        yield from press(after=1.1)
        state('at table','breakfast',True)
        yield from press('Q')
        state('cancel','breakfast')
        yield from press(after=1.1)
        yield from test_grip('Cup',False)
        state('cup','eighth',True)
        assert abs(act('Cup').get_actor_location().y+17)<.05
        yield from test_grip('Paper',False)
        state('packed','packed',True,True)
        assert act('Slip').get_editor_property('hidden')
        yield from press()
        state('stand','packed',False,True)
        yield from walk(-7322,180.)
        yield from end_scene('Station')
        state('new level','call',False,True)
        yield from walk(-6734,0.)
        yield from face(-16.,-23.)
        yield from test_grip('Phone',True)
        state('answer','report',False,True)
        assert not act('Phone').get_editor_property('hidden') and not prop('Cradle').is_visible()
        assert not prop('Receiver').is_visible()
        yield from face(0.,-24.)
        yield from press()
        state('ledger','report',True,True)
        yield from test_write()
        state('signature','signed',True,True)
        assert not prop('PenInHand').is_visible()
        assert str(pawn.get_components_by_class(u.TextRenderComponent)[0].get_editor_property('text'))=='D. Mercer'
        yield from shot('Ink')
        yield from press()
        if grips:
            state('desk released','signed',False,True)
            levels.editor_request_end_play()
            while ed.get_game_world():yield
            data['complete']=True
            return
        yield from walk(-7310,180.)
        yield from end_scene('Arrival')
    else:yield from connect('Arrival')
    yield from tray_play()
    levels.editor_request_end_play()
    yield from pause(.9)
    while ed.get_game_world():yield
    data['complete']=True

def tray_play():
    mode=G.get_game_mode(game)
    assert hand() is None
    def check_view(first):
        length=pawn.get_component_by_class(u.SpringArmComponent).get_editor_property('target_arm_length')
        hidden=pawn.get_editor_property('mesh').get_editor_property('owner_no_see')
        data.setdefault('views',[]).append([length,hidden])
        log(('view',length,hidden))
        assert (length==0)==first and hidden==first and hand() is None,(length,hidden,first)
    check_view(True)
    yield from press('V',.32)
    check_view(False)
    yield from press('V',.13)
    check_view(True)
    def place(x,y,angle):
        pawn.set_actor_location_and_rotation(V(x,y,99),u.Rotator(yaw=angle),False,True)
        yield from face(angle,-17.)
        yield from settle(.4)
    # Test the interactable, leaving the unchanged walk to the existing route suite.
    yield from place(0,-5800,90)
    yield from place(-4360,-101,-90)
    assert mode.get_editor_property('stage')==2
    yield from press()
    yield from settle(6.15)
    assert mode.get_editor_property('stage')==4
    yield from place(-4360,-406,65)
    yield from press()
    assert mode.get_editor_property('stage')==4 and hand() is None
    yield from face(-109.,-17.)
    cmd('slomo 0.16')
    yield from settle(.02)
    yield from press('E',.09,.464)
    assert mode.get_editor_property('stage')==5
    yield from capture('Tray','Paper')
    cmd('slomo 1')
    yield from settle(1.45)
    assert hand() is None and G.get_all_actors_with_tag(game,'ArrivalTray')[0].get_actor_location().z<8
    yield from settle(2.62)
    assert mode.get_editor_property('stage')==6
    data['tray_stage']=6
    log('Tray complete')

def use_table_prop():
    # Wait for the hand to leave the table before sending the next E.
    yield from press(after=.04)
    h=hand()
    assert h and h.is_visible()
    until=G.get_time_seconds(game)+7
    while h.is_visible():
        assert G.get_time_seconds(game)<until,'table gesture stalled'
        yield

def play():
    if hands:
        yield from hand_play('-trayonly' in u.SystemLibrary.get_command_line().lower().split())
        return
    assert not ed.get_game_world()
    if gate_only:
        data['startup']=ed.get_editor_world().get_path_name()
        assert data['startup'].startswith('/Game/Maps/Asylum/L_Asylum_Arrival_01.')
        u.SystemLibrary.execute_console_command(ed.get_editor_world(),'Editor.AsyncAssetCompilationFinishAll')
        levels.editor_request_begin_play()
        yield from connect('Arrival')
        cmd('t.MaxFPS 45')
        yield from settle(1.2)
        yield from cross_gate()
        levels.editor_request_end_play()
        yield from pause(.9)
        while ed.get_game_world():yield
        data['complete']=True
        return
    if route:
        data['startup']=ed.get_editor_world().get_path_name()
        log('Startup '+data['startup'])
        assert data['startup'].startswith('/Game/Maps/Prologue/Rooms02/L_PR02_MercerHome.'),data['startup']
    u.SystemLibrary.execute_console_command(ed.get_editor_world(),'Editor.AsyncAssetCompilationFinishAll')
    data['before']={'shadow':u.SystemLibrary.get_console_variable_int_value('r.ShadowQuality'),'ao':u.SystemLibrary.get_console_variable_int_value('r.AmbientOcclusionLevels')}
    levels.editor_request_begin_play()
    yield from connect('Home')
    state('home start','breakfast')
    yield from photo_set('Home')
    yield from press()
    state('far blocked','breakfast')
    yield from walk(-6810,0.)
    yield from face(180.)
    yield from press()
    state('facing away blocked','breakfast')
    yield from face(0.,-24.)
    yield from shot('Home_Standing')
    yield from shot('Home_Player',ui=True)
    cup=vec(act('Cup').get_actor_location())
    yield from press(duration=1.25,after=.18)
    state('hold once','breakfast',True)
    yield from shot('Home_Slip')
    yield from shot('Home_PickupUI',ui=True)
    yield from press('Q')
    state('cancel','breakfast')
    yield from press(after=1.2)
    yield from use_table_prop()
    state('cup moved','eighth',True)
    assert abs(vec(act('Cup').get_actor_location())[1]-cup[1]+17)<.05
    yield from shot('Home_Eighth')
    yield from shot('Home_Reading',ui=True)
    yield from use_table_prop()
    state('promise','packed',True,True)
    assert act('Slip').get_editor_property('hidden')
    yield from press()
    state('take slip','packed',False,True)
    yield from walk(-7322,180.)
    yield from shot('Home_Exit',ui=True)
    yield from end_scene('Station')
    state('travel with slip','call',False,True)
    yield from photo_set('Station')
    yield from press()
    state('far phone blocked','call',False,True)
    yield from walk(-6734,0.)
    yield from face(-16.,-23.)
    yield from shot('Station_Standing')
    yield from shot('Station_Player',ui=True)
    yield from press(duration=1.12,after=2.15)
    state('report heard','report',False,True)
    yield from shot('Station_Call',ui=True)
    yield from face(0.,-24.)
    yield from press()
    state('inspect log','report',True,True)
    yield from shot('Station_Unsigned')
    yield from press('Q')
    state('back unsigned','report',False,True)
    yield from press()
    yield from press()
    state('signed','signed',True,True)
    yield from shot('Station_Signed')
    yield from shot('Station_Ink',ui=True)
    yield from press()
    state('leave desk','signed',False,True)
    yield from walk(-7310,180.)
    yield from shot('Station_Exit',ui=True)
    yield from end_scene('Arrival')
    log('ARRIVAL OK')
    yield from settle(.75)
    yield from shot('Arrival_Handoff',ui=True)
    assert data['levels']['Arrival']['settings']['r.ShadowQuality']==data['before']['shadow']
    assert data['levels']['Arrival']['settings']['r.AmbientOcclusionLevels']==data['before']['ao']
    if route:yield from cross_gate()
    levels.editor_request_end_play()
    yield from pause(.9)
    while ed.get_game_world():yield
    data['complete']=True
def tick(dt):
    try:
        if clock()-start>530:raise TimeoutError('PIE exceeded time limit')
        sample_grip()
        next(flow)
        return
    except StopIteration:
        log('PLAY_OK')
    except Exception:
        data['error']=traceback.format_exc()
        u.log_error('PR03 FAILED '+data['error'])
        if ed.get_game_world():levels.editor_request_end_play()
    u.unregister_slate_post_tick_callback(handle)
    save()
    u.EditorPythonScripting.set_keep_python_script_alive(False)
log('OUT '+str(out))
flow=play()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
