"""Display derivatives from an existing linear multilayer EXR, using only Blender's compositor."""
from pathlib import Path
import bpy as b,sys
args=sys.argv[sys.argv.index('--')+1:]
file=Path(args[0]).resolve()
out=Path(args[1]).resolve();out.mkdir(parents=True,exist_ok=False)
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene;sc.use_nodes=True;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=1
sc.cycles.use_denoising=False;sc.render.compositor_device='CPU'
sc.view_settings.view_transform='Standard'
sc.render.resolution_x=1440;sc.render.resolution_y=756;sc.render.resolution_percentage=100
nt=sc.node_tree;nt.nodes.clear()
def node(kind,x,y):
 n=nt.nodes.new('CompositorNode'+kind);n.location=(x,y);return n
def link(a,n,k):nt.links.new(a,n.inputs[k])
im=b.data.images.load(str(file))
dims=tuple(im.size)
src=node('Image',-1180,440);src.image=im
print('EXR',im.type,list(im.size),flush=True)
src.layer='Court'
print('INPUTS',[x.name for x in src.outputs],flush=True)
outputs=node('OutputFile',900,0);outputs.base_path=str(out)
outputs.format.file_format='PNG';outputs.format.color_mode='RGB';outputs.format.color_depth='8';outputs.file_slots.clear()
def channel(name,label,y,opp=''):
 tex=src.outputs[name]
 n=node('Scale',-650,y);n.space='RENDER_SIZE';n.frame_method='STRETCH'
 link(tex,n,0);sock=n.outputs[0]
 if opp=='normal':
  s=node('MixRGB',-282,y);s.blend_type='ADD';s.inputs[0].default_value=1.;s.inputs[2].default_value=(1,1,1,1);link(sock,s,1)
  p=node('MixRGB',-25,y);p.blend_type='MULTIPLY';p.inputs[0].default_value=1.;p.inputs[2].default_value=(.5,.5,.5,1)
  link(s.outputs[0],p,1);sock=p.outputs[0]
 if opp=='depth':
  z=node('MapRange',-300,y);z.inputs[1].default_value=7;z.inputs[2].default_value=98;z.inputs[3].default_value=0;z.inputs[4].default_value=1;z.use_clamp=True
  link(sock,z,0);sock=z.outputs[0]
 if opp=='dim':
  dim=node('Exposure',-150,y);dim.inputs[1].default_value=-1.35;link(sock,dim,0);sock=dim.outputs[0]
 target=outputs.file_slots.new(label+'_')
 nt.links.new(sock,target)
 return sock
channel('DiffCol','Albedo',810)
channel('AO','AO',510)
channel('Normal','Normal',210,'normal')
channel('Depth','Depth',-90,'depth')
channel('DiffDir','Key',-390,'dim')
channel('GlossDir','Reflections',-690)
channel('Emit','Emission',-990)
channel('Mist','Mist',-1290)
a=channel('Combined' if 'Combined' in src.outputs else 'Image','Linear',-1590)
link(a,node('Composite',1180,200),0)
# Image-input compositor only. The original 3D scene is not loaded or resampled.
b.ops.object.camera_add()
sc.camera=b.context.object
b.ops.render.render()
for file in list(out.glob('*_0001.png')):
 dst=file.with_name(file.stem[:-5]+'.png')
 assert not dst.exists();file.rename(dst)
assert len(list(out.glob('*.png')))==9
print('CHANNELS_OK',sorted(p.name for p in out.glob('*.png')))
