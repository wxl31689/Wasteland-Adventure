"""Re-open on disk, inspect geometry, then render a studio review. Never saves over a blend file."""
import sys, bpy as b, numpy as np, json, math, bmesh
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
root=Path(args[0]).resolve()
out=root/args[1];out.mkdir(exist_ok=False)
survey=json.loads((root/'Exports/Hospital06.json').read_bytes())
data={}
for kind in ['CollisionReference','Game','High']:
 f=root/('CH06_'+kind+'.blend')
 b.ops.wm.open_mainfile(filepath=str(f))
 scene=b.context.scene
 assert scene.unit_settings.scale_length==1 and scene.unit_settings.system=='METRIC'
 print('REOPEN',f,len(scene.objects),flush=True)
 assert len(scene.objects)==(1 if kind=='CollisionReference' else 19)
 if kind=='CollisionReference':continue
 assert len([i for i in b.data.images if i.packed_file])==15
 for ob in scene.objects:
  me=ob.data;row=survey['meshes'][ob.name]
  assert [x.name[7:] for x in me.materials]==row['slots']
  assert len(me.uv_layers)==1 and me.color_attributes.get('Age')
  assert len(ob.modifiers)==(2 if kind=='High' else 0)
  xyz=np.empty(3*len(me.vertices),dtype='f');me.vertices.foreach_get('co',xyz)
  xyz=(xyz.reshape(-1,3)+np.array(ob.location))*[-100,100,100]
  assert np.max(abs(xyz.min(0)-row['lo']-np.array(row['pivot'])))<.01
  assert np.max(abs(xyz.max(0)-row['hi']-np.array(row['pivot'])))<.01
  if kind=='High':continue
  me.calc_loop_triangles()
  assert row['triangles']==len(me.loop_triangles)
  bm=bmesh.new();bm.from_mesh(me)
  assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
  assert bm.calc_volume(signed=True)>0
  bm.free()
  n=np.empty(3*len(me.polygons),dtype='f');me.polygons.foreach_get('normal',n)
  assert np.allclose(np.linalg.norm(n.reshape(-1,3),axis=1),1,atol=.0001)
  tri=np.empty(3*len(me.loop_triangles),dtype='i');me.loop_triangles.foreach_get('vertices',tri)
  lo=xyz[tri.reshape(-1,3)].min(1);hi=xyz[tri.reshape(-1,3)].max(1)
  for name,bounds in [('Lobby',(-265,1874,0,265,1924,229)),('West',(-2412,-160,0,-2369,160,229)),('East',(2369,-160,0,2412,160,229)),
                      ('EastLink',(2753,1184,0,3007,1914,229)),('WestLink',(-3007,884,0,-2753,1914,229))]:
   hit=np.logical_and(lo<bounds[3:],hi>bounds[:3]).all(axis=1)
   assert not hit.any(),(ob.name,name,lo[hit][:3],hi[hit][:3])
  data[ob.name]=len(me.loop_triangles)
print('RELOAD_OK',len(data),sum(data.values()),flush=True)
(out/'Checked.json').write_text(json.dumps(data,indent=2))
# A neutral review plane and sky are render-only and never exported.
b.ops.mesh.primitive_plane_add(size=1600,location=(0,0,-.01))
floor=b.context.object;stone=b.data.materials.new('Review pavement');stone.use_nodes=True
p=stone.node_tree.nodes.get('Principled BSDF');p.inputs[0].default_value=(.094,.096,.089,1);p.inputs['Roughness'].default_value=.68
floor.data.materials.append(stone)
scene.world=b.data.worlds.new('Rain sky');scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.50,.61,.76,1);bg.inputs[1].default_value=.76
b.ops.object.light_add(type='SUN',location=(80,-72,64))
sun=b.context.object;sun.data.energy=2.45;sun.data.color=(1,.819,.64);sun.data.angle=.24
sun.rotation_euler=Vector((-.83,.64,-.99)).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add();cam=b.context.object;scene.camera=cam
scene.render.engine='CYCLES'
prefs=b.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='CUDA';prefs.get_devices()
for dev in prefs.devices:dev.use=(dev.type=='CUDA')
scene.cycles.device='GPU' if any(d.use for d in prefs.devices) else 'CPU'
scene.cycles.max_bounces=4;scene.cycles.samples=14;scene.cycles.use_denoising=True
scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.47
def photo(key,pos,target,lens,w=1600,h=950):
 cam.location=pos;cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens;cam.data.clip_end=900
 scene.render.resolution_x=w;scene.render.resolution_y=h
 scene.render.filepath=str(out/(key+'.png'));b.ops.render.render(write_still=True)
 print('CYCLES',key,scene.cycles.device,flush=True)
photo('South',(0,-57,6.2),(0,19,12.5),33)
photo('Court',(-18,-14,3.3),(1,19,12.25),25)
photo('West',(11,-8,1.75),(24,1,2.6),33,1440,900)
photo('Clock',(-9,-7,16),(0,18,23.1),53,1440,900)
