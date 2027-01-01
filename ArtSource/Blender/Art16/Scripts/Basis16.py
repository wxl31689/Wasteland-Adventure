"""Inspect the cooked LOD0 vertex frames affected by FBX import diagnostics before linking a map."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Intake import *
import re

def inspect(sm,record):
    proc=getattr(u,'ProceduralMeshLibrary',None) or u.KismetProceduralMeshLibrary
    sections=sm.get_num_sections(0) if hasattr(sm,'get_num_sections') else len(record['order'])
    count=bad=total=0
    worst=0.
    for j in range(sections):
        vs,ids,ns,uv,ts=proc.get_section_from_static_mesh(sm,0,j)
        assert len(ns)==len(vs)==len(ts)
        total+=len(ids)
        count+=len(ns)
        for n,t in zip(ns,ts):
            x=t.tangent_x
            err=max(abs(x.x*x.x+x.y*x.y+x.z*x.z-1),abs(n.x*n.x+n.y*n.y+n.z*n.z-1),abs(n.x*x.x+n.y*x.y+n.z*x.z))
            if not math.isfinite(err) or err>.025:bad+=1
            worst=max(worst,err)
    assert total==3*record['tris'],(sm.get_name(),total,record['tris'])
    return dict(vertices=count,bad=bad,worst=round(worst,7))
def run(survey=False):
    warn=set()
    for fp in list(out.glob('Import*.log'))+list(out.glob('Set*.log')):
        warn.update(re.findall(r'FBXImport: Warning: (SM_[A-Za-z0-9_]+)',fp.read_text(encoding='utf8',errors='ignore')))
    path=out/('FrameSurvey.json' if survey else 'Basis16.json')
    evidence=read(path) if path.exists() else {}
    preview=out/'FrameSurvey.json'
    previous=read(preview) if not survey and preview.is_file() else {}
    for name in sorted(warn):
        pkg=base+'/'+name
        record=done[pkg]
        assert record['hash']==sha(file(pkg))
        if name in evidence and evidence[name]['hash']==record['hash']:continue
        if name in previous and not previous[name]['after']['bad'] and previous[name]['hash']==record['hash']:
            evidence[name]=previous[name]
            continue
        sm=load(pkg)
        before=after=inspect(sm,record)
        if before['bad'] and not survey:
            old=measure(sm)
            cfg=MS.get_lod_build_settings(sm,0)
            prop=next(k for k in dir(cfg) if 'mikk' in k.lower())
            assert g(cfg,prop)
            cfg.set_editor_property(prop,False)
            MS.set_lod_build_settings(sm,0,cfg)
            cmd('Editor.AsyncAssetCompilationFinishAll')
            after=inspect(sm,record)
            assert after['bad']==0 and measure(sm)==old,(name,before,after)
            assert ED.save_loaded_asset(sm,False)
            record['hash']=sha(file(pkg))
            tmp=entry.with_suffix('.tmp')
            tmp.write_text(json.dumps(done,indent=1))
            tmp.replace(entry)
        evidence[name]=dict(hash=record['hash'],before=before,after=after)
        if name in previous:evidence[name]['initial']=previous[name]['before']
        tmp=path.with_suffix('.tmp')
        tmp.write_text(json.dumps(evidence,indent=1))
        tmp.replace(path)
        u.log('ART16 basis '+name+' '+str(after))
    if not survey:
        assert all(t['after']['bad']==0 for t in evidence.values())
        path.write_text(json.dumps(evidence,indent=1))
    if survey:
        u.log('ART16 SURVEY '+str([k for k,v in evidence.items() if v['before']['bad']]))
    else:u.log('ART16 BASIS_OK '+str(len(warn)))
if __name__=='__main__':
    run(True)
