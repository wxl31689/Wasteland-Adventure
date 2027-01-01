"""UE 5.9 import. Write only the new version, verify the FBX and every emitted package."""
from pathlib import Path
import sys,hashlib,json,math,unreal as u
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src.parents[1]/'Art14/Scripts'))
from ImportUE import root,library,ED,MS,cmd,setp,sha,file,read,v,g,load,measure,tools
base=library+'/Art16'
surface=base+'/Surfaces'
out=root/'Saved/Verification/Art16'
art=src.parent
plan=read(art/'Plan.json')
models={n:dict(r,group=k) for k in ['Arms','Town','Campus','Layers','Wards'] for n,r in read(art/k/'Models.json').items()}
assert set(plan)==set(models)
entry=out/'Intake.json'
done=read(entry) if entry.exists() else {}
me=u.MaterialEditingLibrary
mp=u.MaterialProperty
def record(obj,fingerprint,info):
    pkg=obj.get_path_name().split('.')[0]
    assert pkg.startswith(base+'/') and ED.save_loaded_asset(obj,False)
    done[pkg]=dict(source=fingerprint,hash=sha(file(pkg)),**info)
    tmp=entry.with_suffix('.tmp')
    tmp.write_text(json.dumps(done,indent=1))
    tmp.replace(entry)
def current(pkg,key):
    if pkg in done:
        assert done[pkg]['source']==key and sha(file(pkg))==done[pkg]['hash'],pkg
        return True
    assert not ED.does_asset_exist(pkg) and not file(pkg).exists(),pkg
    return False
def palette():
    colors=read(src/'Palette.json')
    need=set(k for r in models.values() for k in r.get('slots',[]) if not k.startswith('Base'))
    assert need<=colors.keys(),need-colors.keys()
    for f in sorted((art/'Textures').glob('*.png')):
        path=surface+'/'+f.stem
        if current(path,sha(f)):continue
        task=setp(u.AssetImportTask(),filename=str(f),destination_path=surface,destination_name=f.stem,
                  automated=True,save=False,replace_existing=False)
        tools.import_asset_tasks([task])
        tex=load(path)
        setp(tex,srgb=True,compression_settings=u.TextureCompressionSettings.TC_DEFAULT)
        if hasattr(u.TexturePowerOfTwoSetting,'STRETCH_TO_POWER_OF_TWO'):
            setp(tex,power_of_two_mode=u.TexturePowerOfTwoSetting.STRETCH_TO_POWER_OF_TWO)
        record(tex,sha(f),dict(kind='texture'))
    for key in sorted(need):
        name='M_CH16_'+key
        col=colors[key]
        if current(surface+'/'+name,col):continue
        m=tools.create_asset(name,surface,u.Material,u.MaterialFactoryNew())
        assert m,name
        if key in ('Glass','Warm','Sky','Night'):setp(m,two_sided=True)
        def put(cls,x,y,**opt):return setp(me.create_material_expression(m,getattr(u,'MaterialExpression'+cls),x,y),**opt)
        def prop(vertex,ch,pin):assert me.connect_material_property(vertex,ch,pin)
        def wire(a,ch,d,pin):assert me.connect_material_expressions(a,ch,d,pin)
        def scalar(x,y):return put('Constant',-440,y,r=float(x))
        tone=put('Constant3Vector',-840,-490,constant=u.LinearColor(*col[:3],1.))
        albedo=tone
        if len(col)>5:
            tex=put('TextureSample',-890,-840,texture=load(surface+'/T_CH16_'+col[5]),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
            if key=='Oak':albedo=tex
            else:
                albedo=put('Multiply',-510,-630)
                wire(tex,'RGB',albedo,'A')
                wire(tone,'',albedo,'B')
        prop(albedo,'RGB' if key=='Oak' else '',mp.MP_BASE_COLOR)
        prop(scalar(col[3],165),'',mp.MP_ROUGHNESS)
        prop(scalar(col[4],310),'',mp.MP_METALLIC)
        if key in ('Night','Sky','Warm'):
            mul=put('Multiply',-209,-289,const_b={'Night':.18,'Sky':1.36,'Warm':4.0}[key])
            wire(albedo,'',mul,'A')
            prop(mul,'',mp.MP_EMISSIVE_COLOR)
        if key in ('Oak','Brass','Iron','Lacquer','Bakelite','Limestone','Bone'):
            tile={'Oak':'Walnut','Limestone':'Granite','Bone':'Glaze'}.get(key,'Steel')
            t=put('TextureSample',-800,490,texture=load(library+'/Art14/Surfaces/T_CH14_'+tile+'_DX'),
                  sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
            prop(t,'RGB',mp.MP_NORMAL)
        me.recompile_material(m)
        record(m,col,dict(kind='material'))
    cmd('Editor.AsyncAssetCompilationFinishAll')
    u.log('ART16 PALETTE '+str(len(need)))
def bring(n,d):
    dst=base+'/'+n
    f=art/d['group']/(n+'.fbx')
    assert sha(f)==d['sha'],n
    framed=d.get('explicitFrames',False)
    repair=framed and dst in done and done[dst]['source']!=d['sha']
    if repair:
        assert done[dst]['source']==d['beforeFrame'] and done[dst]['kind']=='static'
        assert sha(file(dst))==done[dst]['hash']
        assert read(out/'FrameSurvey.json')[n]['before']['bad']>0
        assert sha(out/'FrameBackup'/(n+'.uasset'))==done[dst]['hash']
    elif current(dst,d['sha']):return
    rig='poses' in d
    source=load(d['source'])
    opt=setp(u.FbxImportUI(),automated_import_should_detect_type=False,import_mesh=True,import_as_skeletal=rig,
        mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH if rig else u.FBXImportType.FBXIT_STATIC_MESH,
        create_physics_asset=False,import_materials=False,import_textures=False,import_animations=False)
    if rig:
        setp(opt,skeletal_mesh_import_data=setp(g(opt,'skeletal_mesh_import_data'),import_morph_targets=True,
            normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,convert_scene=True,convert_scene_unit=False,import_uniform_scale=1.0))
    else:
        setp(opt,static_mesh_import_data=setp(g(opt,'static_mesh_import_data'),auto_generate_collision=False,
            remove_degenerates=False,combine_meshes=True,generate_lightmap_u_vs=False,build_nanite=False,
            normal_import_method=(u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS if framed else
                                  u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS),vertex_color_import_option=u.VertexColorImportOption.REPLACE,
            convert_scene=True,convert_scene_unit=False,import_uniform_scale=100.0))
    task=setp(u.AssetImportTask(),filename=str(f),destination_path=base,destination_name=n,automated=True,replace_existing=repair,
              replace_existing_settings=repair,save=False,options=opt)
    tools.import_asset_tasks([task])
    o=load(dst)
    if rig:
        cmd('Editor.AsyncAssetCompilationFinishAll')
        skeleton=g(o,'skeleton')
        assert skeleton.get_path_name().split('.')[0]==dst+'_Skeleton'
        slot=g(o,'materials')[0].copy()
        setp(slot,material_interface=g(g(source,'materials')[0],'material_interface'))
        o.modify()
        setp(o,materials=[slot])
        cmd('Editor.AsyncAssetCompilationFinishAll')
        poses=sorted(map(str,o.get_all_morph_target_names()))
        assert poses==sorted(d['poses']),(n,poses)
        record(skeleton,d['sha'],dict(kind='skeleton'))
        record(o,d['sha'],dict(kind='hand',poses=poses))
        return
    opt=MS.get_lod_build_settings(o,0)
    setp(opt,generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=not framed,
         use_full_precision_u_vs=True,use_high_precision_tangent_basis=True,remove_degenerates=False)
    MS.set_lod_build_settings(o,0,opt)
    order=[str(g(x,'material_slot_name')).removeprefix('CH16_') for x in g(o,'static_materials')]
    assert set(order)<=set(d['slots']) and set(order)>=(set(d['slots'])-set(q for q in d['slots'] if q.startswith('Base'))),(n,order,d['slots'])
    for i,name in enumerate(order):
        val=source.get_material(int(name[4:])) if name.startswith('Base') else load(surface+'/M_CH16_'+name)
        assert val,(n,name)
        o.set_material(i,val)
    setp(o,light_map_coordinate_index=1 if d['uv']>1 else 0)
    old=measure(source)
    assert old['convex']==0 and old['simple']==len(old['boxes']),(n,old)
    if old['simple']:setp(g(o,'body_setup'),agg_geom=g(g(source,'body_setup'),'agg_geom'))
    if MS.get_collision_complexity(o)!=MS.get_collision_complexity(source):MS.set_collision_complexity(o,MS.get_collision_complexity(source))
    assert measure(o)==old,n
    bb=o.get_bounding_box()
    box=[v(bb.min),v(bb.max)]
    assert max(math.dist(i,j) for i,j in zip(box,d['box']))<.055,(n,box,d['box'])
    tris=o.get_num_triangles(0)
    assert tris==d['tris'] and MS.get_num_uv_channels(o,0)==d['uv'],(n,tris,d['tris'],MS.get_num_uv_channels(o,0),d['uv'])
    record(o,d['sha'],dict(kind='static',tris=tris,box=box,order=order,explicitFrames=framed))
def run():
    for folder in (base,surface):
        if not ED.does_directory_exist(folder):assert ED.make_directory(folder)
    cmd('Interchange.FeatureFlags.Import.FBX 0')
    palette()
    for ix,(k,d) in enumerate(models.items()):
        if not ix%15:u.log('ART16 Import '+str(ix)+' '+k)
        bring(k,d)
    # Per-mesh LOD, layout and saved package checks above are synchronous.
    # A global flush here can also wait on unrelated editor jobs after reimport.
    assert all(base+'/'+n in done for n in plan)
    u.log('ART16 IMPORT_OK '+str(len(done)))
if __name__=='__main__':run()
