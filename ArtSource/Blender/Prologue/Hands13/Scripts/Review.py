"""Cycles articulation review. Blender --background --python Review.py -- NEW_DIRECTORY"""
import bpy as b
import sys
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[-1])
out.mkdir(exist_ok=False,parents=True)
b.ops.wm.open_mainfile(filepath=str(Path(__file__).resolve().parents[1]/'HomeHand.blend'),load_ui=False)
sc=b.context.scene
obj=b.data.objects['SK_FP13_Home']
sc.render.engine='CYCLES'
sc.render.resolution_x=920
sc.render.resolution_y=700
sc.render.resolution_percentage=100
sc.cycles.samples=16
sc.cycles.use_denoising=True
sc.camera.data.ortho_scale=.21
b.ops.object.light_add(type='AREA',location=(.025,-.26,-.34))
fill=b.context.object
fill.rotation_euler=2.48,0,0
fill.data.energy,fill.data.size=2.2,.42
for pose,loc in [('CupLoad',(.26,.34,-.20)),('Knob',(.38,.22,-.13)),('Hook',(.10,.42,-.15)),('Paper',(.29,.38,-.15))]:
    for k in obj.data.shape_keys.key_blocks:k.value=float(k.name==pose)
    sc.camera.location=loc
    sc.camera.rotation_euler=(Vector((.068,0,-.031))-sc.camera.location).to_track_quat('-Z','Y').to_euler()
    b.context.view_layer.update()
    sc.render.filepath=str(out/(pose+'.png'))
    b.ops.render.render(write_still=True)
print('FP13 Cycles ok')
