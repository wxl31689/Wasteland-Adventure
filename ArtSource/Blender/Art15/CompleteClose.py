"""Run after Cycles inspection. Import, check the render buffers, then install and reload each affected level."""
import sys,json,math
from pathlib import Path
import unreal as u
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
sys.path.insert(0,str(src.parent/'Art14/Scripts'))
import RegisterClose as reg
from Survey import levels,snap,scenes
from ImportUE import root,sha,file,read,load
work=root/'Saved/Verification/Art15'
report=work/'Fitted.json'
proof=read(report) if report.is_file() else {}
start=read(work/'Applied.json')
sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert len(reg.done)==9
for key,obj in reg.done.items():
    assert obj['hash']==sha(file(obj['path'])) and obj['frames']['bad']==0
def near(p,q):return all(math.dist(a,b)<.003 for a,b in zip(p,q))
def save():
    f=report.with_suffix('.tmp')
    f.write_text(json.dumps(proof,indent=1))
    f.replace(report)
def single(row):return row['components']['StaticMeshComponent0']
def compare(before,now,changes):
    extras=set(now)-set(before)
    assert len(extras)==len(changes)==3
    labels={now[aid]['label']:now[aid] for aid in extras}
    for key,a in before.items():
        cur=now[key]
        assert cur['components'].keys()==a['components'].keys() and near(cur['pose'],a['pose']),key
        for pin in ('cls','hidden','label','tags'):assert a[pin]==cur[pin],(key,pin)
        for cid,c in a['components'].items():
            current=cur['components'][cid]
            assert near(c['world'],current['world']),(key,cid)
            for pin in ('mats','coll','profile','mesh','box','tris'):
                assert c.get(pin)==current.get(pin),(key,cid,pin)
            cover=key in changes and changes[key]['cover'] and cid=='StaticMeshComponent0'
            assert current['visible']==(c['visible'] and not cover),(key,cid)
    actors={o.get_actor_label():o for o in sub.get_all_level_actors() if o.get_actor_label() in labels}
    for key,r in changes.items():
        extra=labels[r['label']]
        vis=single(extra)
        assert vis['mesh']==r['mesh'] and vis['mats']==r['mats'] and vis['visible'] and not extra['hidden'],r
        assert 'NO_COLLISION' in vis['coll'] and vis['profile']=='NoCollision' and not extra['tags'],r
        assert near(vis['world'],single(now[key])['world']),(key,vis['world'],single(now[key])['world'])
        owner=actors[r['label']].get_attach_parent_actor()
        if r['follow']:assert owner and owner.get_name()==key,r
        else:assert not owner,r
def install(room):
    level='/Game/Maps/'+scenes[room]
    disk=root/'Content/Maps'/(scenes[room]+'.umap')
    raw=work/('BeforeClose_'+room+'.json')
    old=start[room]['after']
    assert sha(work/'PreFit'/disk.name)==old
    assert sha(disk)==proof.get(room,{}).get('after',old)
    assert levels.load_level(level)
    if room not in proof:
        initial=snap()
        if not raw.exists():raw.write_text(json.dumps(initial))
        prior=read(raw)
        assert prior.keys()==initial.keys()
        actors={a.get_name():a for a in sub.get_all_level_actors()}
        changes={}
        for name,r in reg.items.items():
            t=r['anchor']
            if t['map']!=room:continue
            key=t['actor']
            parent=actors[key]
            c=parent.static_mesh_component
            before=single(prior[key])
            assert parent.get_actor_label()==t['label'] and list(map(str,parent.tags))==t['tags'],key
            assert near(before['world'],t['world']) and before['visible'] and before['mesh'].endswith('/'+r['host']),key
            assert not r['cover'] or not parent.tags,key
            label=name.removeprefix('SM_')
            assert not any(o.get_actor_label()==label for o in actors.values())
            extra=sub.spawn_actor_from_class(u.StaticMeshActor,c.get_world_location(),c.get_world_rotation())
            extra.set_actor_label(label)
            extra.set_folder_path('CedarHollow/Art15/Close')
            sm=extra.static_mesh_component
            sm.set_mobility(u.ComponentMobility.MOVABLE if r['follow'] else u.ComponentMobility.STATIC)
            extra.set_actor_scale3d(c.get_world_scale())
            sm.set_collision_profile_name('NoCollision')
            sm.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
            sm.set_editor_property('generate_overlap_events',False)
            imp=reg.done[name]
            assert sm.set_static_mesh(load(imp['path']))
            if r['follow']:
                rule=u.AttachmentRule.SNAP_TO_TARGET
                extra.attach_to_actor(parent,'',rule,rule,rule,False)
                assert extra.get_attach_parent_actor()==parent,key
            if r['cover']:
                parent.modify()
                c.modify()
                c.set_visibility(False,False)
            changes[key]=dict(label=label,mesh=imp['path'],mats=[m.split('.')[0] for m in imp['mats']],
                              source=before['mesh'],actorLabel=t['label'],pose=t['world'],profile=t['profile'],
                              cover=r['cover'],follow=r['follow'])
        compare(prior,snap(),changes)
        assert sha(disk)==old and levels.save_current_level()
        proof[room]=dict(before=old,after=sha(disk),changes=changes,verified=False)
        save()
        assert levels.load_level(level)
    revisions={key:r for key,r in proof[room]['changes'].items()
               if r['mesh']!=reg.done['SM_'+r['label']]['path']}
    if revisions:
        # Only switch a verified prototype to its successor. All packages stay available.
        assert room=='Home'
        first=any('/Art15/Close/' in r['mesh'] for r in revisions.values())
        prev=work/('KitchenBefore' if first else 'BasinBefore')
        assert proof[room]==read(prev/'Fitted.json')[room]
        assert sha(prev/disk.name)==sha(disk)==proof[room]['after']
        changes=proof[room]['changes']
        compare(read(raw),snap(),changes)
        actors={a.get_name():a for a in sub.get_all_level_actors()}
        extras={a.get_actor_label():a for a in actors.values() if a.get_actor_label().startswith('CH15_')}
        for key,r in revisions.items():
            name='SM_'+r['label']
            item=reg.items[name]
            imp=reg.done[name]
            assert item['anchor']['actor']==key and item['cover'] and not item['follow']
            assert not actors[key].tags and imp['path']==reg.destination(name,item)+'/'+name
            if not r['cover']:
                actors[key].modify()
                host=actors[key].static_mesh_component
                host.modify()
                host.set_visibility(False,False)
            actor=extras[r['label']]
            actor.modify()
            piece=actor.static_mesh_component
            piece.modify()
            assert piece.set_static_mesh(load(imp['path']))
            r.update(mesh=imp['path'],cover=True,mats=[m.split('.')[0] for m in imp['mats']])
        compare(read(raw),snap(),changes)
        assert sha(disk)==proof[room]['after'] and levels.save_current_level()
        proof[room]['previous' if first else 'beforeSink']=proof[room]['after']
        proof[room].update(after=sha(disk),verified=False)
        save()
        assert levels.load_level(level)
    compare(read(raw),snap(),proof[room]['changes'])
    proof[room]['verified']=True
    save()
    u.log('ART15 close reload '+room)
for room in ('Campus','Station','Home'):
    if room!='Home' and proof.get(room,{}).get('verified'):
        assert sha(root/'Content/Maps'/(scenes[room]+'.umap'))==proof[room]['after']
        continue
    install(room)
u.log('ART15 CLOSE_RELOAD_OK')
