"""Pin art inputs and store a byte-identical rollback set outside Content."""
from pathlib import Path
import shutil,sys,hashlib,json
main,d=map(Path,sys.argv[1:])
root=Path.cwd()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files={}
backup=d/'Before'
backup.mkdir(exist_ok=True)
models=json.loads((d/'Blend.json').read_bytes())
for k,v in models.items():
    f=Path(v['path'])
    assert sha(f)==v['sha']
    files[str(f)]=v['sha']
    if k in ('Rooms','Props'):
        for x in [Path(str(f).replace('_Game.', '_High.')),f.parent/'Textures/UVRegions.json']:
            files[str(x)]=sha(x)
for k in ('Home','Station','Campus'):
    s=json.loads((d/(k+'.json')).read_bytes())
    f=Path('Content/Maps')/(s['file']+'.umap')
    assert sha(f)==sha(main/f)==s['hash']
    if not (backup/f.name).exists():shutil.copy2(f,backup/f.name)
    assert sha(backup/f.name)==s['hash']
    files[f.as_posix()]=s['hash']
    for a in s['actors'].values():
        for m in a['components'].values():
            for pkg in [m['mesh']]+m.get('mats',[]):
                if pkg and pkg.startswith('/Game/'):
                    p='Content/'+pkg[6:]+'.uasset'
                    if p not in files:files[p]=sha(Path(p))
for name in ('WAHomeGestures.cpp','WAPrologue.cpp'):
    f=Path('Source/WastelandAdventure/Prologue')/name
    assert sha(f)==sha(main/f)
    files[f.as_posix()]=sha(f)
    if not (backup/name).exists():shutil.copy2(f,backup/name)
for f in (main/'ArtSource/Blender/CedarHollow').glob('*A03/*.blend'):
    files[str(f)]=sha(f)
for f in Path('ArtSource/Blender/Gate/B01').glob('*.blend'):
    files[f.as_posix()]=sha(f)
for f in [Path('Content/Maps/Asylum/L_Asylum_Blockout_01.umap'),Path('WastelandAdventure.uproject'),Path('Config/DefaultEngine.ini')]:
    files[f.as_posix()]=sha(f)
with (d/'Inputs.json').open('x',encoding='utf8') as fp:json.dump(files,fp,indent=1,ensure_ascii=False)
print('Protected',len(files))
