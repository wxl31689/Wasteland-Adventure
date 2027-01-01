"""Replace only the visible meshes recorded in the read-only census. Preserve events and physics."""
from pathlib import Path
import sys,json,shutil,math
sys.path.insert(0,str(Path(__file__).resolve().parent))
import Intake as intake
from Intake import base,done,out,models,art,read,sha,u,load,root,file
from Survey import snap,levels,scenes,editor
import Finish16
manifest=root/'Tests/Prologue/Art16Maps.json'
before=read(root/'Tests/Prologue/Art15Maps.json')
proof=read(manifest) if manifest.is_file() else {}
census=read(out/'Census.json')['items']
sub=u.get_editor_subsystem(u.EditorActorSubsystem)
def checkpoint():
    tmp=manifest.with_suffix('.tmp')
    tmp.write_text(json.dumps(proof,indent=1,ensure_ascii=False),encoding='utf8')
    tmp.replace(manifest)
def prepare(room,replacements):
    changes={}
    for p,t in census.items():
        if t['kind'] in ('engine','frozen'):continue
        assert sha(file(p))==t['hash'],p
        n=t['name']
        assert models[n]['source']==p
        dst=base+'/'+n
        for rec in t['instances']:
            if rec['map']!=room:continue
            assert rec['actor'] not in changes
            slots=[]
            for token in done[dst]['order']:
                if token.startswith('Base'):
                    ref=rec['mats'][int(token[4:])]
                    slots.append(replacements.get(ref,ref))
                else:slots.append(intake.surface+'/M_CH16_'+token)
            proxy='COMPLEX_AS_SIMPLE' in t['collision']['complexity'] and rec['profile']!='NoCollision'
            changes[rec['actor']]=dict(source=p,label=rec['label'],render=dst,pose=rec['world'],mats=slots,
                proxy='CH16_'+rec['actor'] if proxy else None,follow=proxy and 'TreatmentDoor' in rec['tags'])
    return changes
def near(a,b):return all(math.dist(x,y)<.006 for x,y in zip(a,b))
def verify(original,now,changes):
    extras={now[i]['label']:now[i] for i in set(now)-set(original)}
    assert set(extras)=={d['proxy'] for d in changes.values() if d['proxy']}
    for name,old in original.items():
        row=now[name]
        assert near(row['pose'],old['pose']) and row['components'].keys()==old['components'].keys(),name
        for k in ('tags','hidden','label','cls'):assert old[k]==row[k],(name,k)
        for cid,o in old['components'].items():
            cur=row['components'][cid]
            assert near(cur['world'],o['world']) and cur['profile']==o['profile'] and cur['coll']==o['coll'],(name,cid)
            spec=changes.get(name)
            if not spec or cid!='StaticMeshComponent0':
                for k in ('mats','mesh','visible'):assert cur.get(k)==o.get(k),(name,cid,k,cur.get(k),o.get(k))
                continue
            assert o['mesh']==spec['source'] and near(o['world'],spec['pose']),name
            if spec['proxy']:
                assert cur['mesh']==o['mesh'] and not cur['visible'] and cur['mats']==o['mats'],name
                extra=extras[spec['proxy']]
                assert not extra['hidden'] and not extra['tags']
                cur=extra['components']['StaticMeshComponent0']
                assert 'NO_COLLISION' in cur['coll'] and near(cur['world'],o['world']),name
            assert cur['mesh']==spec['render'] and cur['visible'] and cur['mats']==spec['mats'],(name,cur,spec)
def install(room,shaders):
    ref=scenes[room]
    disk=root/'Content/Maps'/(ref+'.umap')
    level='/Game/Maps/'+ref
    prior=before[room]['after']
    backup=out/'Before'/disk.name
    backup.parent.mkdir(exist_ok=True)
    if not backup.exists():
        assert sha(disk)==prior
        shutil.copyfile(disk,backup)
    assert sha(backup)==prior
    assert sha(disk)==proof.get(room,{}).get('after',prior)
    original=read(out/(room+'.json'))
    changes=prepare(room,shaders)
    assert levels.load_level(level)
    if room not in proof:
        verify(original,snap(),{})
        actors={a.get_name():a for a in sub.get_all_level_actors()}
        for key,d in changes.items():
            a=actors[key]
            assert a.get_actor_label()==d['label']
            c=a.static_mesh_component
            assert c.static_mesh.get_path_name().split('.')[0]==d['source']
            a.modify()
            c.modify()
            if d['proxy']:
                c.set_visibility(False,False)
                extra=sub.spawn_actor_from_class(u.StaticMeshActor,c.get_world_location(),c.get_world_rotation())
                extra.set_actor_label(d['proxy'])
                extra.set_folder_path('CedarHollow/Art16')
                extra.set_actor_scale3d(c.get_world_scale())
                c=extra.static_mesh_component
                c.set_mobility(u.ComponentMobility.MOVABLE if d['follow'] else u.ComponentMobility.STATIC)
                c.set_collision_profile_name('NoCollision')
                c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
                c.set_editor_property('generate_overlap_events',False)
                if d['follow']:
                    snaprule=u.AttachmentRule.SNAP_TO_TARGET
                    extra.attach_to_actor(a,'',snaprule,snaprule,snaprule,False)
                    assert extra.get_attach_parent_actor()==a
            assert c.set_static_mesh(load(d['render'])),key
            for j,pkg in enumerate(d['mats']):c.set_material(j,load(pkg))
        u.SystemLibrary.execute_console_command(editor.get_editor_world(),'Editor.AsyncAssetCompilationFinishAll')
        verify(original,snap(),changes)
        assert sha(disk)==prior and levels.save_current_level()
        proof[room]=dict(before=prior,after=sha(disk),changes=changes,verified=False)
        checkpoint()
        assert levels.load_level(level)
    verify(original,snap(),changes)
    assert proof[room]['changes']==changes
    proof[room]['verified']=True
    checkpoint()
    u.log('ART16 RELOAD_OK '+room+' '+str(len(changes)))
if __name__=='__main__':
    intake.run()
    import Basis16
    Basis16.run()
    variants=Finish16.make()
    for k in scenes:install(k,variants)
    assert sum(len(t['changes']) for t in proof.values())==594
    u.log('ART16 INSTALL_OK')
