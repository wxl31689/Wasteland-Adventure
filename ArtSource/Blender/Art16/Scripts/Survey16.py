"""UE 5.9 read-only asset census. LOD0 snapshots stay in Saved, outside source control."""
from pathlib import Path
import sys, json, hashlib
import unreal as u
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src.parents[1]/'Art14/Scripts'))
from Survey import snap, scenes, levels, root, sha, ref
from ImportUE import g,setp,file,MS,measure,load,read
out=root/'Saved/Verification/Art16'
out.mkdir(parents=True,exist_ok=True)
folder=out/'Raw'
folder.mkdir(exist_ok=True)
maps=read(root/'Tests/Prologue/Art15Maps.json')
items={}
materials={}
def capture(pkg,sm,fp):
    if not fp.exists():
        opt=setp(u.FbxExportOption(),level_of_detail=False,collision=False)
        task=setp(u.AssetExportTask(),object=sm,filename=str(fp),automated=True,prompt=False,
                  replace_identical=False,options=opt,exporter=u.StaticMeshExporterFBX())
        assert u.Exporter.run_asset_export_task(task) and fp.is_file(),pkg
    return sha(fp)
def info(pkg):
    mat=load(pkg)
    while isinstance(mat,u.MaterialInstance):mat=g(mat,'parent')
    return dict(parent=ref(mat),blend=str(g(mat,'blend_mode')),shading=str(g(mat,'shading_model')),
                two=g(mat,'two_sided'),hash=sha(file(pkg)))
for key,rel in scenes.items():
    p=root/'Content/Maps'/(rel+'.umap')
    assert sha(p)==maps[key]['after'],p
    assert levels.load_level('/Game/Maps/'+rel)
    snap1=snap()
    (out/(key+'.json')).write_text(json.dumps(snap1,ensure_ascii=False),encoding='utf8')
    for aid,s in snap1.items():
        if s['hidden'] or s['cls']!='StaticMeshActor':continue
        for c in s['components'].values():
            pkg=c['mesh']
            if not pkg or not c['visible']:continue
            name=pkg.split('/')[-1]
            if pkg not in items:
                sm=load(pkg)
                data=dict(name=name,box=c['box'],tris=c['tris'],uv=MS.get_num_uv_channels(sm,0),instances=[])
                items[pkg]=data
                if not pkg.startswith('/Game/'):data['kind']='engine'
                else:
                    data['hash']=sha(file(pkg))
                    data['collision']=measure(sm)
                    data['kind']='frozen' if '/GameReady_A03/' in pkg or '/GameReady_B01/' in pkg else ('art14' if '/Art14/' in pkg else 'source')
                    if data['kind']=='source' and '/Art15/' not in pkg:
                        f=root/'Saved/Verification/Art15/Raw'/(name+'.fbx')
                        data['fbx']=capture(pkg,sm,f if f.exists() else folder/(name+'.fbx'))
                if len(items)%50==0:u.log('ART16 census '+str(len(items)))
            items[pkg]['instances'].append(dict(map=key,actor=aid,label=s['label'],tags=s['tags'],world=c['world'],mats=c['mats'],profile=c['profile']))
            for mat in c['mats']:
                if mat and mat.startswith('/Game/') and mat not in materials:materials[mat]=info(mat)
    assert sha(p)==maps[key]['after']
assert len({r['name'] for r in items.values()})==len(items)
(out/'Census.json').write_text(json.dumps(dict(items=items,materials=materials),indent=1))
u.log('ART16 CENSUS_OK '+str((len(items),len(materials))))
