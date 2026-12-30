"""UE 5.9 editor. Additive, versioned import, no map writes or replacement of existing packages."""
import sys,json,math
from pathlib import Path
import unreal as u
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src.parent/'Art14/Scripts'))
import ImportUE as ue
from ImportUE import sha,read,root,ED,MS,file,g,setp,load
out=root/'Saved/Verification/Art15'
folder=src/'Close'
items=read(folder/'Fittings.json')
dest=ue.library+'/Art15/Close'
galley=ue.library+'/Art15/Kitchen'
def destination(name,entry):
    if name=='SM_CH15_TapSet':
        return galley+'/Sink'
    return galley if entry['anchor']['map']=='Home' else dest

def material(slot):
    return (ue.library+'/Art15/Surfaces/M_CH15_PR03_Fixtures' if slot=='Town' else msource+slot)
record=out/'FittingsUE.json'
done=read(record) if record.exists() else {}
msource=ue.library+'/Art14/Surfaces/M_CH14_'
proc=getattr(u,'ProceduralMeshLibrary',None) or u.KismetProceduralMeshLibrary
def check(n,entry):
    d=done[n]
    obj=load(d['path'])
    assert entry['sha']==d['fbx'] and d['hash']==sha(file(d['path']))
    assert obj.get_num_triangles(0)==entry['Game']['tris']
    assert not MS.get_simple_collision_count(obj) and not MS.get_convex_collision_count(obj)
    assert set(str(g(m,'material_slot_name')) for m in g(obj,'static_materials'))==set(entry['slots'])
    frames=bad=tri=0
    worst=0.
    for j,slot in enumerate(g(obj,'static_materials')):
        assert obj.get_material(j)==load(material(str(g(slot,'material_slot_name')))),n
        vs,ids,norm,uv,tang=proc.get_section_from_static_mesh(obj,0,j)
        assert len(vs)==len(norm)==len(tang)>0 and len(ids)%3==0
        tri+=len(ids)//3
        frames+=len(norm)
        for axis,t in zip(norm,tang):
            x=t.tangent_x
            e=max(abs(x.x*x.x+x.y*x.y+x.z*x.z-1),abs(axis.x**2+axis.y**2+axis.z**2-1),abs(axis.x*x.x+axis.y*x.y+axis.z*x.z))
            if not math.isfinite(e) or e>.025:bad+=1
            worst=max(worst,e)
    assert tri==d['tris'] and not bad,(n,tri,bad,frames,worst)
    d['frames']=dict(count=frames,bad=bad,worst=worst)
    u.log('ART15 fit verified '+n+' '+str(d['frames']))
def save():
    temp=record.with_suffix('.tmp')
    temp.write_text(json.dumps(done,indent=1))
    temp.replace(record)
if not ED.does_directory_exist(dest):ED.make_directory(dest)
if not ED.does_directory_exist(galley):ED.make_directory(galley)
ue.cmd('Interchange.FeatureFlags.Import.FBX 0')
oldbase=ue.base
def lookup(pkg):
    if pkg.startswith(ue.base+'/Surfaces/M_CH14_'):pkg=material(pkg.split('M_CH14_')[-1])
    return load(pkg)
try:
    ue.load=lookup
    for n,entry in items.items():
        kitchen=entry['anchor']['map']=='Home'
        ue.base=destination(n,entry)
        if not ED.does_directory_exist(ue.base):ED.make_directory(ue.base)
        fbx=folder/(n+'.fbx')
        assert sha(fbx)==entry['sha']
        if n in done and done[n]['fbx']!=entry['sha']:
            previous=done[n]
            if n=='SM_CH15_TapSet' and previous['path']==galley+'/'+n:
                assert previous==read(out/'BasinBefore/FittingsUE.json')[n]
            else:
                assert kitchen and previous==read(out/'KitchenBefore/FittingsUE.json')[n]
                assert previous['path']==dest+'/'+n
            assert sha(file(previous['path']))==previous['hash']
            del done[n]
        if n not in done:
            row=dict(entry['Game'],sha=entry['sha'],group='Dressing',slots=entry['slots'])
            done[n]=ue.import_mesh(n,row,fbx)
            save()
        if 'frames' not in done[n]:
            check(n,entry)
            save()
        else:assert done[n]['hash']==sha(file(done[n]['path'])) and done[n]['fbx']==entry['sha']
    assert set(done)==set(items)
    for name,item in items.items():
        path=destination(name,item)+'/'+name
        assert done[name]['path']==path
    u.log('ART15 CLOSE_OK '+str(len(done)))
finally:
    ue.base=oldbase
    ue.load=load
