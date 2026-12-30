"""Cycles art review of the shipping mesh, never labelled as in-engine."""
from pathlib import Path
import bpy as b, math,sys
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
out=Path(sys.argv[sys.argv.index('--')+1])
out.mkdir(exist_ok=False,parents=True)
def setup(k):
    b.ops.wm.open_mainfile(filepath=str(root/k/(k+'_Game.blend')),load_ui=False)
    sc=b.context.scene
    pref=b.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='CUDA'
    pref.get_devices()
    for dev in pref.devices:dev.use=dev.type=='CUDA'
    sc.render.engine='CYCLES'
    sc.cycles.device='GPU' if any(dev.use for dev in pref.devices) else 'CPU'
    sc.render.resolution_percentage=100
    sc.render.resolution_x=1080
    sc.render.resolution_y=720
    sc.cycles.samples=12
    sc.cycles.use_denoising=True
    sc.cycles.max_bounces=4
    sc.render.image_settings.file_format='PNG'
    sc.render.film_transparent=False
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.1
    sc.world=b.data.worlds.new('Overcast')
    sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.38,.49,.63,1)
    bg.inputs[1].default_value=.62
    for o in sc.objects:
        if o.type=='LIGHT':o.hide_render=True
    b.ops.object.camera_add()
    sc.camera=b.context.object
    return sc
def light(target,offset,size,power):
    b.ops.object.light_add(type='AREA',location=Vector(target)+Vector(offset))
    o=b.context.object
    o.data.energy=power
    o.data.color=(1,.846,.69)
    o.data.shape='DISK'
    o.data.size=size
    o.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler()
    return o
def view(sc,label,pos,aim,lens):
    cam=sc.camera
    cam.location=pos
    cam.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    cam.data.clip_start=.005
    sc.render.filepath=str(out/(label+'.png'))
    b.context.view_layer.update()
    b.ops.render.render(write_still=True)
    print('ART14 rendered',label,flush=True)

for c in sys.argv[sys.argv.index('--')+2:]:
    sc=setup(c)
    if c=='Dressing':
        for o in sc.objects:
            if o.type=='MESH':o.hide_render=not o.name.endswith('Infirmary')
        light((-60,-9,.45),(-1.2,2.4,3.45),2.8,250)
        view(sc,'Infirmary',(-58.3,-12,.99),(-59.5,-9,.58),42)
    if c=='Header':
        light((0,0,0),(-1,-2,2),2.1,215)
        view(sc,'Header',(0,-6,.03),(0,0,0),35)
    if c=='Hospital':
        light((0,18,12),(-15,-19,21),13,34500)
        for o in sc.objects:
            if o.name.startswith('SM_CH14_'):o.hide_render=True
        view(sc,'South',(1,-47,9),(0,20,12),33)
        view(sc,'Window',(8,11,7.7),(10,18.7,6),57)
        view(sc,'Clock',(-5.8,1,25.1),(0,18,25.1),42)
    if c=='Props':
        light((0,0,.8),(-.92,-.44,1.61),1.85,85)
        light((0,0,.8),(.74,.98,.98),1.2,45)
        view(sc,'Breakfast',(.45,-.78,1.06),(0,-.105,.84),51)
        light((4,0,.8),(-.83,-.49,1.57),1.67,77)
        view(sc,'Dispatch',(3.35,-1.94,1.42),(4,0,.75),44)
    if c=='Rooms':
        with b.data.libraries.load(str(root/'Dressing/Dressing_Game.blend'),link=False) as (_,lib):
            lib.objects=['SM_CH14_'+i for i in ('Breakfast','Desk','House','Records')]
        for o in lib.objects:sc.collection.objects.link(o)
        light((0,0,1.5),(-2,-1,1.29),2,155)
        light((0,0,1.5),(1.85,2,1.43),2,125)
        light((0,0,1.5),(-.38,-.4,.59),.38,25)
        light((0,4.86,1.25),(.62,.64,1.47),2,133)
        view(sc,'Home',(-.23,-3.42,1.49),(0,.61,1.34),28)
        view(sc,'Table',(.25,-1.33,1.44),(0,.035,.825),39)
        light((18,0,1.44),(-1,-1,1.4),3,225)
        light((18,2,1.22),(1,1,1.4),3,197)
        view(sc,'Station',(18,-3.82,1.45),(18,.55,1.4),28)
    if c.endswith('Hand'):
        o=next(o for o in sc.objects if o.type=='MESH')
        for k in o.data.shape_keys.key_blocks:k.value=float(k.name=={'HomeHand':'CupLoad','TrayHand':'Paper','PoliceHand':'Write'}[c])
        light((.06,0,0),(-.14,-.15,.19),.3,2.5)
        light((.06,0,0),(.17,.12,-.15),.23,1.12)
        view(sc,c,(.15,-.265,.19),(.022,0,0),49)
