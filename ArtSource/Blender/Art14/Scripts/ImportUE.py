"""Add versioned UE assets only. No map writes, no overwrite on restart."""
from pathlib import Path
import unreal as u, json, math, hashlib
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
art=root/'ArtSource/Blender/Art14'
out=root/'Saved/Verification/Art14'
library='/Game/BenRenZaiChang/CedarHollow'
base=library+'/Art14'
ED=u.EditorAssetLibrary
MS=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
tools=u.AssetToolsHelpers.get_asset_tools()
def g(x,k):return x.get_editor_property(k)
def setp(obj,**keys):
    for k,value in keys.items():obj.set_editor_property(k,value)
    return obj
def cmd(s):u.SystemLibrary.execute_console_command(world,s)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def file(pkg):return root/'Content'/(pkg[6:]+'.uasset')
def read(p):return json.loads(p.read_bytes())
def v(q):return [round(x,4) for x in (q.x,q.y,q.z)]
def load(pkg):
    x=u.load_asset(pkg)
    assert x and x.get_path_name().split('.')[0]==pkg,pkg
    return x
def measure(sm):
    agg=g(g(sm,'body_setup'),'agg_geom')
    boxes=[(v(g(elem,'center')),[round(g(elem,i),4) for i in 'xyz']) for elem in g(agg,'box_elems')]
    return dict(boxes=boxes,simple=MS.get_simple_collision_count(sm),convex=MS.get_convex_collision_count(sm),
                complexity=str(MS.get_collision_complexity(sm)))
def original(n,row):
    if row.get('original'):return row['original']
    part={'Door':'Prologue/Hands11','Phone':'Prologue/Hands08','Paper':'Interaction/I03','HomeHand':'Prologue/Hands13','PoliceHand':'Prologue/Hands09','TrayHand':'Prologue/Hands08'}
    return library+'/'+part[row['group']]+'/'+n if row['group'] in part else None
def import_mesh(n,row,fbx):
    target=base+'/'+n
    sk='poses' in row
    parent=original(n,row)
    src=load(parent) if parent else None
    opts=setp(u.FbxImportUI(),automated_import_should_detect_type=False,import_mesh=True,import_as_skeletal=sk,
        mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH if sk else u.FBXImportType.FBXIT_STATIC_MESH,
        create_physics_asset=False,import_materials=False,import_textures=False,import_animations=False)
    normal=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    if sk:
        setp(opts,skeletal_mesh_import_data=setp(g(opts,'skeletal_mesh_import_data'),import_morph_targets=True,
            normal_import_method=normal,convert_scene=True,convert_scene_unit=False,import_uniform_scale=1.0))
    else:
        setp(opts,static_mesh_import_data=setp(g(opts,'static_mesh_import_data'),auto_generate_collision=False,
            remove_degenerates=False,combine_meshes=True,generate_lightmap_u_vs=False,build_nanite=False,
            normal_import_method=normal,vertex_color_import_option=u.VertexColorImportOption.REPLACE,
            convert_scene=True,convert_scene_unit=False,import_uniform_scale=100.0))
    assert not file(target).exists() and not ED.does_asset_exist(target),target
    job=setp(u.AssetImportTask(),filename=str(fbx),destination_path=base,destination_name=n,automated=True,
             save=False,replace_existing=False,options=opts)
    tools.import_asset_tasks([job])
    obj=load(target)
    data=dict(path=target,original=parent,fbx=row['sha'])
    if sk:
        cmd('Editor.AsyncAssetCompilationFinishAll')
        skel=g(obj,'skeleton')
        assert skel.get_path_name().split('.')[0]==target+'_Skeleton'
        assert len(g(obj,'materials'))==len(g(src,'materials'))==1
        slot=g(obj,'materials')[0].copy()
        setp(slot,material_interface=g(g(src,'materials')[0],'material_interface'))
        obj.modify()
        setp(obj,materials=[slot])
        cmd('Editor.AsyncAssetCompilationFinishAll')
        data['poses']=sorted(map(str,obj.get_all_morph_target_names()))
        assert data['poses']==sorted(row['poses'])==sorted(map(str,src.get_all_morph_target_names()))
        assert ED.save_loaded_asset(skel,False)
        data['skeleton']=sha(file(target+'_Skeleton'))
    else:
        cfg=MS.get_lod_build_settings(obj,0)
        setp(cfg,generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=True,use_full_precision_u_vs=True,
             use_high_precision_tangent_basis=True,remove_degenerates=False)
        MS.set_lod_build_settings(obj,0,cfg)
        slots=[str(g(m,'material_slot_name')) for m in g(obj,'static_materials')]
        if row['group']=='Dressing':
            assert set(slots)==set(row['slots']),(n,slots,row['slots'])
            for i,s in enumerate(slots):
                obj.set_material(i,load(base+'/Surfaces/M_CH14_'+s))
        elif row['group'] in ('Hospital','Set'):
            used=['M_CH06_Cast'] if n=='SM_CH14_Grounds' else row['slots']
            assert slots==used,(n,slots,used)
            for i,s in enumerate(slots):obj.set_material(i,load(library+'/Architecture/Hospital06/'+s.replace('M_CH06_','MI_CH06_')))
        else:
            assert len(slots)==1,n
            obj.set_material(0,src.get_material(0))
        setp(obj,light_map_coordinate_index=1 if row['uv']>1 else 0)
        if src:
            old=measure(src)
            assert old['convex']==0 and old['simple']==len(old['boxes']),(n,old)
            if old['simple']:
                setp(g(obj,'body_setup'),agg_geom=g(g(src,'body_setup'),'agg_geom'))
            if MS.get_collision_complexity(src)!=MS.get_collision_complexity(obj):
                MS.set_collision_complexity(obj,MS.get_collision_complexity(src))
            assert measure(obj)==old,(n,old,measure(obj))
        else:assert not MS.get_simple_collision_count(obj) and not MS.get_convex_collision_count(obj)
        bb=obj.get_bounding_box()
        data.update(box=[v(bb.min),v(bb.max)],tris=obj.get_num_triangles(0),uv=MS.get_num_uv_channels(obj,0),
                    mats=[obj.get_material(i).get_path_name() for i in range(len(slots))],collision=measure(obj))
        assert data['uv']==row['uv'] and data['tris']==row['tris'],(n,data,row)
        assert all(math.dist(x,y)<.035 for x,y in zip(data['box'],row['box'])),(n,data['box'],row['box'])
    assert ED.save_loaded_asset(obj,False)
    data['hash']=sha(file(target))
    return data

def surfaces():
    # Base Color times painted tint. Blender exports sRGB vertex colours as bytes.
    dest=base+'/Surfaces'
    if not ED.does_directory_exist(dest):ED.make_directory(dest)
    folder=art/'Textures'
    sources=read(folder/'Textures.json')
    proof=out/'Surfaces.json'
    known=read(proof) if proof.exists() else {}
    me=u.MaterialEditingLibrary
    mp=u.MaterialProperty
    tc=u.TextureCompressionSettings
    st=u.MaterialSamplerType
    def commit(obj,source):
        assert ED.save_loaded_asset(obj,False)
        pkg=obj.get_path_name().split('.')[0]
        known[pkg]=dict(hash=sha(file(pkg)),source=source)
        tmp=proof.with_suffix('.tmp')
        tmp.write_text(json.dumps(known,indent=1))
        tmp.replace(proof)
    def existing(pkg,source):
        if pkg in known:
            assert known[pkg]==dict(hash=sha(file(pkg)),source=source),pkg
            return load(pkg)
        assert not file(pkg).exists() and not ED.does_asset_exist(pkg),pkg
    for name in ('Walnut','Glaze','Steel','Canvas','Granite','Leather'):
        samples={}
        digest=[]
        for kind,compression,sampler in [('Color',tc.TC_DEFAULT,st.SAMPLERTYPE_COLOR),
                                         ('DX',tc.TC_NORMALMAP,st.SAMPLERTYPE_NORMAL),
                                         ('ORM',tc.TC_MASKS,st.SAMPLERTYPE_MASKS)]:
            n='T_CH14_'+name+'_'+kind
            p=folder/(n+'.png')
            h=sha(p)
            assert h==sources[p.name]
            digest.append(h)
            pkg=dest+'/'+n
            tex=existing(pkg,h)
            if not tex:
                task=setp(u.AssetImportTask(),filename=str(p),destination_path=dest,destination_name=n,
                          replace_existing=False,automated=True,save=False)
                tools.import_asset_tasks([task])
                tex=load(pkg)
                setp(tex,compression_settings=compression,srgb=kind=='Color',flip_green_channel=False)
                commit(tex,h)
            assert g(tex,'srgb')==(kind=='Color') and g(tex,'compression_settings')==compression
            assert tex.blueprint_get_size_x()==tex.blueprint_get_size_y()==2048
            samples[kind]=(tex,sampler)
        label='M_CH14_'+name
        if existing(dest+'/'+label,digest):continue
        mat=tools.create_asset(label,dest,u.Material,u.MaterialFactoryNew())
        def node(cls,x,y,**opts):return setp(me.create_material_expression(mat,cls,x,y),**opts)
        def connect(src,ch,target,pin):assert me.connect_material_expressions(src,ch,target,pin)
        def prop(src,ch,p):assert me.connect_material_property(src,ch,p)
        textures={k:node(u.MaterialExpressionTextureSample,-610,y,texture=t,sampler_type=ty)
                  for y,(k,(t,ty)) in zip((-390,270,-60),samples.items())}
        color=node(u.MaterialExpressionVertexColor,-910,-600)
        linear=node(u.MaterialExpressionPower,-640,-580,const_exponent=2.2)
        mul=node(u.MaterialExpressionMultiply,-240,-420)
        connect(color,'',linear,'Base')
        connect(linear,'',mul,'A')
        connect(textures['Color'],'RGB',mul,'B')
        prop(mul,'',mp.MP_BASE_COLOR)
        prop(textures['DX'],'RGB',mp.MP_NORMAL)
        for ch,p in [('R',mp.MP_AMBIENT_OCCLUSION),('G',mp.MP_ROUGHNESS),('B',mp.MP_METALLIC)]:
            prop(textures['ORM'],ch,p)
        me.recompile_material(mat)
        commit(mat,digest)
        u.log('ART14 surface '+label)
    assert len(known)==24

def run():
    hashes=read(out/'FBXDelivery.json')
    report=out/'Import.json'
    record=read(report) if report.exists() else {}
    cmd('Interchange.FeatureFlags.Import.FBX 0')
    if not ED.does_directory_exist(base):ED.make_directory(base)
    surfaces()
    for f in sorted(art.glob('*/Manifest.json')):
        for n,row in read(f).items():
            if n not in hashes:continue
            fbx=f.with_name(n+'.fbx')
            assert hashes[n]==sha(fbx)==row['sha']
            if n in record:
                assert record[n]['fbx']==hashes[n] and sha(file(record[n]['path']))==record[n]['hash']
                continue
            u.log('ART14 importing '+n)
            record[n]=import_mesh(n,row,fbx)
            tmp=report.with_suffix('.tmp')
            tmp.write_text(json.dumps(record,indent=1))
            tmp.replace(report)
    assert set(record)==set(hashes)
    u.log('ART14 IMPORT_OK '+str(len(record)))

if __name__=='__main__':run()
