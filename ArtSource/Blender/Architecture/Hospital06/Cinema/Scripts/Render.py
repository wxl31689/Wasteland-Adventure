"""Blender background render. Pass an existing scene, a new output folder and a profile."""
import sys,bpy as b,json,time,hashlib
from pathlib import Path
p=sys.argv[sys.argv.index('--')+1:];src=Path(p[0]).resolve();out=Path(p[1]).resolve()
out.mkdir(parents=True,exist_ok=False)
b.ops.wm.open_mainfile(filepath=str(src))
sc=b.context.scene;r=sc.render;c=sc.cycles;v=sc.view_layers[0]
prefs=b.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='CUDA';prefs.get_devices()
for dev in prefs.devices:dev.use=dev.type=='CUDA'
c.device='GPU' if any(x.use for x in prefs.devices) else 'CPU'
print('DEVICE',c.device,b.app.version_string,flush=True)
assert len([x for x in sc.objects if x.name.startswith('SM_CH06')])==19
assert len([im for im in b.data.images if im.packed_file])==15
S={'preview':('01',1280,672,8,.072,False),'proof':('01',1600,840,12,.054,True),
   'master':('01',3840,2016,48,.024,True),'south':('02',2560,1520,40,.024,False),
   'detail':('04',7680,4320,48,.018,False),'clock':('03',4480,2520,48,.018,False),
   'test':('01',3840,2016,24,.032,False)}
mode=p[2]
camera,w,h,samples,noise,passes=S[mode]
sc.camera=next(o for o in sc.objects if o.type=='CAMERA' and o.name.startswith(camera))
if mode=='detail':
 # On the same optical axis, place the macro camera beyond the foreground oak canopy.
 from mathutils import Vector
 t=Vector((-19.8,18.7,11.95))
 sc.camera.location=t+(sc.camera.location-t)*.254
 sc.camera.data.lens*=.254
 sc.camera.data.dof.focus_distance=(t-sc.camera.location).length
r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100
r.use_border=mode in ('detail','clock','test')
if r.use_border:
 r.use_crop_to_border=True
 rect={'detail':(.37,.63,.30,.65),'clock':(.32,.73,.23,.85),'test':(.39,.61,.61,.95)}[mode]
 r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=rect
if not passes:
 for attr in dir(v):
  if attr.startswith('use_pass_') and attr not in ('use_pass_combined','use_pass_mist'):setattr(v,attr,False)
 v.cycles.denoising_store_passes=False;v.cycles.pass_debug_sample_count=False
c.samples=samples;c.adaptive_threshold=noise;c.adaptive_min_samples=min(samples//2,8)
if w<=1600:c.tile_size=1792
if not passes:c.tile_size=1664
if mode=='detail':c.tile_size=1088
if mode=='preview':
 for ob in sc.objects:
  if ob.name.startswith('SM_CH06'):
   for mod in ob.modifiers:mod.show_render=False
t=time.monotonic()
r.filepath=str(out/(mode+('.exr' if passes else '.png')))
if not passes:
 r.image_settings.file_format='PNG';r.image_settings.color_depth='16'
b.ops.render.render(write_still=True)
if passes:
 r.image_settings.file_format='PNG';r.image_settings.color_depth='16'
 b.data.images['Render Result'].save_render(str(out/(mode+'.png')),scene=sc)
seconds=round(time.monotonic()-t,2)
rec=dict(source=src.name,sha=hashlib.sha256(src.read_bytes()).hexdigest(),camera=sc.camera.name,mode=mode,
  seconds=seconds,device=c.device,canvas=[w,h],frame=rect if r.use_border else [0,1,0,1],samples=c.samples,
  adaptive=c.adaptive_threshold,filter_width=c.filter_width,color=sc.view_settings.view_transform,look=sc.view_settings.look,
  exposure=sc.view_settings.exposure,denoiser=c.denoiser,passes=passes)
(out/'Run.json').write_text(json.dumps(rec,indent=2),encoding='utf8')
print('RENDER_OK',mode,seconds,flush=True)
