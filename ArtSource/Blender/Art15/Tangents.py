"""UE5 editor only. Check actual render buffer frames for FBX warnings.
If Mikk collapsed a frame try UE's native basis on the new asset. Never save a failed option."""
from pathlib import Path
import sys,re,json,math
import unreal as u
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src.parent/'Art14/Scripts'))
from ImportUE import root,sha,read,file,load,ED,MS,g,setp,measure,cmd
out=root/'Saved/Verification/Art15'
record=out/'Imported.json'
models=read(record)
warn=set()
for p in out.glob('In*.log'):
    warn.update(re.findall(r'FBXImport: Warning: (SM_[A-Za-z0-9_]+)',p.read_text(encoding='utf8',errors='ignore')))
assert warn and warn<=models.keys(),warn-models.keys()
proc=getattr(u,'ProceduralMeshLibrary',None) or u.KismetProceduralMeshLibrary
proof=out/'Basis.json'
done=read(proof) if proof.is_file() else {}
def frame(sm,r):
    vs,ids,ns,uv,ts=proc.get_section_from_static_mesh(sm,0,0)
    assert len(ids)==r['tris']*3 and len(ns)==len(vs)==len(ts)
    fail=0
    worst=0.
    for n,t in zip(ns,ts):
        x=t.tangent_x
        err=max(abs(x.x**2+x.y**2+x.z**2-1),abs(n.x**2+n.y**2+n.z**2-1),abs(n.x*x.x+n.y*x.y+n.z*x.z))
        if not math.isfinite(err) or err>.025:fail+=1
        worst=max(worst,err)
    return dict(vertices=len(ns),bad=fail,worst=round(worst,7))
def save(p,v):
    tmp=p.with_suffix('.tmp')
    tmp.write_text(json.dumps(v,indent=1))
    tmp.replace(p)
for n in sorted(warn):
    r=models[n]
    assert r['hash']==sha(file(r['path']))
    if n in done:
        assert done[n]['hash']==r['hash']
        continue
    sm=load(r['path'])
    before=after=frame(sm,r)
    u.log('ART15 basis '+n+' '+str(before))
    if before['bad']:
        cfg=MS.get_lod_build_settings(sm,0)
        attr=next(key for key in dir(cfg) if 'mikk' in key.lower())
        assert g(cfg,attr)
        cfg.set_editor_property(attr,False)
        MS.set_lod_build_settings(sm,0,cfg)
        cmd('Editor.AsyncAssetCompilationFinishAll')
        after=frame(sm,r)
        assert not after['bad'] and measure(sm)==r['collision'],(n,after)
        assert ED.save_loaded_asset(sm,False)
        r['hash']=sha(file(r['path']))
        fp=out/'BasisEcho'/(n+'.fbx')
        fp.parent.mkdir(exist_ok=True)
        opt=setp(u.FbxExportOption(),level_of_detail=False,collision=False)
        task=setp(u.AssetExportTask(),object=sm,filename=str(fp),automated=True,prompt=False,
                  replace_identical=False,options=opt,exporter=u.StaticMeshExporterFBX())
        assert u.Exporter.run_asset_export_task(task) and fp.is_file(),n
        save(record,models)
    done[n]=dict(before=before,after=after,hash=r['hash'])
    save(proof,done)
u.log('ART15 BASIS_OK '+str(len(done)))
