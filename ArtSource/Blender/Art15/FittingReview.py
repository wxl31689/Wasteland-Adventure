"""Cycles material and fit plates. Unchanged host meshes use neutral clay for registration."""
from pathlib import Path
from mathutils import Vector,Matrix
import bpy as b,json,sys,hashlib,math
src=Path(__file__).resolve().parent
work,folder,out,*selected=sys.argv[sys.argv.index('--')+1:]
work,folder,out=map(Path,(work,folder,out))
out.mkdir(exist_ok=False)
iv=json.loads((src.parents[2]/'Docs/Development/ART14/Inventory.json').read_bytes())['models']
parts=json.loads((folder/'Fittings.json').read_bytes())
b.ops.wm.open_mainfile(filepath=str(folder/'Game.blend'),load_ui=False)
sc=b.context.scene
pref=b.context.preferences.addons['cycles'].preferences
pref.compute_device_type='CUDA'
pref.get_devices()
for dev in pref.devices:dev.use=dev.type=='CUDA'
sc.render.engine='CYCLES'
sc.cycles.device='GPU' if any(dev.use for dev in pref.devices) else 'CPU'
sc.cycles.samples=16
sc.cycles.max_bounces=4
sc.cycles.use_denoising=True
sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=960,800,100
sc.view_settings.view_transform='AgX'
sc.world=b.data.worlds.new('North light')
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.36,.418,.481,1)
for ob in sc.objects:
    ob.hide_render=True
    ob.location=(0,0,0)
def material(key,tone):
    m=b.data.materials.new(key)
    m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*tone,1.)
    p.inputs['Roughness'].default_value=.43
    return m
clay=material('Original surfaces',(.321,.33,.29))
base=material('Neutral ground',(.105,.111,.123))
b.ops.mesh.primitive_plane_add(size=240)
floor=b.context.object
floor.data.materials.append(base)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add()
cam=sc.camera=b.context.object
lights=[]
for color in ((.929,.966,1),(.96,.839,.681),(1.,1.,1.)):
    b.ops.object.light_add(type='AREA')
    o=b.context.object
    o.data.color=color
    o.data.shape='RECTANGLE'
    lights.append(o)
def plate(kind,target,vec,scale,zero,lens=52):
    if selected and kind not in selected:return
    name='SM_CH15_'+kind
    row=parts[name]
    obj=b.data.objects[name]
    obj.hide_render=False
    if kind=='TapSet':
        # The tap feet sit on the original timber sill. Show the real mounting
        # surface at its measured offset in the review scene only.
        window=src.parents[2]/iv['SM_CH_PR02_H_KitchenWindow']['fbx']
        assert hashlib.sha256(window.read_bytes()).hexdigest()==json.loads((window.parent/'Manifest.json').read_bytes())[window.stem]['sha']
        b.ops.import_scene.fbx(filepath=str(window),use_image_search=False)
        support,=[o for o in b.context.selected_objects if o.type=='MESH']
        support.location.y-=.45
        support.data.materials.clear()
        support.data.materials.append(b.data.materials['Town'])
        support.data.uv_layers.active.name='UVMap'
    if not row['cover']:
        host=row['host']
        f=src.parents[2]/iv[host]['fbx'] if host in iv else work/'Raw'/(host+'.fbx')
        assert hashlib.sha256(f.read_bytes()).hexdigest()==row['hash']
        b.ops.import_scene.fbx(filepath=str(f),use_image_search=False)
        old,=[o for o in b.context.selected_objects if o.type=='MESH']
        old.data.materials.clear()
        old.data.materials.append(clay)
    target=Vector(target)
    floor.location.z=zero
    cam.data.lens=lens
    cam.location=target+Vector(vec)*scale
    aim(cam,target)
    for l,offset,size,energy in zip(lights,[(-1.23,-1.5,1.56),(1.22,.82,.96),(-.07,1.23,2.22)],[1.89,1.24,1.97],[102,76,57]):
        l.location=target+Vector(offset)*scale
        l.data.energy=energy*scale**2
        l.data.size=size*scale
        l.data.size_y=.61*scale
        aim(l,target)
    sc.render.filepath=str(out/(kind+'.png'))
    b.ops.render.render(write_still=True)
    obj.hide_render=True
    if kind=='TapSet':support.hide_render=True
    if not row['cover']:old.hide_render=True
    print('ART15 PLATE_OK',kind,flush=True)
plate('WaterStation',(0,0,.75),(-.93,-1.71,.52),1.55,0)
plate('PressedNickel',(0,0,-.003),(.68,-1.16,.86),.577,-.02626,48)
plate('Range',(0,.15,1.12),(-.42,1.91,.34),2.76,0)
plate('ShutterBrass',(0,0,-.01),(.48,-1.89,.42),2.18,-1.078)
plate('PrivacyScreen',(0,0,.02),(1.89,-.624,.15),3.17,-1.5,50)
plate('ReceiverBank',(0,.17,.93),(-.66,1.84,.39),1.95,0,46)
plate('Carriage',(0,-.04,.201),(-1.21,1.53,.63),.74,0,49)
plate('ColdStore',(0,0,.948),(-1.4,1.54,.29),1.97,0)
plate('TapSet',(0,-.035,1),(.29,1.55,.69),.94,0,49)
