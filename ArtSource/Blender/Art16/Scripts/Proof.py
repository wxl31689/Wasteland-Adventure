"""Cycles art review of the shipping mesh, never labelled as in-engine."""
from pathlib import Path
import bpy as b, math,sys
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
out=Path(sys.argv[sys.argv.index('--')+1])/sys.argv[sys.argv.index('--')+2]
out.mkdir(exist_ok=False,parents=True)
def setup(k):
    b.ops.wm.open_mainfile(filepath=str(root/k),load_ui=False)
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
    sc.cycles.samples=18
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
    print('ART16 rendered',label,flush=True)


def choose(sc,*keys):
    for o in sc.objects:
        if o.type=='MESH':o.hide_render=o.name not in keys
    return [b.data.objects[k] for k in keys]
if '--fit' in sys.argv:
    from mathutils import Matrix
    rig='Arms/SK_FP13_Home_Game.blend'
    sc=setup(out.parent/sys.argv[-1]/rig if '--candidate' in sys.argv else rig)
    o=b.data.objects['SK_FP13_Home']
    for k in o.data.shape_keys.key_blocks:k.value=float(k.name in ('Cup','CupPressure'))
    with b.data.libraries.load(str(root/'Town/Game.blend'),link=False) as (src,loaded):
        loaded.objects=['SM_CH_PR01_CoffeeCup','SM_CH_PR01_RoundTable']
    cup,table=loaded.objects
    for item in (cup,table):
        sc.collection.objects.link(item)
        item.hide_render=False
    table.location=(0,0,-.78)
    cup.rotation_euler.z=math.radians(72)
    a,h=math.cos(math.radians(-5.8)),math.sin(math.radians(-5.8))
    c,s=math.cos(math.radians(-22)),math.sin(math.radians(-22))
    basis=Matrix(((c*a,-h*c,-s),(-s*a,h*s,-c),(h,a,0)))
    turn=basis.to_4x4()
    turn.translation=Vector((0,0,.0565))-basis@Vector((.0825,0,-.062))
    o.parent.matrix_world=turn@o.parent.matrix_world
    light((0,0,.02),(-.19,.18,.24),.25,2.3)
    light((0,0,.02),(.21,-.06,.28),.35,2.7)
    sc.cycles.samples=32
    view(sc,'Hand',(-.333,-.072,.269),(-.019,-.019,.071),62)
else:
    sc=setup('Town/Game.blend')
    t,ch,m=choose(sc,'SM_CH_PR01_RoundTable','SM_CH_PR01_SpindleChair','SM_CH_PR01_CoffeeCup')
    m.location=(-.03,-.265,.78)
    m.rotation_euler.z=2.85
    ch.location=(-.22,.84,0)
    light((0,0,.77),(-.41,-.08,1.21),1.25,54)
    light((0,0,.78),(.63,.77,.4),.42,20)
    view(sc,'Cup',(.101,-.616,1.046),(-.042,-.26,.825),53)
    view(sc,'Breakfast',(.73,-2.38,1.37),(0,.07,.56),41)
    desk,hood=choose(sc,'SM_CH_PR01_DutyDesk','SM_CH_PR01_BankLamp')
    hood.location=(-.34,.15,.835)
    light((.3,0,.71),(.58,.95,.58),1.41,36)
    view(sc,'Desk',(.52,2.31,1.34),(0,0,.627),41)
    choose(sc,'SM_CH_PR02_H_FrontDoor')
    light((-.35,0,1),(-.54,.59,.41),.49,21)
    view(sc,'Latch',(-.168,.66,1.22),(-.415,.02,1.033),51)
    if "--reuse-hand" not in sys.argv:
        sc=setup('Arms/SK_FP13_Home_Game.blend')
        o=b.data.objects['SK_FP13_Home']
        for k in o.data.shape_keys.key_blocks:k.value=float(k.name=='Cup' or k.name=='CupPressure')
        light((.06,0,0),(-.14,-.15,.19),.3,1.2)
        light((.06,0,0),(.17,.12,-.15),.23,.83)
        view(sc,'Hand',(.245,.209,.145),(.035,0,-.025),46)
    sc=setup('Campus/Game.blend')
    o,=choose(sc,'SM_CH06_Central')
    light((0,0,14),(-8,12,13),8,14300)
    view(sc,'Masonry',(-6.2,12,16),(0,0,14.3),43)
