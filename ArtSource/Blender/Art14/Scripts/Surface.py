"""Blender | six tileable PBR sets. Surface relief is in millimetres, each tile 0.6 m."""
import bpy as b, numpy as np,sys,hashlib,json
from pathlib import Path
out=Path(sys.argv[-1])
out.mkdir(parents=True,exist_ok=False)
N=2048
y,x=np.mgrid[:N,:N].astype('f')/N
r=np.random.default_rng(1492)
def tile(fx,fy):
    grid=r.standard_normal((fy,fx),dtype='f')
    u,v=x*fx,y*fy
    i,j=u.astype('i'),v.astype('i')
    a,b=u-i,v-j
    a=(a*a*(3-2*a)).astype('f')
    b=(b*b*(3-2*b)).astype('f')
    return (grid[j,i]*(1-a)+grid[j,(i+1)%fx]*a)*(1-b)+(grid[(j+1)%fy,i]*(1-a)+grid[(j+1)%fy,(i+1)%fx]*a)*b
def wave(c):return np.sin(np.float32(np.pi*2)*c)
def clip(c):return np.clip(c,0,1)
def save(kind,t):
    p=out/f'T_CH14_{name}_{kind}.png'
    img=b.data.images.new(p.stem,N,N,alpha=False,float_buffer=False,is_data=True)
    buf=np.ones((N,N,4),'f')
    for j,ch in enumerate(t):buf[:,:,j]=clip(ch)[::-1] if not np.isscalar(ch) else ch
    img.pixels.foreach_set(buf.ravel())
    img.filepath_raw=str(p)
    img.file_format='PNG'
    img.save()
    b.data.images.remove(img)
    meta[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
meta={}
for name in ('Walnut','Glaze','Steel','Canvas','Granite','Leather'):
    speck=tile(980,980)
    grain=tile(256,256)
    cloud=tile(7,7)
    if name=='Walnut':
        bend=y+.0028*tile(4,9)+.004*wave(2*x+wave(y*4))
        late=clip((wave(47*bend+.12*tile(6,43))-.25)*1.6)**2
        ray=tile(15,660)
        pores=clip((tile(75,485)-.94)*1.9)
        c=.83+.086*cloud+.063*ray-.18*late-.13*pores
        h=.021*ray-.058*pores-.028*late
        rough=.415+.052*cloud+.085*pores
        metal=0
    if name=='Glaze':
        crazing=clip((.036-abs(tile(12,12)+.037*grain))*34)*clip(cloud-.2)
        pits=clip((speck-1.78)*2)
        h=.016*grain-.043*pits-.026*crazing
        c=.96+.017*grain-.18*crazing-.057*pits
        rough=.245+.044*cloud+.12*pits+.017*grain
        metal=0
    if name=='Steel':
        brushed=tile(12,1000)
        pit=clip((grain+.44*speck-1.48)*1.6)
        scratch=clip((wave(y*255+wave(x*2)*.32)-.95)*27)*clip(tile(9,130)-.54)
        h=.009*brushed-.038*scratch-.06*pit
        c=.89+.042*brushed+.07*scratch-.21*pit
        rough=.356+.04*cloud+.035*brushed+.15*pit
        metal=clip(.94-.38*pit)
    if name=='Canvas':
        a=wave(x*288+.022*tile(19,55))
        v=wave(y*288+.025*tile(47,14))
        weft=wave(x*144)*wave(y*144)
        thread=.5*(a+v)+weft*.5*(a-v)
        c=.864+.055*thread+.03*speck+.039*cloud
        h=.079*thread+.019*speck+.049*tile(32,32)
        rough=.73+.043*grain+.045*thread
        metal=0
    if name=='Granite':
        chips=clip((grain-.84)*2.8)
        inclusions=clip((tile(153,158)+.37*grain-1.12)*2.8)
        c=.79+.049*cloud+.072*speck+.121*chips-.146*inclusions
        h=.077*speck+.042*chips-.133*inclusions+.111*tile(30,30)
        rough=.669+.048*grain+.09*inclusions
        metal=0
    if name=='Leather':
        crease=clip(1-abs(tile(126,133)+.13*grain)*4)
        h=.054*grain-.094*crease+.011*speck
        c=.82+.064*cloud+.042*grain-.079*crease
        rough=.458+.064*grain+.114*crease
        metal=0
    dx=(np.roll(h,1,1)-np.roll(h,-1,1))*N/1200
    dy=(np.roll(h,1,0)-np.roll(h,-1,0))*N/1200
    inv=.5/np.sqrt(dx*dx+dy*dy+1)
    save('Color',(c,c,c))
    save('DX',(.5+dx*inv,.5+dy*inv,.5+inv))
    save('ORM',(clip(.98+np.minimum(h,0)*.61),rough,metal))
    print('ART14 PBR',name,flush=True)
(out/'Textures.json').write_text(json.dumps(meta,indent=1))
