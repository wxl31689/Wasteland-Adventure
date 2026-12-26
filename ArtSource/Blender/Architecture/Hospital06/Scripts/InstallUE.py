"""Cedar Hollow architectural visual installation. Guarded by the pre-install SHA-256 of the playable level."""
from pathlib import Path
import unreal as u
import json,hashlib,math,copy,time
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
baseout=root/'Saved/Verification/Hospital06'
out=baseout/time.strftime('UE_%Y%m%d_%H%M%S')
out.mkdir(parents=True,exist_ok=False)
pack=root/'ArtSource/Blender/Architecture/Hospital06'
src=pack/'Exports'
base='/Game/BenRenZaiChang/CedarHollow/Architecture/Hospital06'
ed=u.EditorAssetLibrary
models=json.loads((src/'Hospital06.json').read_bytes())['meshes']
assert len(models)==19 and all((pack/'Renders'/(name+'.png')).is_file() for name in ('South','Clock','Court','West'))
oldsha='BB093D27BEA3ABDABC09018B68FEC8D6B9DF1C9EEC2A2926551FEC55D74A56C9'
source='/Game/Maps/Asylum/L_Asylum_Arrival_01'
disk=root/'Content/Maps/Asylum/L_Asylum_Arrival_01.umap'

actors=u.get_editor_subsystem(u.EditorActorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
V=u.Vector
Q=u.GeometryScript_MeshQueries
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def v(p):return [round(x,6) for x in (p.x,p.y,p.z)]
def rot(p):return [round(x,6) for x in (p.pitch,p.yaw,p.roll)]
def trans(a):return [v(a.get_actor_location()),rot(a.get_actor_rotation()),v(a.get_actor_scale3d())]
def g(o,k):return o.get_editor_property(k)
def setp(o,**kv):
    for k,val in kv.items():o.set_editor_property(k,val)
    return o
def path(o):return o.get_path_name() if o else None
def dump(n,data):
    with (out/n).open('x',encoding='utf8') as f:json.dump(data,f,ensure_ascii=False,indent=1 if n.endswith('.json') else None,default=str)
def read(n):return json.loads((out/n).read_text(encoding='utf8'))
def allactors(world):return u.GameplayStatics.get_all_actors_of_class(world,u.Actor)
def one(world,label):
    a=[a for a in allactors(world) if a.get_actor_label()==label]
    assert len(a)==1,(label,len(a))
    return a[0]
def snapshot(w):
    data={}
    for a in allactors(w):
        rec=dict(label=a.get_actor_label(),cls=a.get_class().get_name(),folder=str(a.get_folder_path()),
                 pose=trans(a),hidden=g(a,'hidden'),tags=list(map(str,g(a,'tags'))),meshes={},parent=path(a.get_attach_parent_actor()))
        for c in a.get_components_by_class(u.StaticMeshComponent):
            rec['meshes'][c.get_name()]=dict(mesh=path(c.static_mesh),materials=[path(m) for m in c.get_materials()],
                 overrides=[path(m) for m in g(c,'override_materials')],world=[v(c.get_world_location()),rot(c.get_world_rotation()),v(c.get_world_scale())],
                 visible=c.is_visible(),profile=str(c.get_collision_profile_name()),enabled=str(c.get_collision_enabled()),
                 pawn=str(c.get_collision_response_to_channel(u.CollisionChannel.ECC_PAWN)),overlaps=g(c,'generate_overlap_events'))
        data[a.get_name()]=rec
    return data


mes=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
def asset(p):return u.load_asset(p) if ed.does_asset_exist(p) else None
tools=u.AssetToolsHelpers.get_asset_tools()
me=u.MaterialEditingLibrary
def fetch(name,ext,options=None):
    path=base+'/'+name
    if not asset(path):
        job=setp(u.AssetImportTask(),filename=str((src if ext=='fbx' else pack/'Textures')/(name+'.'+ext)),destination_path=base,
            destination_name=name,automated=True,save=True,replace_existing=False)
        if options:setp(job,options=options)
        tools.import_asset_tasks([job])
    t=asset(path)
    assert t,path
    return t
def create(label,cls,factory):
    return asset(base+'/'+label) or tools.create_asset(label,base,cls,factory())

def surfaces():
    instances={};logs={}
    for name in ('Clay','Ashlar','Cast','Iron','Pane'):
        tex={}
        for key,codec,sampler in [('BaseColor','DEFAULT','COLOR'),('Normal_DX','NORMALMAP','NORMAL'),('ORM','MASKS','MASKS')]:
            t=fetch('T_CH06_'+name+'_'+key,'png')
            setp(t,compression_settings=getattr(u.TextureCompressionSettings,'TC_'+codec),srgb=(key=='BaseColor'),flip_green_channel=False)
            ed.save_loaded_asset(t,False)
            tex[key]=(t,sampler)
            logs[t.get_name()]=[path(t),t.blueprint_get_size_x(),t.blueprint_get_size_y(),str(g(t,'compression_settings')),g(t,'srgb')]
        if name=='Clay':
            mat=asset(base+'/M_CH06_Surface')
            if not mat:
                mat=create('M_CH06_Surface',u.Material,u.MaterialFactoryNew)
                def node(kind,x,y,**args):return setp(me.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,y),**args)
                def wire(n,pin,to,input):assert me.connect_material_expressions(n,pin,to,input)
                def output(n,pin,ch=''):assert me.connect_material_property(n,ch,getattr(u.MaterialProperty,'MP_'+pin))
                uv=node('TextureCoordinate',-1300,-165,coordinate_index=0)
                samples={}
                for i,(key,(t,sampler)) in enumerate(tex.items()):
                    n=node('TextureSampleParameter2D',-905,i*370-550,texture=t,
                      sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+sampler),parameter_name=u.Name(key))
                    wire(uv,'',n,'UVs')
                    samples[key]=n
                color=node('Multiply',-330,-450)
                wire(samples['BaseColor'],'RGB',color,'A');wire(node('VertexColor',-620,-780),'RGB',color,'B')
                output(color,'BASE_COLOR')
                output(samples['Normal_DX'],'NORMAL')
                for ch,pin in [('R','AMBIENT_OCCLUSION'),('G','ROUGHNESS'),('B','METALLIC')]:
                    output(samples['ORM'],pin,ch)
                me.recompile_material(mat)
                assert ed.save_loaded_asset(mat,False)
        mi=create('MI_CH06_'+name,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew)
        me.set_material_instance_parent(mi,mat)
        for key,(t,sampler) in tex.items():
            assert me.set_material_instance_texture_parameter_value(mi,u.Name(key),t)
        me.update_material_instance(mi)
        assert ed.save_loaded_asset(mi,False)
        instances[name]=mi
    dump('Textures.json',logs)
    return instances
def installmesh(key,row):
    opts=setp(u.FbxImportUI(),automated_import_should_detect_type=False,import_mesh=True,
        mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_as_skeletal=False,
        import_materials=False,import_textures=False,import_animations=False)
    setp(opts,static_mesh_import_data=setp(g(opts,'static_mesh_import_data'),
        auto_generate_collision=False,remove_degenerates=False,combine_meshes=True,generate_lightmap_u_vs=False,
        build_nanite=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,
        vertex_color_import_option=u.VertexColorImportOption.REPLACE,convert_scene=True,
        convert_scene_unit=False,import_uniform_scale=100.0))
    sm=fetch(key,'fbx',opts)
    lod=mes.get_lod_build_settings(sm,0)
    setp(lod,generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=True,
        use_full_precision_u_vs=True,use_high_precision_tangent_basis=True,remove_degenerates=False)
    mes.set_lod_build_settings(sm,0,lod)
    slots=[str(g(m,'material_slot_name')) for m in g(sm,'static_materials')]
    u.log('HOSPITAL06 import '+key+' '+str(slots))
    names=[n.removeprefix('M_CH06_') for n in slots]
    assert sorted(names)==sorted(row['slots']),(slots,row)
    for i,n in enumerate(names):sm.set_material(i,surfaces_by_name[n])
    setp(sm,light_map_coordinate_index=0)
    ed.save_loaded_asset(sm,False)
    bb=sm.get_bounding_box()
    data=dict(lo=v(bb.min),hi=v(bb.max),triangles=sm.get_num_triangles(0),slots=slots,
        materials=[path(sm.get_material(i)) for i in range(len(names))],uv=mes.get_num_uv_channels(sm,0),
        simple=mes.get_simple_collision_count(sm),convex=mes.get_convex_collision_count(sm))
    dump(key+'.json',data)
    assert data['simple']==data['convex']==0 and data['uv']==1
    assert data['triangles']==row['triangles'],(data,row)
    for k in ('lo','hi'):assert math.dist(data[k],row[k])<.025,(key,k,data[k],row[k])
    return sm
def dyn(sm):
    readlod=setp(u.GeometryScriptMeshReadLOD(),lod_type=u.GeometryScriptLODType.SOURCE_MODEL)
    d=u.DynamicMesh()
    _,s=u.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm,d,u.GeometryScriptCopyMeshFromAssetOptions(),readlod)
    assert 'SUCCESS' in str(s),s
    return d

def without_belfry(world):
    # Approach.py's tube() appended the clock, hands and hip-roof struts to the gate fittings.
    a=one(world,'GateArt_Fittings_Patina_Detail')
    c=a.static_mesh_component
    old=c.static_mesh
    assert old.get_name()=='SM_GateArt_Fittings_Patina_Detail'
    assert trans(a)[1:]==[[0,0,0],[1,1,1]]
    assert not g(a,'tags') and c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
    assert [m.get_name() for m in c.get_materials()]==['MI_CH_Mask_GateArt_Fittings_Patina_Detail']
    offset=v(c.get_world_location())
    d=dyn(old)
    def high_ids(d):
        high=set()
        for i in range(d.get_vertex_count()):
            p=Q.get_vertex_position(d,i)[0]
            x,y,z=[r+l for r,l in zip(v(p),offset)]
            if z>2000:
                assert abs(x)<530 and 1500<y<1890 and 2050<z<2770,(x,y,z)
                high.add(i)
            else:assert z<600,z
        return high
    high=high_ids(d)
    count=d.get_triangle_count()
    selected=[]
    for i in range(count):
        t=Q.get_triangle_indices(d,i)[0]
        n=sum(j in high for j in (t.x,t.y,t.z))
        assert n in (0,3)
        if n:selected.append(i)
    u.log('HOSPITAL06 LEGACY '+str([count,len(selected),len(high)]))
    assert len(selected)==(2*21+1+48+2)*9*2
    for i in reversed(selected):u.GeometryScript_MeshEdits.delete_triangle_from_mesh(d,i,True)
    assert d.get_triangle_count()==count-len(selected)
    key=base+'/SM_CH06_FittingsRetained'
    assert not ed.does_asset_exist(key)
    opts=setp(u.GeometryScriptCreateNewStaticMeshAssetOptions(),enable_collision=False,
        collision_mode=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE,enable_nanite=False,
        enable_recompute_normals=True,enable_recompute_tangents=True)
    replacement,result=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(d,key,opts)
    assert replacement and replacement.get_num_triangles(0)==count-len(selected),result
    replacement.set_material(0,old.get_material(0))
    assert ed.save_loaded_asset(replacement,False)
    dd=dyn(replacement)
    assert not high_ids(dd) and dd.get_triangle_count()==count-len(selected)
    # Round-tripped triangle positions below the belfry must be identical.
    def surface(d,ids):
        verts=[v(Q.get_vertex_position(d,i)[0]) for i in range(d.get_vertex_count())]
        h=hashlib.sha256()
        tris=[]
        for i in ids:
            t=Q.get_triangle_indices(d,i)[0]
            tri=sorted([verts[k] for k in (t.x,t.y,t.z)])
            tris.append(str(tri))
        for t in sorted(tris):h.update(t.encode())
        return h.hexdigest()
    ref=surface(dyn(old),sorted(set(range(count))-set(selected)))
    current=surface(dd,range(dd.get_triangle_count()))
    assert current==ref,(current,ref)
    a.modify();c.modify()
    c.set_static_mesh(replacement)
    assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
    mist=one(world,'Hill mist')
    fog=mist.get_component_by_class(u.ExponentialHeightFogComponent)
    density=g(fog,'fog_density')
    assert abs(density-.124)<.001
    mist.modify();fog.modify()
    setp(fog,fog_density=.046)
    dump('Cleanup.json',dict(source=path(old),dest=path(replacement),before=count,removed=len(selected),
        remaining=count-len(selected),triangles_sha=ref,mist_before=density,mist_after=g(fog,'fog_density')))
    return a.get_name(),path(replacement)

retire=('Campus_Main_Glass_Detail Campus_Main_Patina_Detail Campus_Main_Stone_Detail '
        'Arrival_ClockBay_Lime_Detail Arrival_ClockBay_Stone_Detail Arrival_DarkWindows_Rain_Detail '
        'Arrival_Dial_Ink_Detail Arrival_Dial_Iron_Detail Arrival_Drain_Iron_Detail Arrival_Ledge_Stone_Detail '
        'Arrival_Portico_Stone_Detail Arrival_Recess_Ink_Detail Arrival_Runoff_Ink_Detail Arrival_Sash_Patina_Detail '
        'Arrival_Soot_Ink_Detail Arrival_Surround_Lime_Detail GateArt_Belfry_Ink_Detail GateArt_Belfry_Lime_Detail '
        'GateArt_Belfry_Patina_Detail GateArt_Belfry_Stone_Detail').split()
assert sha(disk)==oldsha
world=editor.get_editor_world()
assert path(world).split('.')[0]==source
before=snapshot(world)
dump('Original.json',before)
assert len(before)==608
for label in retire:
    actor=one(world,label)
    assert not g(actor,'tags') and actor.static_mesh_component.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION,label
u.SystemLibrary.execute_console_command(world,'Interchange.FeatureFlags.Import.FBX 0')
surfaces_by_name=surfaces()
meshes={k:installmesh(k,row) for k,row in models.items()}
for label in retire:
    a=one(world,label)
    a.static_mesh_component.set_visibility(False,False)
    a.set_actor_hidden_in_game(True)
for k,sm in meshes.items():
    row=models[k]
    a=actors.spawn_actor_from_class(u.StaticMeshActor,V(*row['pivot']),u.Rotator())
    a.set_actor_label(k[3:]);a.set_folder_path('Campus/CedarHollow/'+row['group'])
    c=a.static_mesh_component
    c.set_static_mesh(sm)
    c.set_collision_profile_name(u.Name('NoCollision'))
    c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    setp(c,generate_overlap_events=False)
    assert trans(a)==[row['pivot'],[0,0,0],[1,1,1]],(k,trans(a))
fit_id,fit_path=without_belfry(world)
after=snapshot(world)
dump('Placed.json',after)
assert len(after)==627
for key,x in before.items():
    ref=copy.deepcopy(x)
    if ref['label'] in retire:
        ref['hidden']=True
        ref['meshes']['StaticMeshComponent0']['visible']=False
    if key==fit_id:ref['meshes']['StaticMeshComponent0']['mesh']=fit_path
    assert ref==after[key],(key,x['label'])
assert sha(disk)==oldsha and path(editor.get_editor_world()).split('.')[0]==source
editor.set_level_viewport_camera_info(V(0,-5360,166),u.Rotator(yaw=90,pitch=9))
assert levels.save_current_level() and sha(disk)!=oldsha
assert levels.load_level('/Game/Maps/Prologue/Rooms02/L_PR02_MercerHome')
assert levels.load_level(source)
world=editor.get_editor_world()
reloaded=snapshot(world)
dump('Reloaded.json',reloaded)
assert after==reloaded,[(k,q['label']) for k,q in after.items() if reloaded.get(k)!=q][:8]
dump('Install.json',dict(source=oldsha,installed=sha(disk),added=list(meshes),hidden=retire,actors=len(reloaded)))
u.log('HOSPITAL06 INSTALLED '+sha(disk))
import traceback
result=dict(path=[],shots=[],stages=[],poses={},model_checks={},map_sha=sha(disk))
start=time.monotonic()
art=True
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
    if art:
        # A 12-frame hold can outlast the reply at low frame rates.
        down=now
        for i in range(12):
            yield
            if i>=1 and now-down>=.16:break
    else:
        for i in range(12):yield
    command('Input.-key '+key)
    yield from pause(.4)
    u.log('ARRIVAL up '+key+' at '+str(now))

def shot_fixed(label,yaw,pitch,xyz=None):
    mgr=u.GameplayStatics.get_player_camera_manager(game,0)
    cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(game,u.CameraActor)
             if a.get_actor_label()=='IN_Overview')
    comp=cam.get_component_by_class(u.CameraComponent)
    comp.set_mobility(u.ComponentMobility.MOVABLE)
    fov={'South':58,'Clock':39,'Entry':64,'Reference':84,'FromGate':83,'Oblique':69,'Canopy':65,'Court':79,'Approach':72,'West':75,'East':77,'Link':78}.get(label,80)
    comp.set_field_of_view(fov)
    if not xyz:
        p=mgr.get_camera_location()
        anchors=[(0,-6840),(-348,-6454),(-348,-6454),(0,-6650),(0,-6650),(0,-6650),
                 (0,-5674),(-199,-1815),(-489,-789),(-1111,-212),(-1111,-212)]
        xyz=(*anchors[frames.index(label)],round(p.z))
    def place(pos):
        cam.set_actor_location_and_rotation(u.Vector(*pos),u.Rotator(yaw=yaw,pitch=pitch),False,True)
    place(xyz)
    # A detached camera no longer inherits the character's OwnerNoSee filter.
    # Mirror only that flag for the player's body during the fixed shot.
    body=pawn.mesh
    restore=body.is_visible() and body.get_editor_property('owner_no_see')
    if restore:body.set_visibility(False,False)
    u.log('ART02 camera '+label+' OwnerNoSee='+str(restore))
    pc.set_view_target_with_blend(cam,0.)
    yield from pause(1.9)
    p=mgr.get_camera_location()
    rot=mgr.get_camera_rotation()
    result['poses'][label]=[round(v,3) for v in (p.x,p.y,p.z,rot.yaw,rot.pitch,mgr.get_fov_angle())]
    assert math.dist([p.x,p.y,p.z],xyz)<.1,(label,p,xyz)
    command('HighResShot 1920x1080 filename='+(out/(label+'.png')).as_posix())
    result['shots'].append(label)
    yield from pause(.65)
    pc.set_view_target_with_blend(pawn,0.)
    if restore:body.set_visibility(True,False)
    yield from pause(.2)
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
    command('r.ScreenPercentage 100')
    command('r.MaxAnisotropy 8')
    command('r.DynamicRes.OperationMode 0')
    command('sg.TextureQuality 2')
    yield from pause(3)
    stage(0)
    result.update(pawn=pawn.get_class().get_name(),mode=mode.get_class().get_name())
    for key,row in models.items():
        a=one(game,key[3:])
        c=a.static_mesh_component
        mats=[m.get_name() for m in c.get_materials()]
        assert c.static_mesh.get_name()==key and c.is_visible() and not g(a,'hidden')
        assert sorted(mats)==sorted(['MI_CH06_'+s for s in row['slots']]),(key,mats)
        assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
        assert math.dist(v(a.get_actor_location()),row['pivot'])<.02
        result['model_checks'][key]=mats
    for label in retire:assert g(one(game,label),'hidden'),label
    fog=one(game,'Hill mist').get_component_by_class(u.ExponentialHeightFogComponent)
    result['fog']=g(fog,'fog_density')
    u.log('HOSPITAL06 PLAY '+str(out))
    yield from shot_fixed('FromGate',90,5,(0,-6840,164))
    yield from shot_fixed('Reference',90,10.5,(0,-6780,93))
    yield from walk(0,-6390)
    yield from press('E')
    stage(1)
    yield from walk(0,-5660)
    yield from shot_fixed('South',90,9,(0,-5520,168))
    yield from shot_fixed('Approach',90,12,(0,-3820,171))
    yield from walk(-95,-3260)
    yield from walk(-200,-1800)
    yield from shot_fixed('Court',69,20,(-2070,-1580,650))
    yield from shot_fixed('Clock',69,28,(-1170,-1370,829))
    yield from shot_fixed('East',2,6,(1250,-128,166))
    yield from shot_fixed('Entry',111,9,(583,277,171))
    yield from shot_fixed('Link',124,5,(-2010,626,175))
    yield from shot_fixed('Oblique',106,12,(1800,-2570,1075))
    yield from shot_fixed('Canopy',90,10,(0,-3160,291))
    yield from walk(-634,-721)
    assert mode.get_editor_property('at_banyan')
    yield from walk(-1120,-202)
    yield from shot_fixed('West',161,5,(-1350,-435,167))
    yield from walk(-2260,0)
    yield from walk(-2930,0)
    stage(2)
    yield from walk(-3880,0)
    yield from walk(-4360,-100)
    pc.set_control_rotation(u.Rotator(yaw=-90,pitch=0))
    yield from pause(.7)
    stage(2)
    result['door']=str(pawn.get_actor_location())
    assert all((out/(s+'.png')).is_file() for s in result['shots'])
    u.log('HOSPITAL06 WALK_OK '+str(result['stages']))
def finish(error=None):
    u.unregister_slate_post_tick_callback(handle)
    result['error']=error
    (out/'Walk.json').write_text(json.dumps(result,indent=2))
    (u.log_error if error else u.log)('HOSPITAL06 RESULT '+str(error))
    levels.editor_request_end_play()
    u.EditorPythonScripting.set_keep_python_script_alive(False)

def tick(dt):
    global game,pc,pawn,mode,now
    try:
        if time.monotonic()-start>840:raise TimeoutError()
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
