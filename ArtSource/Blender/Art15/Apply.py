"""Install the reviewed Art15 set once. Old blocking geometry stays live as collision.
All visual counterparts are explicitly non-colliding. Recheck every actor after saving and reloading."""
from pathlib import Path
import sys,json,math
import unreal as u
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src.parent/'Art14/Scripts'))
from Survey import snap,levels,scenes
from ImportUE import root,sha,read,file,load,measure,MS
out=root/'Saved/Verification/Art15'
models=read(out/'Imported.json')
shaders=read(out/'Finish.json')
census=read(out/'Census.json')
pos=read(out/'Positions.json')
for n,r in read(out/'Basis.json').items():
    assert models[n]['hash']==r['hash'] and r['after']['bad']==0,n
assert len(models)==192 and len(shaders)==23 and models.keys()==pos.keys()
for k,r in models.items():
    assert sha(file(r['path']))==r['hash']==pos[k]['asset'] and pos[k]['mm']<.12,k
for k,r in shaders.items():assert sha(file(r['path']))==r['hash'],k
sub=u.get_editor_subsystem(u.EditorActorSubsystem)
record=out/'Applied.json'
saved=read(record) if record.exists() else {}
maps=read(root/'Tests/Prologue/Art14Maps.json')
def checkpoint():
    tmp=record.with_suffix('.tmp')
    tmp.write_text(json.dumps(saved,indent=1))
    tmp.replace(record)
def near(a,b):return all(math.dist(i,j)<.003 for i,j in zip(a,b))
def plan(room):
    result={}
    for pkg,r in census['items'].items():
        n=r['name']
        if r['kind'] in ('engine','frozen'):continue
        if room=='Campus' and n not in models:continue
        for t in r['instances']:
            if t['map']!=room or t['tags']:continue
            mat=[shaders[p]['path'] if p in shaders else p for p in t['mats']]
            if n not in models and mat==t['mats']:continue
            assert sha(file(pkg))==r['hash'] and all(mat)
            render=models[n]['path'] if n in models else pkg
            if n in models:assert models[n]['original']==pkg
            proxy=render!=pkg and t['profile']!='NoCollision'
            result[t['actor']]=dict(source=pkg,render=render,mats=mat,pose=t['world'],label=t['label'],
                profile=t['profile'],proxy='CH15_'+t['actor'] if proxy else None)
    return result
def single(actor):
    value,=actor['components'].values()
    return value
def audit(original,current,changes):
    added=set(current)-set(original)
    proxies={current[key]['label']:current[key] for key in added}
    assert len(proxies)==len(added)==sum(bool(r['proxy']) for r in changes.values())
    for key,old in original.items():
        row=current[key]
        assert near(row['pose'],old['pose']) and row['components'].keys()==old['components'].keys(),key
        for pin in ('hidden','tags','label','cls'):assert row[pin]==old[pin],(key,pin)
        d=changes.get(key)
        if d:assert old['components']['StaticMeshComponent0']['mesh']==d['source'],key
        for cid,c in old['components'].items():
            got=row['components'][cid]
            assert near(got['world'],c['world']) and got['coll']==c['coll'] and got['profile']==c['profile'],key
            # Tree trunks also own four dedicated TrunkPawn query shapes.
            # Verify all auxiliary components against the original snapshot.
            if not d or cid!='StaticMeshComponent0':
                assert all(got.get(p)==c.get(p) for p in ('visible','mesh','mats')),key
                continue
            assert c['mesh']==d['source'] and near(c['world'],d['pose']) and not row['tags'] and not row['hidden'],key
            if d['proxy']:
                assert not got['visible'] and got['mesh']==c['mesh'] and got['mats']==c['mats'],key
                extra=proxies[d['proxy']]
                got=single(extra)
                assert not extra['hidden'] and not extra['tags'] and near(got['world'],c['world']),key
                assert 'NO_COLLISION' in got['coll'] and got['profile']=='NoCollision',key
            assert got['visible'] and got['mats']==d['mats'] and got['mesh']==d['render'],(key,got,d)
def apply(room):
    path='/Game/Maps/'+scenes[room]
    disk=root/'Content/Maps'/(scenes[room]+'.umap')
    orig=read(out/(room+'.json'))
    before=maps[room]['after']
    assert sha(out/'Before'/disk.name)==before
    assert sha(disk)==saved.get(room,{}).get('after',before)
    changes=plan(room)
    assert len(changes)=={'Campus':348,'Station':69,'Home':50}[room]
    assert levels.load_level(path)
    if room not in saved:
        audit(orig,snap(),{})
        actors={a.get_name():a for a in sub.get_all_level_actors()}
        for key,d in changes.items():
            actor=actors[key]
            assert not actor.tags and actor.get_actor_label()==d['label']
            c=actor.static_mesh_component
            actor.modify()
            c.modify()
            if d['proxy']:
                assert c.get_collision_enabled()==u.CollisionEnabled.QUERY_AND_PHYSICS
                assert not actor.get_attach_parent_actor()
                c.set_visibility(False,False)
                vis=sub.spawn_actor_from_class(u.StaticMeshActor,c.get_world_location(),c.get_world_rotation())
                vis.set_actor_label(d['proxy'])
                vis.set_folder_path('CedarHollow/Art15')
                vis.set_actor_scale3d(c.get_world_scale())
                c=vis.static_mesh_component
                c.set_collision_profile_name('NoCollision')
                c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
                c.set_editor_property('generate_overlap_events',False)
                c.set_mobility(u.ComponentMobility.STATIC)
            if d['render']!=d['source']:
                assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
                assert c.set_static_mesh(load(d['render']))
            for ix,p in enumerate(d['mats']):
                target=load(p)
                if c.get_material(ix)!=target:c.set_material(ix,target)
        audit(orig,snap(),changes)
        assert sha(disk)==before and levels.save_current_level()
        saved[room]=dict(before=before,after=sha(disk),changes=changes,verified=False)
        checkpoint()
        assert levels.load_level(path)
    after=snap()
    audit(orig,after,changes)
    saved[room]['verified']=True
    checkpoint()
    u.log('ART15 verified '+room+' '+str(len(changes)))
for room in ('Campus','Station','Home'):apply(room)
u.log('ART15 APPLY_OK')
