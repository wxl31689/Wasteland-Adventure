"""UE material detail in a separate package. Retain each original colour, masks, normals and parameters."""
import sys,json
from pathlib import Path
import unreal as u
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src.parent/'Art14/Scripts'))
from ImportUE import sha,root,read,file,ED,load,setp,tools,library,g,cmd
out=root/'Saved/Verification/Art15'
folder=src/'Textures'
tiles=read(folder/'Tiles.json')
census=read(out/'Census.json')
record=out/'Finish.json'
store=read(record) if record.exists() else {}
dest=library+'/Art15/Surfaces'
if not ED.does_directory_exist(dest):ED.make_directory(dest)
me=u.MaterialEditingLibrary
mp=u.MaterialProperty
def save(obj,key,source,kind):
    pkg=obj.get_path_name().split('.')[0]
    assert ED.save_loaded_asset(obj,False)
    store[key]=dict(path=pkg,hash=sha(file(pkg)),source=source,tile=kind)
    tmp=record.with_suffix('.tmp')
    tmp.write_text(json.dumps(store,indent=1))
    tmp.replace(record)
def ready(key,source,pkg):
    if key in store:
        d=store[key]
        assert d['source']==source and d['path']==pkg and sha(file(pkg))==d['hash'],key
        return True
    assert not ED.does_asset_exist(pkg) and not file(pkg).exists(),pkg
    return False
def textures():
    for tile,r in tiles.items():
        name='T_CH15_'+tile
        f=folder/(name+'.png')
        pkg=dest+'/'+name
        assert sha(f)==r['sha']
        if not ready(tile,r['sha'],pkg):
            task=setp(u.AssetImportTask(),filename=str(f),destination_path=dest,destination_name=name,
                      automated=True,save=False,replace_existing=False)
            tools.import_asset_tasks([task])
            t=load(pkg)
            setp(t,compression_settings=u.TextureCompressionSettings.TC_MASKS,srgb=False)
            save(t,tile,r['sha'],tile)
        t=load(pkg)
        assert not g(t,'srgb') and t.blueprint_get_size_x()==t.blueprint_get_size_y()==2048
def decorate(mat,tile,weight):
    def node(kind,x,y,**opts):
        return setp(me.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,y),**opts)
    def wire(a,ch,d,p):assert me.connect_material_expressions(a,ch,d,p),(mat,ch,p)
    def calc(txt,count,y,**feeds):
        obj=node('Custom',-600,y,description='CH15 '+tile,code=txt,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(count)),
                 inputs=[setp(u.CustomInput(),input_name=u.Name(p)) for p in feeds])
        for pin,(v,ch) in feeds.items():wire(v,ch,obj,pin)
        return obj
    wp=node('WorldPosition',-1050,1530)
    uv=calc('float3 Q = (float3)Pos / '+str(float(tiles[tile]['cm']))+'; float3 N=abs(cross(ddx(Q),ddy(Q))); return (N.z>max(N.x,N.y)) ? Q.xy : ((N.x>N.y) ? float2(Q.y,-Q.z) : float2(Q.x,-Q.z));',2,1450,Pos=(wp,''))
    tex=node('TextureSample',-250,1510,texture=load(store[tile]['path']),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    wire(uv,'',tex,'UVs')
    for idx,(pin,n,expr) in enumerate([
        (mp.MP_NORMAL,3,'return normalize(float3(Prior.xy + (Fine.rg-.5)*Gain, max(.03,Prior.z)));'),
        (mp.MP_ROUGHNESS,1,'return clamp(Prior + (Fine.b-.5)*Gain*.55,.07,.99);'),
        (mp.MP_BASE_COLOR,3,'return max(float3(0,0,0),Prior.rgb*(1.-(Fine.b-.5)*Gain*.52));')]):
        old=me.get_material_property_input_node(mat,pin)
        if old:
            ch=me.get_material_property_input_node_output_name(mat,pin) or ''
        else:
            if pin==mp.MP_BASE_COLOR:continue
            old=(node('Constant3Vector',-1130,1880,constant=u.LinearColor(0.,0.,1.,1.))
                 if n==3 else node('Constant',-1130,2080,r=.5))
            ch=''
        mix=calc('float Gain='+str(float(weight))+'; '+expr,n,1950+idx*280,Prior=(old,ch),Fine=(tex,'RGB'))
        assert me.connect_material_property(mix,'',pin)
        assert me.get_material_property_input_node(mat,pin)==mix
    me.recompile_material(mat)
def run():
    textures()
    spec={'M_PR03_HomeFloor':('Grain',.74),'M_PR03_StationFloor':('Aggregate',.57),
        'M_PR03_Plaster':('Chalk',.61),'M_PR03_Fixtures':('Enamel',.55),'M_PR03_Props':('Aggregate',.39),
        'M_GS_Wood':('Grain',.83),'M_GS_Stone':('Chalk',.87),'M_GS_Iron':('Enamel',1.1),
        'M_GS_Bark':('Rind',1.),'M_GS_Rubber':('Aggregate',.28),'M_Ward_Cloth':('Twill',.84),
        'M_Ward_Lime':('Chalk',.69),'M_Ward_Terrazzo':('Aggregate',.54),'M_Ward_Ceramic':('Aggregate',.33),
        'M_Ward_Steel':('Enamel',.86),'M_Ward_Patina':('Enamel',1.21),'M_Arrival_Nickel':('Enamel',.71)}
    for p,desc in census['materials'].items():
        n=p.split('/')[-1]
        if n not in spec:continue
        assert p==desc['parent'] and 'OPAQUE' in desc['blend'] and sha(file(p))==desc['hash']
        tile,weight=spec[n]
        label='M_CH15_'+n[2:]
        if ready(p,desc['hash'],dest+'/'+label):continue
        u.log('ART15 shader '+label)
        mat=tools.duplicate_asset(label,dest,load(p))
        assert mat
        decorate(mat,tile,weight)
        save(mat,p,desc['hash'],tile)
    cmd('Editor.AsyncAssetCompilationFinishAll')
    assert len(store)==len(spec)+len(tiles)
    u.log('ART15 DETAIL_OK '+str(len(store)))
if __name__=='__main__':run()
