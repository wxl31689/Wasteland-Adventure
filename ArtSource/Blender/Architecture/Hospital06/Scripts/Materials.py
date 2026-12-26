"""CH06. Analytic, tileable PBR surfaces for Blender Cycles and UE. Original material definitions."""
import sys, bpy as b, numpy as np, json
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()/'Textures'
out.mkdir(parents=True,exist_ok=False)
assert b.app.version[:2]==(4,5)
prefs=b.context.preferences.addons['cycles'].preferences
prefs.refresh_devices()
print('ENV',b.app.version_string,[(x.name,x.type) for x in prefs.devices],b.ops.export_scene.fbx.poll(),flush=True)
rng=np.random.default_rng(1908)
def sat(a):return np.clip(a,0,1)
def smooth(t):
 t=sat(t);return t*t*(3-2*t)
def mix(x,y,t):return x+(y-x)*t
def save(channel,a):
 p=out/('T_CH06_'+name+'_'+channel+'.png')
 assert not p.exists()
 im=b.data.images.new(p.stem,N,N,alpha=False,float_buffer=False,is_data=True)
 im.colorspace_settings.name='Non-Color'
 pixels=np.ones((N,N,4),np.float32)
 for i,v in enumerate(a):pixels[:,:,i]=sat(v)
 im.pixels.foreach_set(pixels.ravel())
 im.filepath_raw=str(p);im.file_format='PNG';im.save()
 b.data.images.remove(im)
def noise(nx,ny=None):
 ny=ny or nx
 xx=x*nx;yy=y*ny
 i=xx.astype('i');j=yy.astype('i')
 xx=smooth(xx-i);yy=smooth(yy-j)
 lut=rng.standard_normal((ny,nx),dtype=np.float32)
 return mix(mix(lut[j,i],lut[j,(i+1)%nx],xx),mix(lut[(j+1)%ny,i],lut[(j+1)%ny,(i+1)%nx],xx),yy)
def field(first,n,fall=.65,ratio=1):
 return sum(fall**i*noise(first<<i,max(1,int((first<<i)*ratio))) for i in range(n))
def paint(pigment,k):
 return [c*k/255 for c in pigment]
for name,N,span in [('Clay',2048,3.6),('Ashlar',1024,2.4),('Cast',1024,1.5),('Iron',512,1.2),('Pane',512,1.8)]:
 print('Baking',name,flush=True)
 x,y=np.meshgrid(np.arange(N,dtype='f')/N,np.arange(N,dtype='f')/N)
 grain=rng.standard_normal((N,N),dtype=np.float32)
 silt=field(7,6)
 wear=field(28,5,.78)
 runoff=field(24,5,.66,.14)
 pits=smooth((-wear-.48*grain-2.2)*1.5)
 fleck=smooth((grain-1.7)*2)
 drip=smooth((runoff+.35*silt-.6)*.7)
 tide=smooth((silt+wear*.35-1.35)*1.2)
 k=(1+.059*silt+.046*wear+.043*grain-.135*drip-.16*pits)
 ao=1-.2*pits;metal=0.
 if name in ('Clay','Ashlar'):
  clay=name=='Clay'
  cols,rows=(16,48) if clay else (3,8)
  X=(x+.00051*wear+.00021*grain)*cols
  Y=(y+.00055*wear+.00021*grain)*rows
  row=np.floor(Y).astype('i')%rows
  X=X+.5*(row%2)
  if clay:X=X*np.where(row%6==0,2.,1.).astype('f')
  col=np.floor(X).astype('i')%(cols*2)
  width=span/cols/(np.where(row%6==0,2.,1.) if clay else 1.)
  dx=(.5-abs(X%1-.5))*width
  dy=(.5-abs(Y%1-.5))*span/rows
  def lot():return rng.standard_normal((rows,cols*2),dtype=np.float32)[row,col]
  e=np.minimum(dx,dy)-.002*pits-.0035*smooth(wear-1.05)-.0021*tide
  raised=smooth((e-.0025)/.0055)
  mortar=smooth((e-.003)/.0025)
  tone=lot()
  k=k*(1+( .103 if clay else .057)*tone)
  glaze=smooth((silt+.6*wear-1.9)*.96)*.65
  salt=smooth((silt+.45*runoff+.19*grain-1.32)*1.08)*.45
  albedo=paint((152,76,52) if clay else (167,151,127),k)
  if clay:
   albedo[1]+=lot()*.026;albedo[2]+=tone*.016
   albedo=[mix(m,v,mortar) for m,v in zip(paint((141,125,105),k),albedo)]
   albedo=[mix(v,m,salt) for v,m in zip(albedo,paint((183,160,132),k))]
  else:albedo=[v*(.67+.33*mortar) for v in albedo]
  albedo=[mix(v,m,glaze) for v,m in zip(albedo,paint((67,69,42),k))]
  ao=ao*(.66+.34*raised)
  height=(.006*raised+.00039*wear-.0016*pits+.00065*silt+.00016*grain+raised*lot()*.00065)
  rough=.81+.023*grain-.10*drip-.08*glaze
 elif name=='Cast':
  moss=smooth((silt-.6*runoff+.43*wear-1.1)*.78)
  albedo=[mix(v,m,moss*.73) for v,m in zip(paint((185,173,151),k),paint((75,76,46),k))]
  height=.00028*wear-.0012*pits+.00012*grain+.0006*silt
  rough=.76+.028*grain-.1*drip
 elif name=='Iron':
  rust=smooth((silt+.6*wear+.3*grain-1.5)*1.6)
  albedo=[mix(v,m,rust) for v,m in zip(paint((56,60,57),k),paint((127,67,35),k))]
  height=.0001*wear+.0008*rust+.00005*grain
  metal=.63-.59*rust;rough=.48+.31*rust-.09*drip
 else:
  albedo=paint((54,64,68),k*.72+.3)
  height=.00003*wear+.00005*runoff
  metal=.29;rough=.16+.155*drip+.04*tide+.025*grain
 dx=(np.roll(height,1,axis=1)-np.roll(height,-1,axis=1))*N/(2*span)
 dy=(np.roll(height,-1,axis=0)-np.roll(height,1,axis=0))*N/(2*span)
 iz=1/np.sqrt(1+dx*dx+dy*dy)
 save('BaseColor',albedo);save('ORM',[ao,rough,metal])
 save('Normal_DX',[.5+.5*dx*iz,.5+.5*dy*iz,.5+.5*iz])
print('PBR_OK 5 x 3',flush=True)
