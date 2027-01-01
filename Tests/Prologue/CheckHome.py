"""D3D12 PIE. Launch in L_PR02_MercerHome. Pass -Art16 to verify the replacement assets and capture motion for Contact16.py."""
import unreal as u
import time,json,struct,math,hashlib,traceback
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
flags=u.SystemLibrary.get_command_line().lower().split()
art16='-art16' in flags
detail='-art14detail' in flags
only_kitchen='-art15kitchen' in flags
close=only_kitchen or '-art15close' in flags
art14=art16 or detail or close or '-art14' in flags or '-art14campus' in flags
out=root/'Saved/Verification'/('Art16' if art16 else 'Art14' if art14 else 'FP13')/time.strftime('PIE_%Y%m%d_%H%M%S')
out.mkdir(parents=True)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
G=u.GameplayStatics
V=u.Vector
clock=time.monotonic
start=clock()
data={'version':u.SystemLibrary.get_engine_version(),'checks':[],'pictures':{},'levels':{},'path':[]}
def log(s):u.log(('ART16 ' if art16 else 'ART14 ' if art14 else 'FP13 ')+str(s))
def save():
    (out/'Result.json').write_text(json.dumps(data,indent=1,ensure_ascii=False),encoding='utf-8')
def vec(o):return [round(t,6) for t in (o.x,o.y,o.z)]
def rot(o):return [round(t,6) for t in (o.pitch,o.yaw,o.roll)]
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

def walk(x,yaw,axis=0):
    yield from face(yaw)
    pos=vec(pawn.get_actor_location())
    start_x=pos[axis]
    sign=1 if x>start_x else -1
    t=clock()
    cmd('Input.+key W')
    try:
        while True:
            yield
            pos=vec(pawn.get_actor_location())
            if (x-pos[axis])*sign<=12:break
            assert clock()-t<14 and abs(pos[2]+5909)<20,('blocked',pos,x,start_x)
    finally:cmd('Input.-key W')
    yield from settle(.4)
    pos=vec(pawn.get_actor_location())
    log('WALK '+str(pos))
    assert abs(pos[axis]-x)<50,(pos,x)
    data['path'].append([game.get_name(),start_x,pos])

def shot(key):
    p=out/(key+'.png')
    assert not p.exists()
    mode='Shot -nosuffix'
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
    if G.get_game_mode(game).get_class().get_name()=='WAPrologueMode':
        row['action']=pawn.get_editor_property('action_time')
    data['pictures'][key]=row;save()
    log('PNG '+key+' '+str(row['size']))


def connect(room):
    global game,pc,pawn
    wanted={'Home':'L_PR02_MercerHome','Station':'L_PR02_CedarHollowPD','Campus':'L_Asylum_Arrival_01'}[room]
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
    if art14:
        check_art(room,row)
        if room=='Campus':
            assert row['mode']=='WAArrivalMode'
            return
    assert row['mode']=='WAPrologueMode' and row['pawn']=='WAProloguePlayer'
    assert row['settings']['r.ShadowQuality']>0
def act(tag):
    found=G.get_all_actors_with_tag(game,u.Name('PR03_'+tag))
    assert len(found)==1,(tag,len(found))
    return found[0]

def hand():
    return next((m for m in pawn.get_components_by_class(u.SkeletalMeshComponent)
                 if m.get_name() =='RightHand'),None)
def prop(key):
    return next(m for m in pawn.get_components_by_class(u.StaticMeshComponent) if m.get_name()==key)


trace=None
followed={}

def sample():
    for name,(host,part,origin) in followed.items():
        record=data['following'][name]
        a,b=vec(host.get_world_location()),vec(part.get_world_location())
        r,s=rot(host.get_world_rotation()),rot(part.get_world_rotation())
        delta=math.dist(a,b)
        angle=max(abs(math.remainder(x-y,360)) for x,y in zip(r,s))
        assert delta<.025 and angle<.035,(name,delta,angle)
        record['frames']+=1
        record['travel_cm']=max(record['travel_cm'],math.dist(origin,a))
        record['error_cm']=max(record['error_cm'],delta)
        record['error_deg']=max(record['error_deg'],angle)
    if trace is None:return
    name,obj,poses=trace
    h=hand()
    if not h.is_visible():return
    weights=[round(h.get_morph_target(key),6) for key in poses]
    assert min(weights)>-.001 and abs(sum(weights)-1)<.002,(name,weights)
    row=[round(pawn.get_editor_property('action_time'),6),vec(h.get_world_location()),rot(h.get_world_rotation()),
         weights,vec(obj.get_world_location()),rot(obj.get_world_rotation())]
    if name=='Door':
        leaf=prop('HomeLeaf')
        row.extend([vec(leaf.get_world_location()),rot(leaf.get_world_rotation())])
    frames=data['traces'][name]['frames']
    if not frames or frames[-1][0]<row[0]:
        frames.append(row)
        if art16:
            capture=data['traces'][name]
            keys=capture['correctives']
            capture['load'].append([round(h.get_morph_target(k),6) for k in keys])

def perform(name):
    global trace
    h=hand()
    assert not h.is_visible() and h.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
    if name=='Phone':
        base,=[a for a in G.get_all_actors_of_class(game,u.StaticMeshActor)
               if a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name()=='SM_CH_PR01_DeskPhone']
        obj=prop('Receiver')
    else:
        base=act(name)
        obj=prop('HomeKnob') if name=='Door' else base.static_mesh_component
    poses,shots,duration={
        'Cup':('Relax Unfold1 Unfold2 Unfold3 Fan Oppose1 Oppose2 Oppose3 Cage CupTouch Wrap CupLoad Cup Peel',[(.36,'Open'),(.752,'Wrap'),(1.19,''),(1.74,'Peel'),(2.075,'Palm')],2.45),
        'Slip':('Relax ReachNote1 ReachNote2 ReachNote3 Slide Below1 Below2 Below3 Tuck Paper Cradle',[(.52,'Press'),(.90,'Tuck'),(1.83,''),(2.66,'Flip'),(3.36,'Back'),(4.94,'Pocket')],5.23),
        'Phone':('Relax PreHook1 PreHook2 PreHook3 Hook PhoneTouch Catch PhoneLoad Phone Loosen',[(.60,'Open'),(.964,'Catch'),(1.33,''),(2.22,'Ear'),(3.58,'Set'),(3.89,'Palm')],4.15),
        'Door':('Relax PreKnob1 PreKnob2 PreKnob3 KnobReady KnobTouch Seat KnobLoad Knob Free',[(.713,'Open'),(1.141,'Seat'),(1.41,''),(1.595,'Turn'),(1.966,'Pull'),(2.559,'Palm')],2.95)
    }[name]
    poses=poses.split()
    rest=vec(base.get_actor_location())
    seat=list(rest)
    if name=='Phone':
        seat[2]+=4.23
        assert base.get_editor_property('hidden') and base.get_actor_enable_collision()
        assert obj.is_visible() and prop('Cradle').is_visible() and prop('PhoneCord').is_visible()
        assert math.dist(seat,vec(obj.get_world_location()))<.02
    record=dict(poses=poses,rest=rest,rotation=rot(base.get_actor_rotation()),frames=[])
    if art16:
        record.update(correctives=['CupPressure','KnobPressure','PhonePressure','PageSupport','CuffFollow'],load=[])
    data.setdefault('traces',{})[name]=record
    # PNG readback can stall a frame for 0.3 s. Resolve each 40–58 ms finger stage.
    cmd('slomo 0.14')
    yield from settle(.035)
    t=G.get_time_seconds(game)
    trace=(name,obj,poses)
    cmd('Input.+key E')
    yield from settle(.135)
    assert math.dist(seat,vec(obj.get_world_location()))<.02,(name,rest,vec(obj.get_world_location()))
    asset=h.get_editor_property('skeletal_mesh_asset')
    record['mesh']=asset.get_name()
    assert record['mesh']=='SK_FP13_Home' and len(asset.get_all_morph_target_names())==(47 if art16 else 42)
    assert set(poses)<=set(map(str,asset.get_all_morph_target_names()))
    if art16:assert set(record['correctives'])<=set(map(str,asset.get_all_morph_target_names()))
    if name=='Cup':
        state('before touch','breakfast',True)
        yield from press('Q',.035,.025)
        state('locked on reach','breakfast',True)
    elif name=='Slip':state('before pinch','eighth',True)
    else:state('before '+name,'packed',False,True)
    for at,label in shots:
        yield from settle(at-(G.get_time_seconds(game)-t))
        assert h.is_visible(),(name,label,record['mesh'])
        if not label:
            closed={'Door':'Knob','Slip':'Paper'}.get(name,name)
            assert h.get_morph_target(closed)>.97,(name,h.get_morph_target(closed))
            if name=='Cup':assert -17<obj.get_world_location().y<0 and obj.get_world_location().z>rest[2]+1
            if name=='Slip':assert not base.get_editor_property('hidden') and not pawn.get_editor_property('has_slip')
            if name=='Phone':
                assert base.get_editor_property('hidden') and prop('Cradle').is_visible()
                assert prop('PhoneCord').is_visible() and prop('PhoneCord').get_instance_count()==(64 if art16 else 12)
                assert obj.get_world_location().z>rest[2]+8
            if name=='Door':
                assert base.get_editor_property('hidden') and base.get_actor_enable_collision()
                for k in ['HomeFrame','HomeKnob','HomeLeaf']:
                    assert prop(k).is_visible() and prop(k).get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
        yield from shot(name+label)
    yield from settle(duration+.075-(G.get_time_seconds(game)-t))
    trace=None
    cmd('Input.-key E')
    cmd('slomo 1')
    if name!='Door':yield from settle(.42)
    assert not h.is_visible() and all(h.get_morph_target(k)<.001 for k in poses)
    rows=record['frames']
    if art16:
        keys=record['correctives']
        active={'Cup':'CupPressure','Door':'KnobPressure','Phone':'PhonePressure','Slip':'PageSupport'}[name]
        assert len(rows)==len(record['load'])
        maxima={k:max(v) for k,v in zip(keys,zip(*record['load']))}
        assert all(h.get_morph_target(k)<.001 for k in keys),(name,'residual')
        assert all(.45<maxima[k]<=1.001 if k in (active,'CuffFollow') else maxima[k]==0 for k in keys),maxima
        record['pressurePeaks']=maxima
    record['max']=[max(v[3][i] for v in rows) for i in range(len(poses))]
    assert len(rows)>45 and min(record['max'])>.30,(name,len(rows),record['max'])
    if name=='Door':
        assert abs(prop('HomeLeaf').get_world_rotation().yaw-record['rotation'][1]-14)<.03
        assert abs(prop('HomeKnob').get_world_rotation().pitch)<.03
    if name=='Phone':
        assert prop('PhoneCord').is_visible() and prop('PhoneCord').get_instance_count()==(64 if art16 else 12)
        assert base.get_editor_property('hidden') and obj.is_visible() and prop('Cradle').is_visible()
        assert not any(m.get_collision_enabled()!=u.CollisionEnabled.NO_COLLISION
                       for m in (prop('PhoneCord'),obj,prop('Cradle')))
        assert math.dist(seat,vec(obj.get_world_location()))<.02
    if name=='Slip':
        keys=['Slide','Below1','Below2','Below3','Tuck','Paper','Cradle']
    else:
        keys={'Cup':['CupTouch','Wrap','CupLoad','Cup','Peel'],
              'Phone':['PhoneTouch','Catch','PhoneLoad','Phone','Loosen'],
              'Door':['KnobTouch','Seat','KnobLoad','Knob','Free']}[name]
    times=[max(rows,key=lambda row:row[3][poses.index(key)])[0] for key in keys]
    assert all(a<b for a,b in zip(times,times[1:])),(name,times)
    record['sequence']=dict(zip(keys,times))
    log(('stowed',name,len(rows),record['max']))
    save()

def check_art(room,row):
    # UE removes __file__ after the startup script returns, before PIE starts ticking.
    test_dir=root/'Tests/Prologue'
    manifest=json.loads((test_dir/'Art14Maps.json').read_bytes())[room]
    release=json.loads((test_dir/'Art15Maps.json').read_bytes())[room]
    assert release['verified'] and release['before']==manifest['after']
    if art16:
        next_release=json.loads((test_dir/'Art16Maps.json').read_bytes())[room]
        assert next_release['verified'] and next_release['before']==release['after']
        release=next_release
    path=Path('Asylum') if room=='Campus' else Path('Prologue/Rooms02')
    row['sha256']=digest(root/'Content/Maps'/path/(game.get_name()+'.umap'))
    assert row['sha256']==release['after'].upper()
    row['boost']=u.SystemLibrary.get_console_variable_float_value('r.Streaming.Boost')
    row['poolMB']=u.SystemLibrary.get_console_variable_int_value('r.Streaming.PoolSize')
    row['bias']=u.SystemLibrary.get_console_variable_float_value('r.Streaming.MipBias')
    log(('textures',room,row['boost'],row['poolMB'],row['bias']))
    assert row['boost']>=.99 and row['bias']==0,row
    base='/Game/BenRenZaiChang/CedarHollow/Art14/'
    actors=G.get_all_actors_of_class(game,u.StaticMeshActor)
    meshes={a.get_actor_label():a.static_mesh_component for a in actors if a.static_mesh_component.static_mesh}
    # Group repeated foliage by label and position. PIE can rename duplicated actors.
    grouped={}
    for a in actors:
        grouped.setdefault(a.get_actor_label(),[]).append(a.static_mesh_component)
    def component(label,pos):
        match=[c for c in grouped[label] if math.dist(vec(c.get_world_location()),pos)<.04]
        assert len(match)==1,(label,pos,len(match))
        return match[0]
    def pkg(obj):return obj.get_path_name().split('.')[0]
    if art16:
        base='/Game/BenRenZaiChang/CedarHollow/Art16/'
        proxies=0
        row['following']=[]
        for spec in release['changes'].values():
            name=spec['label']
            pos=spec['pose'][0]
            c=component(name,pos)
            if spec['proxy']:
                assert not c.is_visible() and pkg(c.static_mesh)==spec['source'],name
                assert c.get_collision_enabled()==u.CollisionEnabled.QUERY_AND_PHYSICS,name
                c=component(spec['proxy'],pos)
                assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION,name
                proxies+=1
            if room=='Home' and name=='PR02_121_PickupSlip':
                assert pkg(c.static_mesh)==base+'SM_I03_Receipt'
                assert c.get_owner()==act('Slip') and c.get_editor_property('force_mip_streaming')
            else:
                assert pkg(c.static_mesh)==spec['render'] and spec['render'].startswith(base),name
                assert [pkg(m) for m in c.get_materials()]==spec['mats'],name
            if room=='Station' and name=='PR02_127_DeskPhone':
                assert c.get_owner()==act('Phone') and c.get_owner().get_actor_enable_collision()
                assert not c.is_visible() and c.get_editor_property('hidden_in_game')
                assert prop('Receiver').is_visible() and prop('Cradle').is_visible()
            else:assert c.is_visible(),name
            if spec['follow'] or name in ('CH15_PressedNickel','CH15_ShutterBrass'):
                owner=c.get_owner().get_attach_parent_actor()
                assert owner and owner.get_actor_label()==('Opening_Shutter_Patina' if name!='CH15_PressedNickel' else 'Arrival_Falling_Nickel_Detail'),name
                key=spec['proxy'] or name
                followed[key]=(owner.static_mesh_component,c,vec(c.get_world_location()))
                data.setdefault('following',{})[key]=dict(frames=0,travel_cm=0,error_cm=0,error_deg=0)
                row['following'].append(key)
        row['surfaces']=len(release['changes'])
        row['collisionPairs']=proxies
        row['screenPercentage']=u.SystemLibrary.get_console_variable_float_value('r.ScreenPercentage')
        assert row['screenPercentage']==100,row
        assert (row['surfaces'],proxies)=={'Home':(62,0),'Station':(81,0),'Campus':(451,7)}[room]
        log(('loaded',room,row['surfaces'],proxies,row['screenPercentage']))
        if room=='Campus':
            assert len(row['following'])==3
            for label,ver in [('RP_GatePillar_A','B01'),('RP_GatePillar_B','A03')]:
                assert meshes[label].static_mesh.get_name()=='SM_CH_GatePillar_'+ver
        else:
            row['hand']=hand().get_skeletal_mesh_asset().get_path_name()
            assert row['hand'].startswith(base+('SK_FP13_Home.' if room=='Home' else 'SK_FP09_Mercer.'))
            for key in (['Receiver','Cradle','HomeFrame','HomeLeaf','HomeKnob'] if room=='Home' else ['Receiver','Cradle']):
                assert prop(key).static_mesh.get_path_name().startswith(base),key
        save()
        return
    proxies=0
    for aid,spec in release['changes'].items():
        pos=spec['pose'][0]
        c=component(spec['label'],pos)
        if spec['proxy']:
            assert pkg(c.static_mesh)==spec['source'] and not c.is_visible(),spec['label']
            assert c.get_collision_enabled()==u.CollisionEnabled.QUERY_AND_PHYSICS,spec['label']
            c=component(spec['proxy'],pos)
            proxies+=1
        if spec['source']!=spec['render']:
            assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION,spec['label']
        covered=release['fittings'].get(aid,{}).get('cover',False)
        assert c.is_visible()==(not covered) and pkg(c.static_mesh)==spec['render'],spec['label']
        assert [pkg(m) for m in c.get_materials()]==spec['mats'],spec['label']
    row['fittings']=[]
    for spec in release['fittings'].values():
        name=spec['label']
        pos=spec['pose'][0]
        original=component(spec['actorLabel'],pos)
        c=component(name,pos)
        assert pkg(original.static_mesh)==spec['source'] and original.is_visible()==(not spec['cover']),name
        assert str(original.get_collision_profile_name())==spec['profile'],name
        assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION and c.is_visible(),name
        assert pkg(c.static_mesh)==spec['mesh'] and [pkg(m) for m in c.get_materials()]==spec['mats'],name
        if spec['follow']:
            assert c.get_owner().get_attach_parent_actor()==original.get_owner(),name
            followed[name]=(original,c,vec(original.get_world_location()))
            data.setdefault('following',{})[name]=dict(frames=0,travel_cm=0,error_cm=0,error_deg=0)
        row['fittings'].append(name)
    assert len(row['fittings'])==3
    row['surfaces']=len(release['changes'])
    row['collisionPairs']=proxies
    row['screenPercentage']=u.SystemLibrary.get_console_variable_float_value('r.ScreenPercentage')
    assert row['screenPercentage']==100,row
    log(('ART15',room,row['surfaces'],proxies,row['screenPercentage']))
    assert proxies==(94 if room=='Campus' else 0)
    sets=manifest['additions']
    for label,pkg in sets.items():
        c=meshes[label]
        assert c.static_mesh.get_path_name().split('.')[0]==pkg
        assert c.is_visible() and c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
        assert all(c.get_materials())
        if label not in ('CH14_South','CH14_Ward','CH14_Grounds'):
            assert all(m.get_path_name().startswith(base+'Surfaces/M_CH14_') for m in c.get_materials())
    row['sets']=sets
    row['replaced']=sum(1 for k,c in meshes.items() if not k.startswith('CH14_') and c.static_mesh.get_path_name().startswith(base))
    assert row['replaced']==manifest['replaced'],row
    if room=='Campus':
        for label,ver in [('RP_GatePillar_A','B01'),('RP_GatePillar_B','A03')]:
            assert meshes[label].static_mesh.get_name()=='SM_CH_GatePillar_'+ver
        return
    if room=='Home':
        assert act('Slip').static_mesh_component.get_editor_property('force_mip_streaming')
    row['hand']=hand().get_skeletal_mesh_asset().get_path_name()
    assert row['hand'].startswith(base+('SK_FP13_Home.' if room=='Home' else 'SK_FP09_Mercer.'))
    for key in (['Receiver','Cradle','HomeFrame','HomeLeaf','HomeKnob'] if room=='Home' else ['Receiver','Cradle']):
        assert prop(key).static_mesh.get_path_name().startswith(base),key
    save()

def room_photo(label,details=()):
    cam,=[c for c in G.get_all_actors_of_class(game,u.CameraActor) if c.get_actor_label()=='PR02_'+label]
    pc.set_view_target_with_blend(cam,0.)
    yield from settle(1.8)
    yield from shot(label)
    if details:
        # Only move the PIE camera copy. Never modify the editor world or teleport the pawn.
        assert 'UEDPIE_' in cam.get_path_name()
        original=(cam.get_actor_location(),cam.get_actor_rotation())
        root_component=cam.get_editor_property('root_component')
        mobility=root_component.get_editor_property('mobility')
        if mobility!=u.ComponentMobility.MOVABLE:root_component.set_mobility(u.ComponentMobility.MOVABLE)
        try:
            for key,eye,target in details:
                turn=u.MathLibrary.find_look_at_rotation(V(*eye),V(*target))
                cam.set_actor_location_and_rotation(V(*eye),turn,False,True)
                yield from settle(1.6)
                assert math.dist(vec(G.get_player_camera_manager(game,0).get_camera_location()),eye)<.1,key
                yield from shot(key)
        finally:
            cam.set_actor_location_and_rotation(*original,False,True)
            if mobility!=u.ComponentMobility.MOVABLE:root_component.set_mobility(mobility)
    pc.set_view_target_with_blend(pawn,0.)
    yield from settle(.5)

def campus():
    mode=G.get_game_mode(game)
    def stage(i):
        observed=mode.get_editor_property('stage')
        data.setdefault('stages',[]).append(observed)
        assert observed==i,(observed,i)
        save()
    def approach(x,y):
        until=clock()+32
        while True:
            p=pawn.get_actor_location()
            dx,dy=x-p.x,y-p.y
            dist=math.hypot(dx,dy)
            if dist<20:break
            assert p.z>0 and clock()<until,(x,y,p)
            pc.set_control_rotation(u.Rotator(yaw=math.degrees(math.atan2(dy,dx)),pitch=-4))
            pawn.add_movement_input(V(dx/dist,dy/dist,0),min(1,max(.09,dist/118)),False)
            yield
        yield from settle(.35)
        data['path'].append([game.get_name(),[x,y],vec(pawn.get_actor_location())])
    yield from face(90,7)
    yield from settle(1.8)
    yield from shot('Campus_Gate')
    yield from approach(0,-6380)
    stage(0)
    yield from face(90,-8)
    yield from press()
    stage(1)
    yield from approach(0,-5660)
    yield from face(90,7)
    yield from settle(.9)
    yield from shot('Campus_Walk')
    for point in [(0,-4200),(0,-2000),(-600,-580),(-1090,0)]:
        yield from approach(*point)
    yield from face(67,12)
    yield from settle(1)
    yield from shot('Courtyard')
    for point in [(-2830,0),(-3880,0),(-4360,13)]:yield from approach(*point)
    stage(2)
    yield from face(-90,-4)
    yield from settle(.55)
    yield from shot('Shutter')
    yield from press(after=6.9)
    stage(4)
    yield from approach(-4360,-406)
    yield from face(-159,-9)
    yield from settle(.9)
    yield from shot('Clinic')
    yield from face(-109,-17)
    cmd('slomo 0.16')
    yield from settle(.03)
    yield from press('E',.09,.464)
    stage(5)
    tray,=[c for c in pawn.get_components_by_class(u.SkeletalMeshComponent) if c.get_name()=='TrayHand']
    assert ('/Art16/SK_FP08_Mercer.' if art16 else '/Art14/SK_FP08_Mercer.') in tray.get_skeletal_mesh_asset().get_path_name()
    assert tray.is_visible() and tray.get_morph_target('Paper')>.84
    yield from shot('Tray')
    cmd('slomo 1')
    yield from settle(3.72)
    stage(6)
    for key,distance in [('CH15_ShutterBrass',203.9),('CH15_PressedNickel',90)]:
        result=data['following'][key]
        assert result['frames']>40 and result['travel_cm']>distance,(key,result)
    if art16:
        leaf,=[v for k,v in data['following'].items() if k.startswith('CH16_')]
        assert leaf['travel_cm']>203.9 and leaf['frames']>40,leaf
    followed.clear()

def play():
    global game,pc,pawn,trace
    if art14:
        data['initial_boost']=u.SystemLibrary.get_console_variable_float_value('r.Streaming.Boost')
    if '-art14campus' in flags:
        assert ed.get_editor_world().get_name()=='L_Asylum_Arrival_01'
        levels.editor_request_begin_play()
        yield from connect('Campus')
        yield from campus()
        levels.editor_request_end_play()
        while ed.get_game_world():yield
        data['complete']=True
        return
    assert not ed.get_game_world() and ed.get_editor_world().get_name()=='L_PR02_MercerHome'
    u.SystemLibrary.execute_console_command(ed.get_editor_world(),'Editor.AsyncAssetCompilationFinishAll')
    levels.editor_request_begin_play()
    yield from connect('Home')
    cmd('t.MaxFPS 60')
    if detail:
        yield from walk(-6810,0.)
        yield from face(0.,-24.)
        yield from press(after=1.12)
        yield from shot('Table')
        yield from press(after=3.3)
        state('after cup','eighth',True)
        yield from perform('Slip')
        state('read','packed',True,True)
        assert not act('Slip').static_mesh_component.get_editor_property('force_mip_streaming')
        levels.editor_request_end_play()
        while ed.get_game_world():yield
        data['complete']=True
        return
    if close:
        yield from room_photo('Home_03_Kitchen',[
            ('Range',(-6204,-135,-5860),(-6160,-304,-5895)),
            ('ColdStore',(-6202,-247,-5884),(-6057,-283,-5906)),
            ('Appliances',(-6152,-100,-5874),(-6029,-264,-5903)),
            ('Basin',(-6074,-52,-5836),(-6009,-32,-5925)),
            ('TapSet',(-6123,-69,-5862),(-6008,-31,-5904))])
        if only_kitchen:
            state('kitchen inspection','breakfast')
            levels.editor_request_end_play()
            while ed.get_game_world():yield
            data['complete']=True
            return
        yield from walk(-6810,0.)
        yield from face(0.,-24.)
        yield from press(after=1.12)
        yield from press(after=3.25)
        state('after cup','eighth',True)
        yield from press(after=5.95)
        state('packed','packed',True,True)
        yield from press()
        state('stood up','packed',False,True)
        yield from walk(-7322,180.)
        yield from press(after=.14)
    else:
        if art14:
            for label in ('Home_01_Morning','Home_03_Kitchen','Home_06_Living'):yield from room_photo(label)
        yield from press()
        state('far blocked','breakfast')
        yield from walk(-6810,0.)
        yield from face(0.,-24.)
        yield from press(after=1.12)
        state('at table','breakfast',True)
        if art14:yield from shot('Table')
        yield from press('Q')
        state('cancel','breakfast')
        yield from press(after=1.12)
        yield from perform('Cup')
        state('cup','eighth',True)
        assert abs(act('Cup').get_actor_location().y+17)<.05
        yield from perform('Slip')
        state('packed','packed',True,True)
        assert act('Slip').get_editor_property('hidden')
        yield from press()
        state('stood up','packed',False,True)
        yield from walk(-269,-90.,1)
        yield from face(-42.,-29.)
        yield from perform('Phone')
        state('home phone optional','packed',False,True)
        yield from walk(0,90.,1)
        yield from walk(-7322,180.)
        yield from perform('Door')
    game=pc=pawn=None
    yield from connect('Station')
    state('travel with slip','call',False,True)
    if art14:
        for label in ('Station_01_SignOut','Station_03_Records'):yield from room_photo(label)
        yield from room_photo('Station_06_Waiting',[
            ('WaterStation',(-7110,2370,-5878),(-7302,2453,-5920)),
            ('ReceiverBank',(-6324,2230,-5860),(-6125,2197,-5900)),
            ('Carriage',(-6292,1870,-5866),(-6210,1894,-5896))] if close else [])
    yield from walk(-6734,0.)
    yield from face(-16.,-23.)
    distance=math.dist(vec(pawn.get_actor_location())[:2],vec(act('Phone').get_actor_location())[:2])
    log(('station phone distance cm',distance))
    assert distance<190.,distance
    if art16:
        target=act('Phone')
        receiver=prop('Receiver')
        origin=vec(target.get_actor_location())
        seat=vec(receiver.get_world_location())
        assert math.dist(seat,[*origin[:2],origin[2]+4.23])<.02
        assert receiver.is_visible() and prop('Cradle').is_visible() and prop('PhoneCord').get_instance_count()==64
        capture=dict(poses=data['traces']['Phone']['poses'],rest=origin,rotation=rot(target.get_actor_rotation()),
            frames=[],correctives=data['traces']['Phone']['correctives'],load=[])
        data['traces']['StationPhone']=capture
        trace=('StationPhone',receiver,capture['poses'])
        cmd('slomo 0.32')
        yield from settle(.038)
        cmd('Input.+key E')
        yield from settle(.30)
        assert math.dist(vec(receiver.get_world_location()),seat)<.02
        capture['mesh']=hand().get_skeletal_mesh_asset().get_name()
        assert capture['mesh']=='SK_FP13_Home'
        yield from settle(.738)
        assert receiver.is_visible() and hand().is_visible() and hand().get_morph_target('Phone')>.97
        assert hand().get_morph_target('PhonePressure')>.4
        yield from shot('StationAnswer')
        cmd('Input.-key E')
        yield from settle(2.0)
        trace=None
        cmd('slomo 1')
        yield from settle(.34)
        assert len(capture['frames'])==len(capture['load']) and len(capture['frames'])>50
        assert math.dist(vec(receiver.get_world_location()),seat)<.02
        assert hand().get_skeletal_mesh_asset().get_name()=='SK_FP09_Mercer' and not hand().is_visible()
        assert receiver.is_visible() and prop('Cradle').is_visible() and prop('PhoneCord').get_instance_count()==64
    else:yield from press(duration=1.12,after=2.15)
    state('station report heard','report',False,True)
    assert not act('Phone').get_editor_property('hidden') and prop('Receiver').is_visible()==art16
    yield from face(0.,-24.)
    yield from press()
    state('inspect log','report',True,True)
    yield from press(after=1.2)
    state('signed','signed',True,True)
    if art14:
        yield from shot('Signed')
        yield from press()
        state('leave desk','signed',False,True)
        yield from walk(-7310,180.)
        yield from press(after=.14)
        game=pc=pawn=None
        yield from connect('Campus')
        yield from campus()
    levels.editor_request_end_play()
    while ed.get_game_world():yield
    data['complete']=True

def tick(dt):
    try:
        if clock()-start>(760 if art16 else 530):raise TimeoutError('PIE exceeded time limit')
        sample()
        next(flow)
        return
    except StopIteration:
        if art14:
            data['restored_boost']=u.SystemLibrary.get_console_variable_float_value('r.Streaming.Boost')
            if data['initial_boost']!=data['restored_boost']:
                data.update(complete=False,error='Streaming boost not restored after PIE')
        if data.get('complete'):log('PLAY_OK')
    except Exception:
        data['error']=traceback.format_exc()
        u.log_error(('ART16' if art16 else 'ART14' if art14 else 'FP13')+' FAILED '+data['error'])
        if ed.get_game_world():levels.editor_request_end_play()
    u.unregister_slate_post_tick_callback(handle)
    save()
    u.EditorPythonScripting.set_keep_python_script_alive(False)
log('OUT '+str(out))
flow=play()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
