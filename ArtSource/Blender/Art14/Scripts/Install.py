"""Install only the reviewed Art14 surfaces. Check actor identities before saving and after reload."""
import sys, json, math, hashlib
from pathlib import Path
import unreal as u
sys.path.insert(0,str(Path(__file__).resolve().parent))
import Survey as survey
from ImportUE import load, base, read, sha, file, measure, g, MS
out=survey.work
levels=survey.levels
sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assets=read(out/'Import.json')
source={v['original']:v for v in assets.values() if v['original']}
hashes=read(out/'FBXDelivery.json')
assert len(hashes)==len(assets)==140
for n,r in assets.items():
    assert hashes[n]==r['fbx'] and sha(file(r['path']))==r['hash'],n
    if 'poses' in r:assert sha(file(r['path']+'_Skeleton'))==r['skeleton']
for pkg,r in read(out/'Surfaces.json').items():assert sha(file(pkg))==r['hash']
# Interiors were authored relative to the exported floor, campus extras use world coordinates.
zones={'Home':['Breakfast','House'],'Station':['Desk','Records'],
       'Campus':['South','Grounds','Ward','Clinic','Infirmary','Lobby']}
record=out/'Install.json'
saved=read(record) if record.exists() else {}
def checkpoint():
    tmp=record.with_suffix('.tmp')
    tmp.write_text(json.dumps(saved,indent=1))
    tmp.replace(record)
def samepose(a,b):
    return all(math.dist(p,q)<.003 for p,q in zip(a,b))
def check(name,before,after,expected):
    for key,actor in before.items():
        assert key in after,(name,key)
        other=after[key]
        assert samepose(actor['pose'],other['pose']),(name,key,'transform')
        for k in ('cls','tags','hidden','label'):
            assert actor[k]==other[k],(name,key,k,actor[k],other[k])
        assert actor['components'].keys()==other['components'].keys(),(name,key,'components')
        for c,item in actor['components'].items():
            got=other['components'][c]
            assert samepose(item['world'],got['world']),(key,c,'pose')
            for k in ('coll','profile','visible','mats'):
                assert item.get(k)==got.get(k),(name,key,c,k,item.get(k),got.get(k))
            target=expected.get((key,c),item['mesh'])
            assert got['mesh']==target,(key,c,got['mesh'],target)
def plan(name,data):
    changes={}
    for aid,row in data.items():
        for cid,c in row['components'].items():
            if c['mesh'] in source:
                assert row['cls']=='StaticMeshActor' and c['visible'] and not row['hidden']
                changes[aid,cid]=source[c['mesh']]['path']
    assert len(changes)=={'Home':60,'Station':77,'Campus':20}[name],(name,len(changes))
    return changes
def origin(name,data):
    if name=='Campus':return [[0,0,0],[0,0,0],[1,1,1]]
    floor='SM_CH_PR02_'+('H' if name=='Home' else 'P')+'_Floor'
    pose,=[c['world'] for a in data.values() for c in a['components'].values()
           if c['mesh'] and c['mesh'].endswith('/'+floor)]
    assert pose[2]==[1,1,1]
    return pose
def extras(name,scene,anchor):
    result={}
    for z in zones[name]:
        label='CH14_'+z
        a,=[a for a in scene.values() if a['label']==label]
        assert samepose(a['pose'],anchor),label
        c,=a['components'].values()
        assert c['mesh']==base+'/SM_'+label and 'NO_COLLISION' in c['coll'] and c['visible'],c
        assert all(c['mats']) and not a['hidden'],label
        result[label]=c['mesh']
    return result
def install(name):
    old=read(out/(name+'.json'))
    level='/Game/Maps/'+old['file']
    disk=survey.root/'Content/Maps'/(old['file']+'.umap')
    assert sha(out/'Before'/disk.name)==old['hash']
    assert sha(disk)==saved.get(name,{}).get('after',old['hash']),disk
    orig=old['actors']
    changes=plan(name,orig)
    anchor=origin(name,orig)
    assert levels.load_level(level)
    if name not in saved:
        start=survey.snap()
        check(name,orig,start,{})
        objects={a.get_name():a for a in sub.get_all_level_actors()}
        assert not any(a.get_actor_label().startswith('CH14_') for a in objects.values())
        for (aid,cid),pkg in changes.items():
            a=objects[aid]
            c=a.static_mesh_component
            assert c.get_name()==cid
            mesh=load(pkg)
            assert measure(c.static_mesh)==measure(mesh),(aid,'collision')
            mats=list(c.get_materials())
            assert len(mats)==len(g(mesh,'static_materials')) and all(mats),aid
            a.modify()
            c.modify()
            assert c.set_static_mesh(mesh)
            for i,m in enumerate(mats):
                if c.get_material(i)!=m:c.set_material(i,m)
        for z in zones[name]:
            label='CH14_'+z
            mesh=load(base+'/SM_'+label)
            assert not MS.get_simple_collision_count(mesh) and not MS.get_convex_collision_count(mesh)
            pitch,yaw,roll=anchor[1]
            a=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*anchor[0]),u.Rotator(pitch=pitch,yaw=yaw,roll=roll))
            a.set_actor_label(label)
            a.set_folder_path('CedarHollow/Art14')
            c=a.static_mesh_component
            c.set_collision_profile_name('NoCollision')
            c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
            c.set_editor_property('generate_overlap_events',False)
            c.set_mobility(u.ComponentMobility.STATIC)
            assert c.set_static_mesh(mesh)
        now=survey.snap()
        check(name,orig,now,changes)
        additions=extras(name,now,anchor)
        assert len(now)==len(start)+len(additions)
        assert sha(disk)==old['hash'] and levels.save_current_level()
        saved[name]=dict(before=old['hash'],after=sha(disk),additions=additions,replaced=len(changes),verified=False)
        checkpoint()
        assert levels.load_level(level)
    final=survey.snap()
    check(name,orig,final,changes)
    assert extras(name,final,anchor)==saved[name]['additions']
    assert len(final)==len(orig)+len(zones[name])
    saved[name]['verified']=True
    checkpoint()
    u.log('ART14 checked '+name+' '+str(len(changes))+' replacements and '+str(len(zones[name]))+' new sets')
for name in zones:install(name)
u.log('ART14 INSTALL_OK')
