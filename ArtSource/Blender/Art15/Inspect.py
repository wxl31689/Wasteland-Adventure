"""Reopen both files, test every exported LOD, then light a detail from the actual treatment area in Cycles."""
import sys,math,json,hashlib
from pathlib import Path
import bpy as b,numpy as np
from mathutils import Vector
sys.dont_write_bytecode=True
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from ReadMesh import array,bounds,rows,work
cut,name,*previous=sys.argv[sys.argv.index('--')+2:]
out=work/name
out.mkdir(exist_ok=False)
cut=work/cut
parts={k:r for k,r in json.loads((cut/'Ledger.json').read_bytes()).items() if r.get('sha')}
def check(ob,stat):
    m=ob.data
    assert len(m.uv_layers)==len(m.materials)==1 and m.color_attributes
    delta=abs(bounds(m)-np.array(stat['box'])).max()
    if len(m.polygons)!=stat['tris'] or delta>=.025:
        print('MISMATCH',ob.name,len(m.polygons),stat['tris'],delta,flush=True)
        return -1
    t=array(m.uv_layers[0].data,'uv',2).astype('d')
    a,d,c=t.reshape(-1,3,2).transpose(1,0,2)
    u,v=d-a,c-a
    bad=(abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])<=1.e-15).sum()
    assert np.isfinite(t).all() and np.isfinite(array(m.vertices,'co')).all(),ob.name
    assert np.linalg.norm(array(m.polygons,'normal'),axis=1).min()>.98,ob.name
    return int(bad)
proof={}
for tier in ('High','Game'):
    b.ops.wm.open_mainfile(filepath=str(cut/(tier+'.blend')),load_ui=False)
    assert b.context.scene.unit_settings.scale_length==1. and b.context.scene.unit_settings.system=='METRIC'
    for k,r in parts.items():
        ob=b.data.objects[k]
        assert ob['source']==r['original']
        proof.setdefault(k,{})[tier]=check(ob,r[tier])
    print('REOPEN',tier,len(parts),sum(q[tier] for q in proof.values()),flush=True)
b.ops.wm.read_factory_settings(use_empty=True)
if previous:
    prior=json.loads((work/previous[0]/'Ledger.json').read_bytes())
    checks=json.loads((work/previous[1]/'Reopen.json').read_bytes())
for k,r in parts.items():
    f=cut/'FBX'/(k+'.fbx')
    assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha']
    if previous and prior[k]==r and checks[k]['fbx']==0:
        proof[k]['fbx']=0
        continue
    b.ops.import_scene.fbx(filepath=str(f),use_image_search=False)
    ob,=[i for i in b.context.selected_objects if i.type=='MESH']
    ob.data.transform(ob.matrix_world)
    ob.data.update()
    proof[k]['fbx']=check(ob,r['Game'])
    b.data.objects.remove(ob,do_unlink=True)
(out/'Reopen.json').write_text(json.dumps(proof,indent=1))
assert not any(v for r in proof.values() for v in r.values()),'inspect topology and UV'
print('FBX',len(proof),sum(q['fbx'] for q in proof.values()),flush=True)
if previous and all(prior[k]==r for k,r in parts.items() if 'Arrival_Procedure_' in k or 'Campus_Treatment_' in k):
    print('ART15 procedure assets unchanged, reuse '+previous[1])
    sys.exit(0)
b.ops.wm.open_mainfile(filepath=str(cut/'High.blend'),load_ui=False)
sc=b.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=12
sc.cycles.max_bounces=4
sc.cycles.use_denoising=True
sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=1080,720,100
sc.view_settings.view_transform='AgX'
sc.world=b.data.worlds.new('Overcast')
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.32,.385,.47,1)
conf=json.loads((src/'Textures/Tiles.json').read_bytes())
palette={'Ceramic':('Aggregate',(.59,.59,.49),.27,0),'Steel':('Enamel',(.27,.26,.23),.38,.78),
         'Patina':('Enamel',(.135,.18,.132),.48,.22),'Cloth':('Twill',(.44,.37,.25),.69,0),
         'Lime':('Chalk',(.32,.31,.245),.72,0),'Wood':('Grain',(.18,.089,.042),.49,0),'Rubber':('Rind',(.057,.045,.035),.7,0)}
def mat(kind):
    if kind in b.data.materials:return b.data.materials[kind]
    tile,color,rough,metal=palette[kind]
    m=b.data.materials.new(kind)
    m.use_nodes=True
    nd=m.node_tree.nodes
    wire=m.node_tree.links.new
    p=nd['Principled BSDF']
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    coord=nd.new('ShaderNodeTexCoord')
    scale=nd.new('ShaderNodeVectorMath')
    scale.operation='SCALE'
    scale.inputs['Scale'].default_value=100/conf[tile]['cm']
    wire(coord.outputs['Object'],scale.inputs[0])
    tex=nd.new('ShaderNodeTexImage')
    tex.projection='BOX'
    tex.projection_blend=.14
    tex.image=b.data.images.load(str(src/'Textures'/('T_CH15_'+tile+'.png')),check_existing=True)
    tex.image.colorspace_settings.name='Non-Color'
    wire(scale.outputs[0],tex.inputs[0])
    sep=nd.new('ShaderNodeSeparateColor')
    wire(tex.outputs[0],sep.inputs[0])
    bump=nd.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value=.00035
    bump.inputs['Strength'].default_value=.55
    wire(sep.outputs[2],bump.inputs['Height'])
    wire(bump.outputs[0],p.inputs['Normal'])
    return m
for ob in list(sc.objects):
    if not ('Arrival_Procedure_' in ob.name or 'Campus_Treatment_' in ob.name):
        b.data.objects.remove(ob,do_unlink=True)
        continue
    k=ob.name
    x,y,z=rows[k]['instances'][0]['world'][0]
    ob.location=(x/100,-y/100,z/100)
    ob.data.materials[0]=mat(parts[k]['finish'])
def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
target=(-36.,7.92,1.23)
for pos,power,size,tint in [((-36.98,6.48,2.47),65,1.35,(.8,.9,1)),((-34.65,7.47,2.1),48,.8,(1,.79,.57))]:
    b.ops.object.light_add(type='AREA',location=pos)
    lamp=b.context.object
    lamp.data.energy=power
    lamp.data.size=size
    lamp.data.color=tint
    aim(lamp,target)
b.ops.object.camera_add(location=(-36.99,5.42,1.59))
sc.camera=b.context.object
sc.camera.data.lens=37
aim(sc.camera,target)
sc.render.filepath=str(out/'Procedure.png')
b.ops.render.render(write_still=True)
print('ART15 CYCLES_OK')
